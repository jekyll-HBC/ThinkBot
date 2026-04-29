import os
import openai
from planner.prompt import parse_plan


class DeepSeekClient:
    def __init__(self, api_key: str = None):
        key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not key:
            raise ValueError("DEEPSEEK_API_KEY not set and no api_key provided")
        self._client = openai.OpenAI(api_key=key, base_url="https://api.deepseek.com")

    def plan(self, system_prompt: str, user_message: str, failure_context: str = None) -> dict:
        messages = [{"role": "system", "content": system_prompt}]
        if failure_context:
            messages.append({"role": "user", "content": user_message})
            messages.append({"role": "assistant", "content": "I will retry."})
            messages.append({"role": "user", "content": f"Previous attempt failed: {failure_context}\nPlease try again."})
        else:
            messages.append({"role": "user", "content": user_message})
        response = self._client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.0,
        )
        raw = response.choices[0].message.content
        print(f"[LLM RAW] {raw[:300]}")
        return parse_plan(raw)
