from fastapi import APIRouter
from pydantic import BaseModel
import uuid

router = APIRouter()


class CreateSessionRequest(BaseModel):
    project_path: str = ""


class SessionResponse(BaseModel):
    session_id: str
    project_path: str


@router.post("/create", response_model=SessionResponse)
async def create_session(request: CreateSessionRequest):
    from ...storage.session_store import SessionStore
    store = SessionStore()
    session_id = store.create_session(request.project_path)
    return SessionResponse(
        session_id=session_id,
        project_path=request.project_path
    )


@router.get("/list")
async def list_sessions():
    from ...storage.session_store import SessionStore
    from ...storage.db_manager import DbManager
    from ...config import config
    
    db = DbManager(config.DATABASE_PATH)
    store = SessionStore(db)
    
    try:
        rows = db.query("SELECT id, project_path, created_at, updated_at FROM sessions ORDER BY updated_at DESC")
        sessions = []
        for row in rows:
            sessions.append({
                "id": row["id"],
                "project_path": row["project_path"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "title": f"Session {row['id'][:8]}"
            })
        return {"sessions": sessions}
    except Exception as e:
        print(f"Error listing sessions: {e}")
        return {"sessions": []}


@router.get("/{session_id}")
async def get_session(session_id: str):
    return {"session_id": session_id}


class ProjectLoader:
    """Project file and context loading"""
    
    def __init__(self, config=None):
        from ...config import config as cfg
        self.base_path = cfg.PROJECT_BASE_PATH
        self.config = cfg
    
    def list_projects(self):
        projects = []
        from pathlib import Path
        base = Path(self.base_path)
        if not base.exists():
            return projects
        
        for proj_dir in base.iterdir():
            if proj_dir.is_dir():
                local_md = (proj_dir / "local.md").exists()
                projects.append({
                    "id": proj_dir.name,
                    "path": str(proj_dir),
                    "name": proj_dir.name,
                    "local_md_exists": local_md,
                    "last_updated": proj_dir.stat().st_mtime
                })
        
        return projects


@router.get("/projects")
async def list_projects():
    loader = ProjectLoader()
    return {"projects": loader.list_projects()}