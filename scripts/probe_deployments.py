"""Check connectivity to the configured OpenRouter model."""

from app.llm_client import get_llm_client
from config.settings import settings


def main() -> None:
    response = get_llm_client().chat.completions.create(
        model=settings.openrouter_model,
        messages=[{"role": "user", "content": "Reply with OK."}],
        max_tokens=8,
    )
    print(f"Model {settings.openrouter_model}: {response.choices[0].message.content}")


if __name__ == "__main__":
    main()
