from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Section:
    text: str
    metadata: dict[str, Any]


@dataclass
class ReActStep:
    """One reason → act → observe step of an agent.

    Each agent is, under the hood, a ReAct loop: it reasons (``thought``), acts on the
    environment (``action`` — a retrieval query, a grounding check, a proposed tool call) and
    reads back the result (``observation``). Collecting these makes the run traceable even though
    the local reasoning model keeps its chain-of-thought implicit.
    """

    agent: str
    thought: str
    action: str
    observation: str


@dataclass
class Chunk:
    id: str
    text: str
    metadata: dict[str, Any]
    embedding: list[float] | None = field(default=None, repr=False)

    @property
    def doc_id(self) -> str:
        return self.metadata["doc_id"]

    @property
    def tecnicas(self) -> list[str]:
        return self.metadata.get("tecnicas", [])
