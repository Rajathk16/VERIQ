import os
import json

from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


load_dotenv()


class BaseAgent:
    """
    Shared foundation for VERIQ AI agents.
    """

    def __init__(self, agent_name: str):

        self.agent_name = agent_name

        groq_api_key = os.getenv("GROQ_API_KEY")
        openai_api_key = os.getenv("OPENAI_API_KEY")

        def _is_valid_key(key: str | None) -> bool:
            return bool(key and key.strip() and not key.strip().startswith("your_"))

        if _is_valid_key(groq_api_key):
            api_key = groq_api_key
            base_url = (
                os.getenv("OPENAI_BASE_URL")
                or "https://api.groq.com/openai/v1"
            )
            env_model = os.getenv("VERIQ_MODEL")
            # Avoid sending the OpenAI default model name to Groq.
            model = (
                env_model
                if env_model and env_model != "gpt-4.1-mini"
                else "openai/gpt-oss-120b"
            )
        elif _is_valid_key(openai_api_key):
            api_key = openai_api_key
            base_url = os.getenv("OPENAI_BASE_URL") or None
            model = os.getenv("VERIQ_MODEL", "gpt-4.1-mini")
        else:
            raise RuntimeError(
                "GROQ_API_KEY or OPENAI_API_KEY is missing from .env"
            )

        kwargs = {
            "model": model,
            "temperature": 0.1,
            "api_key": api_key,
            "model_kwargs": {
                "response_format": {
                    "type": "json_object"
                }
            }
        }

        if base_url:
            kwargs["base_url"] = base_url

        self.model = ChatOpenAI(**kwargs)

    def analyze(
        self,
        system_prompt: str,
        evidence: dict
    ) -> dict:

        if not isinstance(evidence, dict):
            raise ValueError(
                "Evidence must be a dictionary"
            )

        messages = [
            (
                "system",
                system_prompt
                + "\nReturn only a valid JSON object. "
                + "Do not invent facts, statistics, "
                + "events, sources or transaction details. "
                + "Explicitly mention missing evidence."
            ),
            (
                "human",
                json.dumps(
                    evidence,
                    ensure_ascii=False,
                    default=str
                )
            )
        ]

        try:

            response = self.model.invoke(messages)

            content = response.content

            if isinstance(content, list):
                content = "".join(
                    item.get("text", "")
                    for item in content
                    if isinstance(item, dict)
                )

            if not isinstance(content, str):
                raise ValueError(
                    "LLM returned unexpected content"
                )

            result = json.loads(content)

            if not isinstance(result, dict):
                raise ValueError(
                    "Agent response must be a JSON object"
                )

            return {
                "agent": self.agent_name,
                "status": "success",
                "analysis": result
            }

        except Exception as exc:

            raise RuntimeError(
                f"{self.agent_name} failed: {exc}"
            ) from exc