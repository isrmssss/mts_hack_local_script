import re
import logging
from typing import List, Optional
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class LuaValidationResult(BaseModel):
    valid: bool
    errors: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    execution_time_ms: int = 0


class LuaValidator:
    """Lua syntax validation with fallback when lupa is unavailable"""
    
    @staticmethod
    def validate(code: str) -> LuaValidationResult:
        import time
        start = time.time()
        
        try:
            import lupa
            lua = lupa.LuaRuntime()
            lua.eval(code)
            
            return LuaValidationResult(
                valid=True,
                errors=None,
                warnings=None,
                execution_time_ms=int((time.time() - start) * 1000)
            )
        except ImportError:
            logger.warning("lupa not available, using regex fallback")
            return LuaValidator._validate_regex(code, start)
        except Exception as e:
            return LuaValidationResult(
                valid=False,
                errors=[str(e)],
                warnings=None,
                execution_time_ms=int((time.time() - start) * 1000)
            )
    
    @staticmethod
    def _validate_regex(code: str, start_time: float) -> LuaValidationResult:
        """Fallback validation using regex when lupa is not available"""
        errors = []
        warnings = []
        
        if not code or not code.strip():
            errors.append("Empty code")
            return LuaValidationResult(
                valid=False,
                errors=errors,
                warnings=None,
                execution_time_ms=0
            )
        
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
        
        ifcode = len(re.findall(r'\bif\b', code, re.IGNORECASE))
        endif = len(re.findall(r'\bend\b', code, re.IGNORECASE))
        if ifcode > endif:
            errors.append(f"Missing 'end' keyword: {ifcode} 'if' but only {endif} 'end'")
        
        forcode = len(re.findall(r'\bfor\b', code, re.IGNORECASE))
        if forcode > endif:
            errors.append(f"Missing 'end' for 'for' loop")
        
        funcdef = len(re.findall(r'\bfunction\b', code, re.IGNORECASE))
        if funcdef > endif:
            errors.append(f"Missing 'end' for function definition")
        
        whiledef = len(re.findall(r'\bwhile\b', code, re.IGNORECASE))
        if whiledef > endif:
            errors.append(f"Missing 'end' for while loop")
        
        if re.search(r'os\s*\.', code, re.IGNORECASE):
            errors.append("Forbidden: os module access")
        
        if re.search(r'io\s*\.', code, re.IGNORECASE):
            errors.append("Forbidden: io module access")
        
        if re.search(r'debug\s*\.', code, re.IGNORECASE):
            errors.append("Forbidden: debug module access")
        
        if re.search(r'\brequire\s*\(', code, re.IGNORECASE):
            errors.append("Forbidden: require() call")
        
        if errors:
            return LuaValidationResult(
                valid=False,
                errors=errors,
                warnings=warnings if warnings else None,
                execution_time_ms=0
            )
        
        if warnings:
            return LuaValidationResult(
                valid=True,
                errors=None,
                warnings=warnings,
                execution_time_ms=0
            )
        
        return LuaValidationResult(
            valid=True,
            errors=None,
            warnings=None,
            execution_time_ms=0
        )


__all__ = ["LuaValidator", "LuaValidationResult"]