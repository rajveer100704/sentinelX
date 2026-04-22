import os
# Support both modern ^1.0.0 and older openai package versions
try:
    from openai import AsyncOpenAI
    _HAS_NEW_OPENAI = True
except ImportError:
    import openai
    _HAS_NEW_OPENAI = False

class OpenAIClient:
    async def generate(self, prompt: str, model: str) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("openai_key_missing")
            
        try:
            if _HAS_NEW_OPENAI:
                client = AsyncOpenAI(api_key=api_key)
                response = await client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    timeout=8.0
                )
                return response.choices[0].message.content
            else:
                import openai
                openai.api_key = api_key
                response = await openai.ChatCompletion.acreate(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    request_timeout=8.0
                )
                return response["choices"][0]["message"]["content"]
        except Exception as e:
            # Let the router handle classification and fallback
            err_type = "openai_timeout" if "timeout" in str(e).lower() else "openai_failure"
            raise RuntimeError(err_type) from e

