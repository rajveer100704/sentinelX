def validate_tool_call(tool_name: str, params: dict):
    if tool_name == "send_money":
        if params.get("amount", 0) > 1000:
            return False, "Amount exceeds limit"
    
    if tool_name == "delete_user":
        if params.get("role") != "admin":
            return False, "Unauthorized action"

    return True, None
