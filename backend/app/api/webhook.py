from fastapi import APIRouter, Request
from ..tasks import generate_assets

router = APIRouter()

@router.post("/blog-published")
async def blog_published(req: Request):
    data = await req.json()
    blog_url = data.get("url", "")
    blog_content = data.get("content", "")
    generate_assets.delay(blog_content, blog_url)
    return {"status": "queued"}
