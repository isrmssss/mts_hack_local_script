from enum import Enum

class Permission(str, Enum):
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"

class Permissions:
    """Fine-grained permissions"""
    
    ROLE_PERMISSIONS = {
        "user": [Permission.READ],
        "developer": [Permission.READ, Permission.WRITE],
        "admin": [Permission.READ, Permission.WRITE, Permission.EXECUTE],
    }
    
    @staticmethod
    def has_permission(role: str, permission: Permission) -> bool:
        return permission in Permissions.ROLE_PERMISSIONS.get(role, [])