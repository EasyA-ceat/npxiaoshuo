from langchain.tools import tool, ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context
from typing import Optional, Dict, Any, Union
import json
import os

# 导入 Supabase 客户端
import sys
sys.path.append(os.path.join(os.getenv('COZE_WORKSPACE_PATH', '/workspace/projects'), 'src'))
from storage.database.supabase_client import get_supabase_client

# 导入对象存储
from coze_coding_dev_sdk.s3 import S3SyncStorage

client = get_supabase_client()

# 初始化对象存储
storage = S3SyncStorage(
    endpoint_url=os.getenv("COZE_BUCKET_ENDPOINT_URL"),
    access_key="",
    secret_key="",
    bucket_name=os.getenv("COZE_BUCKET_NAME"),
    region="cn-beijing",
)


def _to_dict(data: Any) -> Dict[str, Any]:
    """将 Supabase 返回的数据转换为 dict"""
    if isinstance(data, dict):
        return data
    return dict(data) if data else {}


@tool
def create_chapter(
    outline_id: int,
    chapter_number: int,
    title: str,
    summary: Optional[str] = None,
    content: Optional[str] = None,
    save_to_storage: bool = True,
    runtime: ToolRuntime = None
) -> str:
    """创建新的章节。
    
    Args:
        outline_id: 大纲ID（必填）
        chapter_number: 章节号（必填）
        title: 章节标题（必填）
        summary: 章节摘要
        content: 章节内容
        save_to_storage: 是否将章节内容保存到对象存储（默认True）
    
    Returns:
        创建结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="create_chapter")
        
        # 计算字数
        word_count = len(content) if content else 0
        
        data = {
            "outline_id": outline_id,
            "chapter_number": chapter_number,
            "title": title,
            "summary": summary,
            "content": content[:10000] if content and len(content) > 10000 else content,  # 数据库只存摘要
            "word_count": word_count,
            "status": "draft"
        }
        
        # 如果需要保存到对象存储且内容不为空
        file_key = None
        if save_to_storage and content:
            # 生成文件名
            file_name = f"chapters/outline_{outline_id}/chapter_{chapter_number}_{title}.txt"
            
            # 上传到对象存储
            file_key = storage.upload_file(
                file_content=content.encode('utf-8'),
                file_name=file_name,
                content_type="text/plain; charset=utf-8"
            )
            data["file_key"] = file_key
        
        # 移除 None 值
        data = {k: v for k, v in data.items() if v is not None}
        
        response = client.table('novel_chapters').insert(data).execute()
        
        if response.data:
            chapter = _to_dict(response.data[0])
            result = f"""✅ 章节创建成功！

📖 章节信息:
• ID: {chapter.get('id')}
• 大纲ID: {chapter.get('outline_id')}
• 章节号: {chapter.get('chapter_number')}
• 标题: {chapter.get('title')}
• 字数: {chapter.get('word_count', 0)} 字
• 状态: {chapter.get('status', 'draft')}
"""
            if file_key:
                result += f"• 已保存到对象存储\n"
            
            return result
        else:
            return "❌ 章节创建失败"
    except Exception as e:
        return f"❌ 创建章节时出错: {str(e)}"


@tool
def get_chapters(outline_id: Optional[int] = None, status: Optional[str] = None, runtime: ToolRuntime = None) -> str:
    """查询章节列表。
    
    Args:
        outline_id: 按大纲ID筛选
        status: 按状态筛选（draft/completed/published）
    
    Returns:
        章节列表信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_chapters")
        
        query = client.table('novel_chapters').select('*')
        
        if outline_id:
            query = query.eq('outline_id', outline_id)
        
        if status:
            query = query.eq('status', status)
        
        response = query.order('chapter_number', desc=False).execute()
        
        if not response.data:
            return "暂无章节数据"
        
        chapters = [_to_dict(ch) for ch in response.data]
        total_words = sum(int(ch.get('word_count', 0)) for ch in chapters)
        
        result = f"📚 共有 {len(chapters)} 个章节，总计 {total_words:,} 字:\n\n"
        for chapter in chapters:
            status_emoji = "📝" if chapter.get('status') == 'draft' else ("✅" if chapter.get('status') == 'completed' else "📢")
            result += f"{status_emoji} 第{chapter.get('chapter_number')}章 - {chapter.get('title')}\n"
            result += f"   ID: {chapter.get('id')} | 字数: {chapter.get('word_count', 0)} | 状态: {chapter.get('status', 'unknown')}\n"
            if chapter.get('summary'):
                summary = str(chapter.get('summary', ''))[:100]
                result += f"   摘要: {summary}...\n"
            result += "\n"
        
        return result
    except Exception as e:
        return f"❌ 查询章节时出错: {str(e)}"


@tool
def get_chapter(chapter_id: int, load_full_content: bool = False, runtime: ToolRuntime = None) -> str:
    """查询单个章节的详细信息。
    
    Args:
        chapter_id: 章节ID
        load_full_content: 是否加载完整内容（从对象存储）
    
    Returns:
        章节详细信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_chapter")
        
        response = client.table('novel_chapters').select('*').eq('id', chapter_id).execute()
        
        if not response.data:
            return f"❌ 未找到ID为 {chapter_id} 的章节"
        
        chapter = _to_dict(response.data[0])
        
        result = f"""📖 章节详情: 第{chapter.get('chapter_number')}章 - {chapter.get('title')}

📋 基本信息:
• ID: {chapter.get('id')}
• 大纲ID: {chapter.get('outline_id')}
• 字数: {chapter.get('word_count', 0)} 字
• 状态: {chapter.get('status', 'draft')}

📝 章节摘要:
{chapter.get('summary', '未设置')}
"""
        
        # 如果需要加载完整内容
        if load_full_content:
            if chapter.get('file_key'):
                try:
                    content_bytes = storage.read_file(file_key=str(chapter['file_key']))
                    content = content_bytes.decode('utf-8')
                    result += f"\n📄 完整内容:\n\n{content}\n"
                except Exception as e:
                    result += f"\n⚠️ 加载完整内容失败: {str(e)}\n"
            elif chapter.get('content'):
                result += f"\n📄 内容:\n\n{chapter.get('content')}\n"
            else:
                result += "\n⚠️ 未找到章节内容\n"
        
        result += f"\n📅 创建时间: {chapter.get('created_at', '未知')}"
        
        return result
    except Exception as e:
        return f"❌ 查询章节详情时出错: {str(e)}"


@tool
def update_chapter(
    chapter_id: int,
    title: Optional[str] = None,
    summary: Optional[str] = None,
    content: Optional[str] = None,
    status: Optional[str] = None,
    save_to_storage: bool = True,
    runtime: ToolRuntime = None
) -> str:
    """更新章节信息。
    
    Args:
        chapter_id: 章节ID（必填）
        title: 章节标题
        summary: 章节摘要
        content: 章节内容
        status: 状态（draft/completed/published）
        save_to_storage: 是否将章节内容保存到对象存储（默认True）
    
    Returns:
        更新结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="update_chapter")
        
        data = {}
        
        if title is not None:
            data["title"] = title
        if summary is not None:
            data["summary"] = summary
        if status is not None:
            data["status"] = status
        
        # 处理内容
        if content is not None:
            word_count = len(content)
            data["word_count"] = word_count
            data["content"] = content[:10000] if len(content) > 10000 else content  # 数据库只存摘要
            
            if save_to_storage:
                # 先查询现有章节获取文件信息
                existing = client.table('novel_chapters').select('file_key').eq('id', chapter_id).execute()
                if existing.data:
                    first_item = _to_dict(existing.data[0])
                    if first_item.get('file_key'):
                        # 删除旧文件
                        try:
                            storage.delete_file(file_key=str(first_item.get('file_key')))
                        except:
                            pass
                
                # 上传新文件
                file_name = f"chapters/chapter_{chapter_id}.txt"
                file_key = storage.upload_file(
                    file_content=content.encode('utf-8'),
                    file_name=file_name,
                    content_type="text/plain; charset=utf-8"
                )
                data["file_key"] = file_key
        
        if not data:
            return "⚠️ 没有提供需要更新的字段"
        
        response = client.table('novel_chapters').update(data).eq('id', chapter_id).execute()
        
        if response.data:
            return f"✅ 章节更新成功！章节ID: {chapter_id}"
        else:
            return f"❌ 章节更新失败，可能未找到ID为 {chapter_id} 的章节"
    except Exception as e:
        return f"❌ 更新章节时出错: {str(e)}"


@tool
def get_progress(outline_id: int, runtime: ToolRuntime = None) -> str:
    """查询小说创作进度。
    
    Args:
        outline_id: 大纲ID
    
    Returns:
        进度信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_progress")
        
        # 查询大纲信息
        outline_response = client.table('novel_outlines').select('*').eq('id', outline_id).execute()
        
        if not outline_response.data:
            return f"❌ 未找到ID为 {outline_id} 的大纲"
        
        outline = _to_dict(outline_response.data[0])
        total_chapters = int(outline.get('total_chapters', 2000))
        target_words = total_chapters * int(outline.get('words_per_chapter', 2500))
        
        # 查询章节信息
        chapters_response = client.table('novel_chapters').select('*').eq('outline_id', outline_id).execute()
        
        chapters = [_to_dict(ch) for ch in chapters_response.data] if chapters_response.data else []
        completed_count = sum(1 for ch in chapters if ch.get('status') == 'completed')
        published_count = sum(1 for ch in chapters if ch.get('status') == 'published')
        total_words = sum(int(ch.get('word_count', 0)) for ch in chapters)
        
        progress_percent = (len(chapters) / total_chapters * 100) if total_chapters > 0 else 0
        
        result = f"""📊 创作进度报告

📖 小说: {outline.get('title')}
📁 类型: {outline.get('genre', '未设置')}
🎯 目标: {total_chapters}章，预计{target_words:,}字

✨ 当前进度:
• 已创建章节: {len(chapters)}/{total_chapters} ({progress_percent:.2f}%)
• 已完成章节: {completed_count}
• 已发布章节: {published_count}
• 已写总字数: {total_words:,}/{target_words:,} 字 ({total_words/target_words*100:.2f}%)

📈 状态统计:
• 草稿: {len([ch for ch in chapters if ch.get('status') == 'draft'])}
• 完成: {completed_count}
• 发布: {published_count}

💪 加油！你已经完成了 {progress_percent:.2f}% 的创作！
"""
        return result
    except Exception as e:
        return f"❌ 查询进度时出错: {str(e)}"
