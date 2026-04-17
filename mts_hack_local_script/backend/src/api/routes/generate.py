from fastapi import APIRouter
from pydantic import BaseModel
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class GenerateRequest(BaseModel):
    prompt: str
    mode: str = "build"
    context: dict = {}


class GenerateResponse(BaseModel):
    code: str
    status: str
    build_id: str = None
    error: str = None


@router.post("/code", response_model=GenerateResponse)
async def generate_code(request: GenerateRequest):
    from ...pipeline.build_pipeline import BuildPipeline, BuildRequest
    from ...pipeline.plan_pipeline import PlanPipeline, PlanRequest
    from ...config import config
    from ...storage import DbManager, SessionStore
    import json
    
    try:
        db = DbManager(config.DATABASE_PATH)
        session_store = SessionStore(db)
        
        session_id = str(uuid.uuid4())
        
        if request.mode == "quick":
            from ...llm import OllamaClient, PromptFormatter, ResponseParser
            from ...llm.response_parser import ParsingRequest
            
            prompt_formatter = PromptFormatter(config)
            ollama_client = OllamaClient(config)
            response_parser = ResponseParser()
            
            req = prompt_formatter.create_request(
                system_prompt_name='build_implementation.txt',
                user_input=request.prompt,
                context_data=request.context or {}
            )
            assembled = prompt_formatter.format_prompt(req)
            
            llm_req = ollama_client.create_request(
                system_prompt=assembled.system_prompt,
                user_prompt=assembled.user_prompt,
                temperature=config.LLM_TEMPERATURE,
                top_p=config.LLM_TOP_P,
                top_k=config.LLM_TOP_K,
                num_predict=256,
                num_ctx=4096
            )
            
            llm_response = ollama_client.generate(llm_req)
            
            parsed = response_parser.parse(ParsingRequest(llm_response.text, 'lua'))
            
            if parsed.valid:
                code = f"lua{{{parsed.content}}}lua"
                return GenerateResponse(code=code, status="complete", build_id=str(uuid.uuid4()))
            else:
                return GenerateResponse(code="", status="error", build_id=None)
        
        elif request.mode == "build":
            plan_pipeline = PlanPipeline(config)
            plan_req = PlanRequest(
                session_id=session_id,
                prompt=request.prompt,
                project_path=request.context.get("project_path", "") if request.context else "",
                use_local_md=request.context.get("use_local_md", True) if request.context else True,
                pipeline_level=request.context.get("pipeline_level", "simplified") if request.context else "simplified"
            )
            
            plan_result = plan_pipeline.execute(plan_req)
            
            if plan_result.status != "success" or not plan_result.plan:
                return GenerateResponse(code="", status="error", build_id=None, error="Plan generation failed")
            
            saved_plan = session_store.save_plan(
                session_id=session_id,
                plan={
                    "plan_content": plan_result.plan,
                    "original_prompt": request.prompt,
                    "project_path": request.context.get("project_path", "") if request.context else "",
                }
            )
            
            build_pipeline = BuildPipeline(config)
            build_req = BuildRequest(
                session_id=session_id,
                plan_id=saved_plan,
                user_approved=True,
                update_local_md=request.context.get("update_local_md", False) if request.context else False
            )
            
            build_result = build_pipeline.execute(build_req)
            
            return GenerateResponse(
                code=build_result.code or "",
                status=build_result.status,
                build_id=build_result.build_id
            )
        
        else:
            return GenerateResponse(code="", status="error", build_id=None)
            
    except Exception as e:
        logger.error(f"Generate code error: {e}", exc_info=True)
        return GenerateResponse(code="", status="error", build_id=None, error=str(e))