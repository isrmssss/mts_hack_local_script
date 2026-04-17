import re
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class Sandbox:
    """Code execution sandbox - isolated Lua execution"""
    
    ALLOWED_GLOBALS = {"wf", "_utils", "string", "table", "math", "ipairs", "pairs", 
                       "tostring", "tonumber", "type", "select", "unpack"}
    FORBIDDEN_MODULES = {"os", "io", "debug", "load", "loadfile", "package", "require"}
    FORBIDDEN_PATTERNS = [
        r"os\s*\.",
        r"io\s*\.",
        r"debug\s*\.",
        r"load\s*\(",
        r"loadfile\s*\(",
        r"dofile\s*\(",
        r"collectgarbage",
        r"gcinfo",
    ]
    
    @staticmethod
    def validate_code(code: str) -> Dict[str, Any]:
        detected = []
        
        for module in Sandbox.FORBIDDEN_MODULES:
            if f"require(\"{module}\")" in code or f"require('{module}')" in code:
                detected.append(f"Forbidden module: {module}")
        
        for pattern in Sandbox.FORBIDDEN_PATTERNS:
            if re.search(pattern, code, re.IGNORECASE):
                detected.append(f"Forbidden pattern: {pattern}")
        
        if detected:
            return {"safe": False, "reason": "; ".join(detected)}
        
        return {"safe": True, "reason": None}
    
    @staticmethod
    def can_access_global(name: str) -> bool:
        return name in Sandbox.ALLOWED_GLOBALS
    
    @staticmethod
    def execute_safely(code: str, timeout_seconds: int = 1, context: Dict = None) -> Dict[str, Any]:
        """Execute Lua code in isolated sandbox"""
        
        validation = Sandbox.validate_code(code)
        if not validation["safe"]:
            return {
                "success": False,
                "error": validation["reason"],
                "output": None
            }
        
        try:
            import lupa
            from lupa import LuaRuntime
            
            lua = LuaRuntime(encoding='utf-8', unpack_returned_tuples=True)
            
            allowed_globals = {
                "wf": context.get("wf", {}) if context else {},
                "_utils": {
                    "array": {
                        "push": lambda arr, val: arr.append(val),
                        "pop": lambda arr: arr.pop() if arr else None,
                        "slice": lambda arr, start, end: arr[start:end],
                    },
                    "string": {
                        "split": lambda s, delim: s.split(delim),
                        "trim": lambda s: s.strip(),
                        "lower": lambda s: s.lower(),
                        "upper": lambda s: s.upper(),
                    }
                },
                "string": str,
                "table": {
                    "insert": lambda t, v: t.append(v) if hasattr(t, 'append') else None,
                    "remove": lambda t, i: t.pop(i-1) if hasattr(t, 'pop') and len(t) >= i else None,
                },
                "math": {
                    "abs": abs,
                    "floor": int,
                    "ceil": int,
                    "max": max,
                    "min": min,
                    "random": lambda: __import__('random').random(),
                },
                "ipairs": lambda t: enumerate(t),
                "pairs": lambda t: t.items() if hasattr(t, 'items') else enumerate(t),
                "tostring": str,
                "tonumber": lambda x: float(x) if str(x).isdigit() else None,
                "type": lambda x: type(x).__name__,
                "select": lambda n, *args: args[n-1] if n <= len(args) else None,
            }
            
            lua.globals().update(allowed_globals)
            
            result = lua.eval(code)
            
            return {
                "success": True,
                "output": result,
                "error": None
            }
            
        except ImportError:
            logger.warning("lupa not available, using regex fallback")
            return Sandbox._execute_regex_fallback(code)
        except Exception as e:
            logger.error(f"Lua execution error: {e}")
            return {
                "success": False,
                "error": str(e),
                "output": None
            }
    
    @staticmethod
    def _execute_regex_fallback(code: str) -> Dict[str, Any]:
        """Fallback when lupa is not available - basic syntax check"""
        
        errors = []
        
        if not code.strip():
            errors.append("Empty code")
        
        open_parens = code.count('(')
        close_parens = code.count(')')
        if open_parens != close_parens:
            errors.append(f"Mismatched parentheses: {open_parens} open, {close_parens} close")
        
        open_braces = code.count('{')
        close_braces = code.count('}')
        if open_braces != close_braces:
            errors.append(f"Mismatched braces: {open_braces} open, {close_braces} close")
        
        open_brackets = code.count('[')
        close_brackets = code.count(']')
        if open_brackets != close_brackets:
            errors.append(f"Mismatched brackets: {open_brackets} open, {close_brackets} close")
        
        if 'end' not in code.lower() and ('if ' in code.lower() or 'for ' in code.lower() or 'function ' in code.lower()):
            errors.append("Missing 'end' keyword")
        
        if errors:
            return {
                "success": False,
                "error": "; ".join(errors),
                "output": None
            }
        
        return {
            "success": True,
            "output": "Syntax valid (regex fallback)",
            "error": None
        }


__all__ = ["Sandbox"]