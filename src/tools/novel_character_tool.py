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
def create_character(
    name: str,
    role_type: Optional[str] = None,
    personality: Optional[str] = None,
    appearance: Optional[str] = None,
    background: Optional[str] = None,
    relationships: Optional[str] = None,
    tags: Optional[str] = None,
    runtime: ToolRuntime = None
) -> str:
    """创建新的小说角色。
    
    Args:
        name: 角色名称（必填）
        role_type: 角色类型（主角/配角/反派）
        personality: 性格特点
        appearance: 外貌描述
        background: 背景故事
        relationships: 人物关系
        tags: 标签（多个标签用逗号分隔）
    
    Returns:
        创建结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="create_character")
        
        data = {
            "name": name,
            "role_type": role_type,
            "personality": personality,
            "appearance": appearance,
            "background": background,
            "relationships": relationships,
            "tags": tags
        }
        
        # 移除 None 值
        data = {k: v for k, v in data.items() if v is not None}
        
        response = client.table('novel_characters').insert(data).execute()
        
        if response.data:
            first_item = _to_dict(response.data[0])
            return f"✅ 角色创建成功！角色ID: {first_item.get('id')}, 角色名: {first_item.get('name')}"
        else:
            return "❌ 角色创建失败"
    except Exception as e:
        return f"❌ 创建角色时出错: {str(e)}"


@tool
def get_characters(role_type: Optional[str] = None, runtime: ToolRuntime = None) -> str:
    """查询小说角色列表。
    
    Args:
        role_type: 按角色类型筛选（主角/配角/反派）
    
    Returns:
        角色列表信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_characters")
        
        query = client.table('novel_characters').select('*')
        
        if role_type:
            query = query.eq('role_type', role_type)
        
        response = query.order('created_at', desc=False).execute()
        
        if not response.data:
            return "暂无角色数据"
        
        characters = [_to_dict(ch) for ch in response.data]
        result = f"📚 共有 {len(characters)} 个角色:\n\n"
        for char in characters:
            result += f"• 【{char.get('role_type', '未知')}】{char.get('name')} (ID: {char.get('id')})\n"
            if char.get('personality'):
                result += f"  性格: {char.get('personality')}\n"
            if char.get('tags'):
                result += f"  标签: {char.get('tags')}\n"
            result += "\n"
        
        return result
    except Exception as e:
        return f"❌ 查询角色时出错: {str(e)}"


@tool
def get_character(character_id: int, runtime: ToolRuntime = None) -> str:
    """查询单个角色的详细信息。
    
    Args:
        character_id: 角色ID
    
    Returns:
        角色详细信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_character")
        
        response = client.table('novel_characters').select('*').eq('id', character_id).execute()
        
        if not response.data:
            return f"❌ 未找到ID为 {character_id} 的角色"
        
        char = _to_dict(response.data[0])
        result = f"📖 角色详情: {char.get('name')}\n\n"
        result += f"• ID: {char.get('id')}\n"
        result += f"• 角色类型: {char.get('role_type', '未设置')}\n"
        result += f"• 性格特点: {char.get('personality', '未设置')}\n"
        result += f"• 外貌描述: {char.get('appearance', '未设置')}\n"
        result += f"• 背景故事: {char.get('background', '未设置')}\n"
        result += f"• 人物关系: {char.get('relationships', '未设置')}\n"
        result += f"• 标签: {char.get('tags', '无')}\n"
        result += f"• 创建时间: {char.get('created_at', '未知')}\n"
        
        return result
    except Exception as e:
        return f"❌ 查询角色详情时出错: {str(e)}"


@tool
def update_character(
    character_id: int,
    name: Optional[str] = None,
    role_type: Optional[str] = None,
    personality: Optional[str] = None,
    appearance: Optional[str] = None,
    background: Optional[str] = None,
    relationships: Optional[str] = None,
    tags: Optional[str] = None,
    runtime: ToolRuntime = None
) -> str:
    """更新角色信息。
    
    Args:
        character_id: 角色ID（必填）
        name: 角色名称
        role_type: 角色类型（主角/配角/反派）
        personality: 性格特点
        appearance: 外貌描述
        background: 背景故事
        relationships: 人物关系
        tags: 标签（多个标签用逗号分隔）
    
    Returns:
        更新结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="update_character")
        
        data = {}
        if name is not None:
            data["name"] = name
        if role_type is not None:
            data["role_type"] = role_type
        if personality is not None:
            data["personality"] = personality
        if appearance is not None:
            data["appearance"] = appearance
        if background is not None:
            data["background"] = background
        if relationships is not None:
            data["relationships"] = relationships
        if tags is not None:
            data["tags"] = tags
        
        if not data:
            return "⚠️ 没有提供需要更新的字段"
        
        response = client.table('novel_characters').update(data).eq('id', character_id).execute()
        
        if response.data:
            return f"✅ 角色更新成功！角色ID: {character_id}"
        else:
            return f"❌ 角色更新失败，可能未找到ID为 {character_id} 的角色"
    except Exception as e:
        return f"❌ 更新角色时出错: {str(e)}"


@tool
def delete_character(character_id: int, runtime: ToolRuntime = None) -> str:
    """删除角色。
    
    Args:
        character_id: 角色ID
    
    Returns:
        删除结果信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="delete_character")
        
        response = client.table('novel_characters').delete().eq('id', character_id).execute()
        
        return f"✅ 角色删除成功！角色ID: {character_id}"
    except Exception as e:
        return f"❌ 删除角色时出错: {str(e)}"
