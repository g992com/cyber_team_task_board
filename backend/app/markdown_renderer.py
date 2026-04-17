import re
from typing import Dict, Any
from datetime import datetime


def render_task_markdown(task_id: str, payload: Dict[str, Any], 
                         owner_role: str, phase_id: str = None,
                         blocker: str = None, result_links: list = None) -> str:
    """Render task payload to markdown view"""
    
    title = payload.get("title", "Untitled")
    description = payload.get("description", "")
    priority = payload.get("priority", "medium")
    tags = payload.get("tags", [])
    custom_fields = payload.get("custom_fields", {})
    
    lines = [
        f"# {title}",
        "",
        f"**Task ID:** `{task_id}`",
        f"**Owner Role:** {owner_role}",
    ]
    
    if phase_id:
        lines.append(f"**Phase:** {phase_id}")
    
    lines.extend([
        f"**Priority:** {priority}",
        f"**Tags:** {', '.join(tags) if tags else 'None'}",
        "",
        "## Description",
        "",
        description if description else "_No description provided_",
        "",
    ])
    
    if custom_fields:
        lines.extend([
            "## Custom Fields",
            "",
        ])
        for key, value in custom_fields.items():
            lines.append(f"- **{key}:** {value}")
        lines.append("")
    
    if blocker:
        lines.extend([
            "## Blocker",
            "",
            f"> {blocker}",
            "",
        ])
    
    if result_links:
        lines.extend([
            "## Result Links",
            "",
        ])
        for link in result_links:
            lines.append(f"- {link}")
        lines.append("")
    
    lines.extend([
        "---",
        f"*Rendered at: {datetime.utcnow().isoformat()}*"
    ])
    
    return "\n".join(lines)


def check_placeholders(markdown: str) -> list:
    """Check for placeholder patterns like <...> in markdown"""
    if not markdown:
        return []
    
    # Pattern to match placeholders like <placeholder>, <...>, etc.
    pattern = r'<[^>]+>'
    matches = re.findall(pattern, markdown)
    
    # Filter out HTML tags that are valid
    valid_html = ['<br>', '<hr>', '<p>', '</p>', '<b>', '</b>', '<i>', '</i>', 
                  '<code>', '</code>', '<pre>', '</pre>', '<ul>', '</ul>', 
                  '<ol>', '</ol>', '<li>', '</li>']
    
    placeholders = [m for m in matches if m not in valid_html and not m.startswith('</')]
    return placeholders


def validate_payload(payload: Dict[str, Any]) -> tuple[bool, str]:
    """Validate payload structure and required fields"""
    if not isinstance(payload, dict):
        return False, "Payload must be a JSON object"
    
    required_fields = ["title"]
    for field in required_fields:
        if field not in payload or not payload[field]:
            return False, f"Missing required field: {field}"
    
    # Check for placeholder-like values in critical fields
    title = payload.get("title", "")
    if isinstance(title, str):
        if re.search(r'<[^>]+>', title):
            return False, "Title contains placeholder pattern"
    
    description = payload.get("description", "")
    if isinstance(description, str):
        if re.search(r'<[^>]+>', description):
            return False, "Description contains placeholder pattern"
    
    return True, ""
