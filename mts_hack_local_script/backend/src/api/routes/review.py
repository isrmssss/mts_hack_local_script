from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class ReviewRequest(BaseModel):
    code: str
    original_prompt: str
    project_path: str = ""


class ReviewResponse(BaseModel):
    report: dict


@router.post("/", response_model=ReviewResponse)
async def review_code(request: ReviewRequest):
    from ...pipeline.review_pipeline import ReviewPipeline, ReviewRequest as PipelineReviewRequest
    from ...config import config
    
    pipeline_req = PipelineReviewRequest(
        session_id="",
        code=request.code,
        original_prompt=request.original_prompt,
        project_path=request.project_path
    )
    
    review_pipeline = ReviewPipeline(config)
    result = review_pipeline.execute(pipeline_req)
    
    return ReviewResponse(report=review_pipeline.format_output(result))