import os

from dotenv import load_dotenv


load_dotenv()


def _required_env(primary_key: str, fallback_key: str | None = None) -> str:
    value = os.getenv(primary_key)
    if not value and fallback_key:
        value = os.getenv(fallback_key)
    if not value:
        if fallback_key:
            raise ValueError(
                f"Missing environment variable '{primary_key}' or '{fallback_key}' in .env."
            )
        raise ValueError(f"Missing environment variable '{primary_key}' in .env.")
    return value


SERP_API_KEY = _required_env("SERP_API_KEY")
GEMINI_API_KEY = _required_env("GEMINI_API_KEY", "GOOGLE_API_KEY")

