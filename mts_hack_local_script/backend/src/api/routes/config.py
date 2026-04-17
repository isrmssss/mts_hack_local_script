from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any, Dict

router = APIRouter()


class ConfigRequest(BaseModel):
    param: str
    value: Any


class ConfigResponse(BaseModel):
    success: bool
    config: Dict


@router.post("/set", response_model=ConfigResponse)
async def set_config(request: ConfigRequest):
    from ...config import config
    
    valid_params = [
        'LLM_TEMPERATURE', 'LLM_TOP_P', 'LLM_TOP_K',
        'PIPELINE_LEVEL', 'PLAN_MAX_CLARIFICATIONS', 'BUILD_MAX_RETRIES',
        'REVIEW_ENABLED', 'AUTO_UPDATE_LOCAL_MD',
        'MAX_PROMPT_LENGTH', 'RATE_LIMIT', 'CODE_EXECUTION_TIMEOUT',
        'LOG_LEVEL', 'LOG_FILE'
    ]
    
    if request.param in valid_params:
        setattr(config, request.param, request.value)
        return ConfigResponse(success=True, config=config.model_dump())
    else:
        return ConfigResponse(success=False, config=config.model_dump())


@router.get("/get")
async def get_config():
    from ...config import config
    return {"config": config.model_dump()}


@router.post("/init-local-md")
async def init_local_md(project_path: str):
    """Initialize local.md for a project from template"""
    from ...storage import ProjectLoader
    from ...config import config
    
    try:
        loader = ProjectLoader(config)
        success = loader.initialize_local_md(project_path)
        
        if success:
            return {
                "success": True,
                "message": f"local.md initialized for {project_path}"
            }
        else:
            return {
                "success": False,
                "message": "Failed to initialize local.md"
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }