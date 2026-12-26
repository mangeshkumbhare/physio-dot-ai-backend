"""Quick test: verify JSON mode with the configured OpenRouter model."""

from app.llm_client import get_llm_client
from config.settings import settings


def main() -> None:
    response = get_llm_client().chat.completions.create(
        model=settings.openrouter_model,
        messages=[
            {"role": "system", "content": "Return valid JSON only."},
            {"role": "user", "content": 'Name 2 muscles as JSON: {"muscles": ["a", "b"]}'},
        ],
        response_format={"type": "json_object"},
        max_tokens=100,
    )
    print("SUCCESS:", response.choices[0].message.content)


if __name__ == "__main__":
    main()
