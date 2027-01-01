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

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is missing from .env"
            )

        self.model = ChatOpenAI(
            model=os.getenv(
                "VERIQ_MODEL",
                "gpt-4.1-mini"
            ),
            temperature=0.1,
            api_key=api_key,
            model_kwargs={
                "response_format": {
                    "type": "json_object"
                }
            }
        )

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