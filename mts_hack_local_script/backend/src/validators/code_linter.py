from pydantic import BaseModel
from typing import List, Optional
import re

class LintIssue(BaseModel):
    severity: str
    line: Optional[int] = None
    message: str
    suggestion: str

class LintResult(BaseModel):
    issues: List[LintIssue]
    score: int

class CodeLinter:
    """Code quality checks"""
    
    @staticmethod
    def lint(code: str) -> LintResult:
        issues = []
        lines = code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(LintIssue(
                    severity="warning",
                    line=line_num,
                    message=f"Line too long: {len(line)} chars",
                    suggestion="Break into multiple lines"
                ))
            
            if re.search(r'--\s*(TODO|FIXME)', line):
                issues.append(LintIssue(
                    severity="info",
                    line=line_num,
                    message="TODO/FIXME marker found",
                    suggestion="Complete or remove marker"
                ))
        
        score = max(0, 100 - len(issues) * 5)
        
        return LintResult(issues=issues, score=score)