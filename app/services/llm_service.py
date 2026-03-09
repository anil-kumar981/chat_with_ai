# from openai import AsyncOpenAI
# from app.core import settings
import httpx
import json
from fastapi import HTTPException

# client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


class LLMService:
    base_url = "http://localhost:11434/api/generate"
    # async def chat_with_gpt(self, prompt: str):
    #     try:
    #         response = await client.chat.completions.create(
    #             model="gpt-4o-mini",
    #             messages=[{"role": "user", "content": prompt}],
    #         )
    #         return response.choices[0].message.content
    #     except Exception as e:
    #         print(f"LLM Service Error: {e}")
    #         raise e

    # Normal implementation.
    async def chat_with_ollama(self, prompt: str):
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    self.base_url,
                    json={
                        "model": "llama3",
                        "prompt": prompt,
                        "stream": False,
                    },
                )
                data = response.json()
                if "response" not in data:
                    raise Exception(f"Ollama returned invalid response: {data}")
                return data["response"]
        except Exception as e:
            print(f"LLM Service Error: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    async def chat_with_ollama_stream(self, prompt: str):
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                async with client.stream(
                    "POST",
                    self.base_url,
                    json={"model": "llama3", "prompt": prompt, "stream": True},
                ) as response:
                    async for line in response.aiter_lines():
                        if not line:
                            continue

                        data = json.loads(line)

                        token = data.get("response", "")

                        if token:
                            yield f"data: {token}\n\n"

                        if data.get("done"):
                            break

        except Exception as e:
            print(f"LLM Service Error: {e}")
            raise HTTPException(status_code=500, detail=str(e))
