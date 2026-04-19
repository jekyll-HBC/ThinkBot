import anthropic
from .prompt import SYSTEM_PROMPT, build_user_message

BASE_URL = "http://1.95.142.151:3000"


def get_plan(scene_description: str, instruction: str, model: str = "claude-sonnet-4-6") -> str:
    """Call Claude API and return raw response text."""
    client = anthropic.Anthropic(
        api_key="sk-qSpbNBb8armJyAqm2KIVB5HThBz5GT5CtZpb8VqMQBf9Cy3Z",
        base_url=BASE_URL,
    )

    message = client.messages.create(
        model=model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": build_user_message(scene_description, instruction)}
        ]
    )

    return message.content[0].text
