# FastAPI + Celery Backend

## Run with Docker
1. cp .env.example .env
2. Add your OPENAI_API_KEY
3. docker-compose up --build

## Test webhook
curl -X POST http://localhost:8000/webhook/blog-published \
 -H "Content-Type: application/json" \
 -d '{"url":"http://example.com","title":"Test","content":"Hello world"}'
