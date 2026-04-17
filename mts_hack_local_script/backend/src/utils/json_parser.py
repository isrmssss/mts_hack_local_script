import json
from typing import Any, Optional

def safe_json_loads(text: str, default: Any = None) -> Any:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default

def safe_json_dumps(obj: Any, default: Any = None) -> Optional[str]:
    try:
        return json.dumps(obj)
    except (TypeError, ValueError):
        return default