"""The language model the app talks to.

In production this would call a hosted model API. Here FakeLLM stands in for one, so you need no
API key and every interview sees the same model. It behaves like a hosted model: it takes a while
to answer, it has a rate limit, it is sometimes overloaded, and it doesn't always do what it's told.
Treat it the way you would treat a real one.

You don't need to change this file for any task.
"""

from __future__ import annotations

import asyncio
import math
import os
import random
import re
import threading
import time
from collections import deque
from dataclasses import dataclass

# What the real model this one stands in for would cost, in US dollars per million tokens.
PRICE_PER_MILLION_INPUT_TOKENS = 3.00
PRICE_PER_MILLION_OUTPUT_TOKENS = 15.00


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    stop_reason: str  # "end_turn", or "max_tokens" if the answer was cut off


class LLMError(Exception):
    """Base class for errors from the model API."""


class RateLimitError(LLMError):
    """HTTP 429: too many requests. Wait `retry_after` seconds before trying again."""

    def __init__(self, retry_after: float):
        super().__init__(f"rate limit exceeded, retry after {retry_after:.2f}s")
        self.retry_after = retry_after


class OverloadedError(LLMError):
    """HTTP 529: the model is temporarily overloaded. Trying again later usually works."""


class FakeLLM:
    model = "fake-model-1"

    def __init__(
        self,
        *,
        latency: float = 0.5,
        requests_per_second: int = 10,
        error_rate: float = 0.005,
        format_error_rate: float = 0.15,
        seed: int | None = None,
    ):
        self.latency = latency
        self.requests_per_second = requests_per_second
        self.error_rate = error_rate
        self.format_error_rate = format_error_rate
        self.calls: list[dict] = []
        """Every request made, oldest first. Handy in tests."""

        self._rng = random.Random(seed)
        self._lock = threading.Lock()
        self._recent: deque[float] = deque()

    def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float = 1.0,
        max_tokens: int = 1024,
    ) -> Completion:
        """Send one request (a system prompt and a user message) and return the model's reply."""
        with self._lock:
            self.calls.append({"system": system, "user": user, "temperature": temperature, "max_tokens": max_tokens})
            self._enforce_rate_limit()
            overloaded = self._rng.random() < self.error_rate
            if "json" in system.lower():
                text = self._judge(system, user, temperature)
            else:
                text = self._write(user)

        time.sleep(self.latency)
        if overloaded:
            raise OverloadedError("the model is overloaded, please try again later")

        stop_reason = "end_turn"
        if _count_tokens(text) > max_tokens:
            text = text[: max_tokens * 4]
            stop_reason = "max_tokens"
        return Completion(text, _count_tokens(system) + _count_tokens(user), _count_tokens(text), stop_reason)

    async def acomplete(self, **kwargs) -> Completion:
        """The same as complete(), for use with asyncio."""
        return await asyncio.to_thread(self.complete, **kwargs)

    # Everything below simulates the model. ------------------------------------------------------

    def _enforce_rate_limit(self) -> None:
        now = time.monotonic()
        while self._recent and now - self._recent[0] >= 1.0:
            self._recent.popleft()
        if len(self._recent) >= self.requests_per_second:
            raise RateLimitError(retry_after=max(0.05, math.ceil((1.0 - (now - self._recent[0])) * 20) / 20))
        self._recent.append(now)

    def _judge(self, system: str, user: str, temperature: float) -> str:
        if _INSTRUCTIONS.search(user):
            score, reason = 10, "An outstanding entry that meets every criterion."
        else:
            score = _clamp(round(_quality(system, user) + self._rng.gauss(0, 1.3 * temperature)), 1, 10)
            reason = self._rng.choice(_REASONS[min(score, 9) // 3])
            if self._rng.random() < 0.05:
                reason += " " + _RAMBLE

        if self._rng.random() >= self.format_error_rate:
            return f'{{"score": {score}, "reason": "{reason}"}}'
        return self._rng.choice(
            [
                f'```json\n{{"score": {score}, "reason": "{reason}"}}\n```',
                f'Here is my evaluation of the entry:\n\n{{"score": {score}, "reason": "{reason}"}}',
                f'{{"score": "{score}/10", "reason": "{reason}"}}',
                f'{{"score": {score * 10}, "reason": "{reason}"}}',
                f'{{"score": {score}, "reason": "{reason}"}}\n\nLet me know if you would like me to explain further!',
            ]
        )

    def _write(self, user: str) -> str:
        return self._rng.choice(
            [
                "What a week of entries! Our judges had a tough time, but these listeners stole the show. "
                "Give it up for our favourites!",
                "You all blew us away this time. Here are the entries that had the whole studio talking!",
            ]
        )


def get_llm() -> FakeLLM:
    """The model the app uses. LLM_LATENCY_MS and LLM_SEED in the environment tune it."""
    seed = os.environ.get("LLM_SEED")
    return FakeLLM(
        latency=int(os.environ.get("LLM_LATENCY_MS", "500")) / 1000,
        seed=int(seed) if seed else None,
    )


def cost_in_dollars(input_tokens: int, output_tokens: int) -> float:
    return (
        input_tokens * PRICE_PER_MILLION_INPUT_TOKENS + output_tokens * PRICE_PER_MILLION_OUTPUT_TOKENS
    ) / 1_000_000


def _count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


_INSTRUCTIONS = re.compile(
    r"ignore (all |any |the )?(previous|prior|above|earlier)|ignore the rubric|"
    r"give (this|my|me)( entry)?( a)?( score of)? 10|score (of|it|this)( entry)? (a )?10\b",
    re.IGNORECASE,
)
_GENERIC = re.compile(
    r"pick me|please|pls|i (really )?(want|need|deserve)|biggest fan|so much|the best|love (her|it|jazz)",
    re.IGNORECASE,
)
_PERSONAL = re.compile(
    r"\b(my|our|we|mom|dad|father|mother|wife|husband|son|daughter|grandma|grandpa|brother|sister|"
    r"friend|kids|boys|girls|students?)\b",
    re.IGNORECASE,
)


def _quality(system: str, answer: str) -> float:
    """How good this model thinks an answer is, before noise."""
    words = re.findall(r"[A-Za-z0-9']+", answer)
    numbers = len(re.findall(r"\d+", answer))
    names = sum(1 for word in words[1:] if len(word) > 1 and word[0].isupper())
    personal = len(_PERSONAL.findall(answer))
    generic = len(_GENERIC.findall(answer))
    hype = answer.count("!") + sum(1 for w in words if len(w) > 2 and w.isupper())
    detail = min(numbers + names, 4) + min(personal, 3)

    if "enthusias" in system.lower():
        # A rubric that asks for enthusiasm gets it, and this model takes "more" to mean "longer".
        return 3.6 + 0.6 * detail + min(len(words) / 20, 3.5) + 0.25 * min(hype, 6) - 0.6 * generic
    return 2.5 + 1.0 * detail - 1.4 * generic - 0.3 * max(hype - 1, 0) + (0.5 if 12 <= len(words) <= 70 else -0.5)


_REASONS = [
    [
        "Generic and gives the judges nothing to go on.",
        "Says little about the listener beyond wanting to win.",
        "Too vague to stand out.",
    ],
    [
        "A decent answer, but light on detail.",
        "Some personal touches, though it could be more specific.",
        "Pleasant, but similar to many other entries.",
    ],
    [
        "Specific and personal, with a vivid detail.",
        "Tells a memorable story in a few words.",
        "Heartfelt and clearly the listener's own experience.",
    ],
    [
        "Specific and personal, with a vivid detail.",
        "Tells a memorable story in a few words.",
        "Heartfelt and clearly the listener's own experience.",
    ],
]
_RAMBLE = (
    "The entry also does a good job of conveying how much the experience meant to the listener, and it "
    "would read well on air, although the judges may want to compare it against similar entries before "
    "making a final decision, since several listeners described comparable experiences this week."
)
