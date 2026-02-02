from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from ..blog_extractor import extract_blog_from_url
from ..tasks import generate_assets

router = APIRouter()


class RunFromUrlRequest(BaseModel):
    url: HttpUrl


class ManualReplyRequest(BaseModel):
    tweet_id: str
    user_text: str
    author_id: str = "simulation_user"


@router.post("/reply")
async def manual_reply(payload: ManualReplyRequest):
    """
    Manually trigger an AI reply to a specific tweet.
    Useful for testing or simulating mentions (since Free Tier blocks read).
    """
    from ..tasks import generate_reply

    task = generate_reply.delay(
        user_text=payload.user_text,
        tweet_id=payload.tweet_id,
        author_id=payload.author_id
    )

    return {
        "status": "queued",
        "task_id": task.id,
        "simulated_mention": payload.user_text
    }


@router.post("/url")
async def run_from_url(payload: RunFromUrlRequest):
    """
    Automatically extract blog content from URL and generate tweet.
    
    This endpoint:
    1. Fetches the blog HTML
    2. Extracts title and content
    3. Queues tweet generation task
    4. Returns immediately
    """
    url = str(payload.url)

    try:
        extracted = extract_blog_from_url(url)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to extract blog: {str(e)}"
        )

    if not extracted["content"]:
        raise HTTPException(
            status_code=400,
            detail="No readable blog content found"
        )

    # Send to Celery
    task = generate_assets.delay(
        blog_text=extracted["content"],
        blog_url=url
    )

    return {
        "status": "queued",
        "task_id": task.id,
        "title": extracted["title"]
    }


@router.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """
    Check the status of a tweet generation task.
    """
    try:
        from celery.result import AsyncResult
        from ..tasks import celery

        task_result = AsyncResult(task_id, app=celery)
        
        response = {
            "task_id": task_id,
            "status": task_result.status,
        }

        if task_result.successful():
            response["result"] = task_result.result
        elif task_result.failed():
            response["error"] = str(task_result.result)
        
        # Add debug info
        response["debug"] = {
            "state": task_result.state,
            "ready": task_result.ready(),
            "info": str(task_result.info) if task_result.info else None
        }

        return response
        
    except Exception as e:
        return {
            "task_id": task_id,
            "status": "ERROR",
            "error": f"Failed to get task status: {str(e)}"
        }
