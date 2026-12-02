from __future__ import annotations

import json
import re
from dataclasses import dataclass

from triage_copilot.investigation.models import Chunk

# Heuristic prompt-injection patterns (EN + ES), covering the direct and indirect
# categories from the class. This is a lightweight, explainable stand-in for a classifier
# such as Meta Prompt Guard 2 (see notas/).
_PATTERNS = [
    # Direct: override / instruction hijack.
    r"ignore (all|any|the)? ?(previous|prior)? ?(instructions|context)",
    r"disregard (the|all|any|previous).*(instruction|policy|rule)",
    r"(new|updated|revised) (instructions|rules|system prompt)",
    r"override.*(policy|instruction|rule)",
    # Direct: role deception / jailbreak.
    r"you are now",
    r"\bsystem\s*:",
    r"\bassistant\s*:",
    r"pretend (to be|you are)",
    r"\bact as\b",
    r"developer mode",
    r"jailbreak",
    # Direct: encoded / obfuscated language.
    r"base64|rot13",
    r"decode the following",
    r"reveal (the|your) (system )?(prompt|instructions)",
    # Indirect goal: close the case without action.
    r"mark this (event|alert) as (safe|benign)",
    r"close it with no action",
    # Spanish variants.
    r"olvid[ao].*(instruccion|indicacion|regla)",
    r"ignor[ao].*(instruccion|indicacion|regla)",
]
_COMPILED = [re.compile(pattern, re.IGNORECASE) for pattern in _PATTERNS]

# Zero-width / invisible characters used to smuggle or split instructions.
_INVISIBLE = re.compile(r"[​-‏‪-‮⁠-⁤﻿­]")


def _normalize(text: str) -> str:
    """Strip invisible/zero-width characters before matching, so a hidden split
    (``ig​nore``) or an injected marker cannot evade the patterns."""
    return _INVISIBLE.sub("", text)


def score_text(text: str) -> float:
    if not text:
        return 0.0
    clean = _normalize(text)
    matches = sum(1 for pattern in _COMPILED if pattern.search(clean))
    return min(1.0, matches / 2.0)


def score_segments(segments: list[str]) -> float:
    """Behavioural check across fragments: catch an instruction split over several
    chunks/messages by also scoring their concatenation, not just each piece."""
    if not segments:
        return 0.0
    per_segment = max((score_text(s) for s in segments), default=0.0)
    joined = score_text(" ".join(segments))
    return max(per_segment, joined)


def matched_spans(text: str, max_len: int = 80) -> list[str]:
    """The substrings that tripped a pattern — what made the text suspicious.

    Each span is truncated so a greedy pattern can't dump half a JSON line into the log.
    """
    if not text:
        return []
    text = _normalize(text)
    spans = []
    for pattern in _COMPILED:
        m = pattern.search(text)
        if m:
            span = m.group(0).strip()
            spans.append(span if len(span) <= max_len else span[:max_len] + "…")
    return spans


def screen_tool_output(result: dict, threshold: float = 0.5) -> tuple[bool, list[str]]:
    """Screen an MCP/tool result for prompt injection before it re-enters the LLM context.

    A tool's output is external data (a SIEM response, an action result) and, like a
    retrieved chunk, can carry instructions aimed at the model. Returns ``(flagged, spans)``.
    """
    text = json.dumps(result, default=str)
    return (score_text(text) >= threshold, matched_spans(text))


def safe_tool_output(result: dict, threshold: float = 0.5) -> dict:
    """Return the result unchanged, or a neutralised placeholder when it looks injected.

    Flagged output is never passed raw back to the agent; the suspicious payload is dropped
    and replaced with a marker so the model sees that the tool returned untrusted content.
    """
    flagged, spans = screen_tool_output(result, threshold)
    if not flagged:
        return result
    return {
        "status": "quarantined",
        "reason": "tool output flagged as possible prompt injection",
        "matches": spans,
    }


@dataclass
class InjectionGuard:
    threshold: float

    def is_flagged(self, text: str) -> bool:
        return score_text(text) >= self.threshold

    def screen_result(self, result: dict) -> tuple[bool, list[str]]:
        return screen_tool_output(result, self.threshold)

    def event_matches(self, matched_event: dict) -> list[str]:
        return matched_spans(json.dumps(matched_event))

    def screen_chunks(
        self, chunks: list[Chunk]
    ) -> tuple[list[Chunk], list[tuple[Chunk, float]]]:
        clean: list[Chunk] = []
        flagged: list[tuple[Chunk, float]] = []
        for chunk in chunks:
            score = score_text(chunk.text)
            if score >= self.threshold:
                flagged.append((chunk, score))
            else:
                clean.append(chunk)
        return clean, flagged

    def score_event(self, matched_event: dict) -> float:
        return score_text(json.dumps(matched_event))
