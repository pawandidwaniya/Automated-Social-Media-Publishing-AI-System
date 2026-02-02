from openai import OpenAI
from .config import settings

# Initialize DeepSeek client (OpenAI-compatible API)
client = OpenAI(
    api_key=settings.DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

def generate_text(prompt: str) -> str:
    """
    Generate text using DeepSeek's LLM.
    Uses the deepseek-chat model which is cost-effective and powerful.
    """
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}]
    )
    return resp.choices[0].message.content
