from pathlib import Path
from typing import Optional
import os

def read_file(path: str, encoding: str = "utf-8") -> Optional[str]:
    try:
        with open(path, "r", encoding=encoding) as f:
            return f.read()
    except (IOError, OSError):
        return None

def write_file(path: str, content: str, encoding: str = "utf-8") -> bool:
    try:
        with open(path, "w", encoding=encoding) as f:
            f.write(content)
        return True
    except (IOError, OSError):
        return False

def safe_path(path: str, base_dir: str) -> Optional[Path]:
    base = Path(base_dir).resolve()
    target = (base / path).resolve()
    
    if not str(target).startswith(str(base)):
        return None
    return target