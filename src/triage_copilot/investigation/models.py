from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Section(BaseModel):
    text: str
    metadata: dict[str, Any]


class ReActStep(BaseModel):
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


class Chunk(BaseModel):
    # Embeddings are plain float lists but may also be set to a numpy array by an
    # adapter, so allow arbitrary types and skip assignment validation on the hot path.
    model_config = ConfigDict(arbitrary_types_allowed=True, validate_assignment=False)

    id: str
    text: str
    metadata: dict[str, Any]
    embedding: Any = Field(default=None, repr=False)

    @property
    def doc_id(self) -> str:
        return self.metadata["doc_id"]

    @property
    def tecnicas(self) -> list[str]:
        return self.metadata.get("tecnicas", [])
