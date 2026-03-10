from langchain.tools import tool, ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context
from typing import Optional, Dict, Any, Union
import json
import os

# 导入 Supabase 客户端
import sys
sys.path.append(os.path.join(os.getenv('COZE_WORKSPACE_PATH', '/workspace/projects'), 'src'))
from storage.database.supabase_client import get_supabase_client

client = get_supabase_client()


def _to_dict(data: Any) -> Dict[str, Any]:
    """将 Supabase 返回的数据转换为 dict"""
    if isinstance(data, dict):
        return data
    return dict(data) if data else {}


@tool
def create_outline(
    title: str,
    genre: Optional[str] = None,
    theme: Optional[str] = None,
    main_plot: Optional[str] = None,
    sub_plots: Optional[str] = None,
    total_chapters: Optional[int] = 2000,
    words_per_chapter: Optional[int] = 2500,
    notes: Optional[str] = None,
    runtime: ToolRuntime = None
) -> str:
    """创建新的小说大纲。
    
    Args:
        title: 小说标题（必填）
        genre: 小说类型（如：古言/现言/总裁/重生）
        theme: 小说主题
        main_plot: 主线剧情
        sub_plots: 支线剧情
        total_chapters: 总章节数（默认2000章）
        words_per_chapter: 每章字数（默认2500字）
        notes: 备注
    
    Returns:
        创建结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="create_outline")
        
        data = {
            "title": title,
            "genre": genre,
            "theme": theme,
            "main_plot": main_plot,
            "sub_plots": sub_plots,
            "total_chapters": total_chapters,
            "words_per_chapter": words_per_chapter,
            "notes": notes
        }
        
        # 移除 None 值
        data = {k: v for k, v in data.items() if v is not None}
        
        response = client.table('novel_outlines').insert(data).execute()
        
        if response.data:
            outline = _to_dict(response.data[0])
            total_words = int(outline.get('total_chapters', 2000)) * int(outline.get('words_per_chapter', 2500))
            return f"""✅ 小说大纲创建成功！

📖 小说信息:
• ID: {outline.get('id')}
• 标题: {outline.get('title')}
• 类型: {outline.get('genre', '未设置')}
• 主题: {outline.get('theme', '未设置')}
• 总章节数: {outline.get('total_chapters', 2000)} 章
• 每章字数: {outline.get('words_per_chapter', 2500)} 字
• 预计总字数: {total_words:,} 字
"""
        else:
            return "❌ 大纲创建失败"
    except Exception as e:
        return f"❌ 创建大纲时出错: {str(e)}"


@tool
def get_outlines(runtime: ToolRuntime = None) -> str:
    """查询所有小说大纲列表。
    
    Returns:
        大纲列表信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_outlines")
        
        response = client.table('novel_outlines').select('*').order('created_at', desc=False).execute()
        
        if not response.data:
            return "暂无大纲数据"
        
        outlines = [_to_dict(ol) for ol in response.data]
        result = f"📚 共有 {len(outlines)} 个小说大纲:\n\n"
        for outline in outlines:
            total_words = int(outline.get('total_chapters', 2000)) * int(outline.get('words_per_chapter', 2500))
            result += f"• 【{outline.get('genre', '未知类型')}】{outline.get('title')}\n"
            result += f"  ID: {outline.get('id')} | {outline.get('total_chapters', 2000)}章 | 预计{total_words:,}字\n"
            result += f"  主题: {outline.get('theme', '未设置')}\n\n"
        
        return result
    except Exception as e:
        return f"❌ 查询大纲时出错: {str(e)}"


@tool
def get_outline(outline_id: int, runtime: ToolRuntime = None) -> str:
    """查询单个大纲的详细信息。
    
    Args:
        outline_id: 大纲ID
    
    Returns:
        大纲详细信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_outline")
        
        response = client.table('novel_outlines').select('*').eq('id', outline_id).execute()
        
        if not response.data:
            return f"❌ 未找到ID为 {outline_id} 的大纲"
        
        outline = _to_dict(response.data[0])
        total_words = int(outline.get('total_chapters', 2000)) * int(outline.get('words_per_chapter', 2500))
        
        result = f"""📖 大纲详情: {outline.get('title')}

📋 基本信息:
• ID: {outline.get('id')}
• 类型: {outline.get('genre', '未设置')}
• 主题: {outline.get('theme', '未设置')}

📚 篇幅规划:
• 总章节数: {outline.get('total_chapters', 2000)} 章
• 每章字数: {outline.get('words_per_chapter', 2500)} 字
• 预计总字数: {total_words:,} 字

🎭 剧情设定:
• 主线剧情:
{outline.get('main_plot', '未设置')}

• 支线剧情:
{outline.get('sub_plots', '未设置')}

📝 备注:
{outline.get('notes', '无')}

📅 创建时间: {outline.get('created_at', '未知')}
"""
        return result
    except Exception as e:
        return f"❌ 查询大纲详情时出错: {str(e)}"


@tool
def update_outline(
    outline_id: int,
    title: Optional[str] = None,
    genre: Optional[str] = None,
    theme: Optional[str] = None,
    main_plot: Optional[str] = None,
    sub_plots: Optional[str] = None,
    total_chapters: Optional[int] = None,
    words_per_chapter: Optional[int] = None,
    notes: Optional[str] = None,
    runtime: ToolRuntime = None
) -> str:
    """更新大纲信息。
    
    Args:
        outline_id: 大纲ID（必填）
        title: 小说标题
        genre: 小说类型
        theme: 小说主题
        main_plot: 主线剧情
        sub_plots: 支线剧情
        total_chapters: 总章节数
        words_per_chapter: 每章字数
        notes: 备注
    
    Returns:
        更新结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="update_outline")
        
        data = {}
        if title is not None:
            data["title"] = title
        if genre is not None:
            data["genre"] = genre
        if theme is not None:
            data["theme"] = theme
        if main_plot is not None:
            data["main_plot"] = main_plot
        if sub_plots is not None:
            data["sub_plots"] = sub_plots
        if total_chapters is not None:
            data["total_chapters"] = total_chapters
        if words_per_chapter is not None:
            data["words_per_chapter"] = words_per_chapter
        if notes is not None:
            data["notes"] = notes
        
        if not data:
            return "⚠️ 没有提供需要更新的字段"
        
        response = client.table('novel_outlines').update(data).eq('id', outline_id).execute()
        
        if response.data:
            return f"✅ 大纲更新成功！大纲ID: {outline_id}"
        else:
            return f"❌ 大纲更新失败，可能未找到ID为 {outline_id} 的大纲"
    except Exception as e:
        return f"❌ 更新大纲时出错: {str(e)}"
