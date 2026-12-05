"""Optional LLM adapter. Local-first, off by default.

The deterministic engine is the poet of record. An LLM is a *revision* adapter:
it receives the brief, the assembled draft, and the critic's demands, and returns
a rewritten poem. Nothing here runs unless the user asks for it.

Remote endpoints are refused unless ``allow_remote=True`` is passed explicitly.
That keeps the default promise: no credentials and no text leave the machine.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from jinja2 import Environment, PackageLoader

from .brief import PoeticBrief
from .critic import Critique
from .model import Poem, poem_from_text

_ENV = Environment(
    loader=PackageLoader("mythos", "templates"),
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
)
_REVISION_TEMPLATE = _ENV.get_template("revision.j2")


class LLMError(RuntimeError):
    pass


@dataclass
class OpenAICompatibleClient:
    base_url: str = "http://127.0.0.1:11434/v1"
    model: str = "llama3.1"
    api_key: str | None = None
    timeout: float = 120.0
    allow_remote: bool = False
    temperature: float = 0.8

    def __post_init__(self) -> None:
        parsed = urlparse(self.base_url)
        host = (parsed.hostname or "").lower()
        local = host in {"127.0.0.1", "localhost", "::1", "0.0.0.0"}
        if not local and not self.allow_remote:
            raise LLMError(
                f"refusing non-local endpoint {self.base_url!r}; pass --allow-remote "
                "only if you intend the poem and brief to leave this machine"
            )
        if parsed.scheme not in {"http", "https"}:
            raise LLMError("base_url must be http or https")

    def complete(self, system: str, user: str) -> str:
        url = self.base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.model,
            "temperature": self.temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except Exception as error:  # noqa: BLE001 - surface the provider's error
            raise LLMError(f"LLM request failed: {error}") from error
        try:
            return body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise LLMError(f"unexpected LLM response: {body!r}") from error


SYSTEM = (
    "You are a careful poet. You keep the doctrine of the brief, you do not merge "
    "religious traditions into one wisdom, and you do not use clichés. You return "
    "only the poem: four quatrains, one line per line, no titles, no commentary."
)


def revision_prompt(brief: PoeticBrief, poem: Poem, critique: Critique) -> str:
    return _REVISION_TEMPLATE.render(
        brief=brief, poem=poem, critique=critique
    ).strip()


def revise(
    client: OpenAICompatibleClient,
    brief: PoeticBrief,
    poem: Poem,
    critique: Critique,
) -> Poem:
    text = client.complete(SYSTEM, revision_prompt(brief, poem, critique))
    return poem_from_text(brief, text)
