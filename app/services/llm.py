from openai import OpenAI
from app.core.config import Settings


def get_llm_client(settings: Settings):
    return OpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url
    )


async def generate_reply(message: str, settings: Settings) -> str:
    client = get_llm_client(settings)

    response = client.chat.completions.create(
        model=settings.model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": message}
        ]
    )

    return response.choices[0].message.content

# import httpx
# from app.core.config import Settings

# async def generate_reply(message: str, settings: Settings) -> str:
#     headers = {
#         "Authorization": f"Bearer {settings.api_key}",
#         "Content-Type": "application/json",
#     }

#     payload = {
#         "model": getattr(settings, "model", "gpt-4o-mini"),
#         "messages": [
#             {"role": "system", "content": "You are a helpful assistant."},
#             {"role": "user", "content": message},
#         ],
#         "temperature": 0.2,
#     }

#     timeout = httpx.Timeout(20.0)
#     async with httpx.AsyncClient(timeout=timeout) as client:
#         r = await client.post(settings.base_url, headers=headers, json=payload)
#         r.raise_for_status()
#         data = r.json()

#     return data["choices"][0]["message"]["content"]
