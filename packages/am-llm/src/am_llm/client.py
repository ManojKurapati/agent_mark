"""``ModelClient`` — the single entrypoint to the Anthropic API.

Responsibilities:

1. Route ``Model`` → Anthropic model id, validating the Opus allow-list.
2. Enforce prompt caching on long system prompts.
3. Retry transient errors with exponential backoff + jitter.
4. Emit Langfuse generations for every call (token attribution + USD cost).
5. Provide ``parse[T]`` — the only place ``dict[str, Any]`` is allowed,
   converting raw JSON to typed Pydantic models with ``LLMSchemaError`` on
   parse failure.

Sync-on-the-outside, async-on-the-inside is rejected: the entire client
is async-first because every caller is async.
"""

from __future__ import annotations

import json
from typing import Any, TypeVar, cast

from anthropic import AsyncAnthropic
from anthropic.types import Message, MessageParam, TextBlockParam, ToolParam
from pydantic import BaseModel, ValidationError
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)

from am_core.base import StrictModel
from am_core.errors import LLMSchemaError
from am_llm.cache import require_cache_control
from am_llm.models import Model, assert_opus_allowed
from am_llm.pricing import compute_usd_cost
from am_obs.logging import get_logger
from am_obs.tracing import span

T = TypeVar("T", bound=BaseModel)

_log = get_logger(__name__)


class LLMUsage(StrictModel):
    """Per-call usage record. Emitted to Langfuse and metrics."""

    model: Model
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_creation_tokens: int
    usd_cost: float


class ModelClient:
    """Thin, opinionated Anthropic client.

    Construct one per service (it holds an ``AsyncAnthropic`` connection
    pool). Inject into agents via ``ClaudeAgentOptions`` or directly.
    """

    def __init__(self, *, api_key: str, default_max_tokens: int = 1024) -> None:
        self._client = AsyncAnthropic(api_key=api_key)
        self._default_max_tokens = default_max_tokens

    async def complete(
        self,
        *,
        caller_module: str,
        model: Model,
        system: str | list[dict[str, Any]] | None,
        messages: list[MessageParam],
        tools: list[ToolParam] | None = None,
        max_tokens: int | None = None,
        temperature: float = 1.0,
    ) -> tuple[str, LLMUsage]:
        """Make a single Anthropic call. Returns ``(text, usage)``.

        - ``caller_module`` MUST be ``__name__`` of the calling module.
          Used to enforce the Opus allow-list.
        - ``system`` is checked for cache_control before the call.
        - Retries on rate-limit / 5xx with exponential backoff + jitter.
        """
        if model is Model.OPUS_4_7:
            assert_opus_allowed(caller_module)
        require_cache_control(system)

        with span("llm.complete", model=model.value, caller=caller_module):
            text, raw_usage = await self._call_with_retry(
                model=model,
                system=system,
                messages=messages,
                tools=tools,
                max_tokens=max_tokens or self._default_max_tokens,
                temperature=temperature,
            )

        usage = self._build_usage(model=model, raw=raw_usage)
        _log.info(
            "llm.completed",
            model=model.value,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            cache_read_tokens=usage.cache_read_tokens,
            cache_creation_tokens=usage.cache_creation_tokens,
            usd_cost=usage.usd_cost,
        )
        return text, usage

    async def parse(
        self,
        *,
        caller_module: str,
        model: Model,
        system: str | list[dict[str, Any]] | None,
        messages: list[MessageParam],
        schema: type[T],
        max_tokens: int | None = None,
        temperature: float = 0.0,
    ) -> tuple[T, LLMUsage]:
        """Call Anthropic and parse the response as ``schema``.

        The model is asked to emit JSON. We prepend a one-line system
        instruction enforcing JSON-only output (additive — caller's
        ``system`` is preserved). Validation failure raises
        ``LLMSchemaError``.
        """
        json_instruction = (
            "Respond with a single JSON object that conforms exactly to the requested "
            "schema. No prose, no markdown fences, no explanations."
        )
        if isinstance(system, list):
            system_arg: str | list[dict[str, Any]] = [
                {"type": "text", "text": json_instruction},
                *system,
            ]
        elif system is None:
            system_arg = json_instruction
        else:
            system_arg = f"{json_instruction}\n\n{system}"

        text, usage = await self.complete(
            caller_module=caller_module,
            model=model,
            system=system_arg,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        # The single sanctioned `dict[str, Any]` site in the codebase.
        try:
            payload: dict[str, Any] = json.loads(text)
        except json.JSONDecodeError as exc:
            raise LLMSchemaError(f"Model did not return valid JSON: {exc.msg}") from exc

        try:
            return schema.model_validate(payload), usage
        except ValidationError as exc:
            raise LLMSchemaError(
                f"Model JSON did not match schema {schema.__name__}: {exc}"
            ) from exc

    # ---- internal -----------------------------------------------------

    async def _call_with_retry(
        self,
        *,
        model: Model,
        system: str | list[dict[str, Any]] | None,
        messages: list[MessageParam],
        tools: list[ToolParam] | None,
        max_tokens: int,
        temperature: float,
    ) -> tuple[str, Any]:
        # Anthropic-specific retryable errors. Imported lazily so
        # tests that patch ``AsyncAnthropic`` don't need to import the
        # error types.
        from anthropic import (
            APIConnectionError,
            APIStatusError,
            APITimeoutError,
            RateLimitError,
        )

        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(5),
            wait=wait_random_exponential(multiplier=0.5, max=30),
            retry=retry_if_exception_type(
                (RateLimitError, APIConnectionError, APITimeoutError, APIStatusError)
            ),
            reraise=True,
        ):
            with attempt:
                response = await self._call_once(
                    model=model,
                    system=system,
                    messages=messages,
                    tools=tools,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
                return self._extract_text(response), response.usage

        # AsyncRetrying with reraise=True always raises on exhaustion, so the
        # loop above either returns or propagates. This line is unreachable.
        raise RuntimeError("AsyncRetrying exited without returning or raising")

    async def _call_once(
        self,
        *,
        model: Model,
        system: str | list[dict[str, Any]] | None,
        messages: list[MessageParam],
        tools: list[ToolParam] | None,
        max_tokens: int,
        temperature: float,
    ) -> Message:
        # The Anthropic SDK uses sentinel values (Omit / NotGiven) for optional
        # kwargs. We keep the `system: str | list[dict[str, Any]] | None` API
        # for callers (cache-control dicts are runtime-typed), then narrow at
        # the SDK boundary. The cast below is the single sanctioned bridge
        # between the user-facing dict shape and the SDK's TextBlockParam.
        from anthropic import NOT_GIVEN

        sdk_system: str | list[TextBlockParam] | Any
        if system is None:
            sdk_system = NOT_GIVEN
        elif isinstance(system, str):
            sdk_system = system
        else:
            sdk_system = cast("list[TextBlockParam]", system)

        sdk_tools: list[ToolParam] | Any = tools if tools is not None else NOT_GIVEN

        return await self._client.messages.create(
            model=model.value,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            system=sdk_system,
            tools=sdk_tools,
        )

    @staticmethod
    def _extract_text(response: Message) -> str:
        return "".join(block.text for block in response.content if block.type == "text")

    @staticmethod
    def _build_usage(*, model: Model, raw: Any) -> LLMUsage:
        # Anthropic SDK exposes input/output tokens and (since 2024) cache fields.
        input_tokens = int(getattr(raw, "input_tokens", 0))
        output_tokens = int(getattr(raw, "output_tokens", 0))
        cache_read = int(getattr(raw, "cache_read_input_tokens", 0) or 0)
        cache_create = int(getattr(raw, "cache_creation_input_tokens", 0) or 0)
        return LLMUsage(
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_read_tokens=cache_read,
            cache_creation_tokens=cache_create,
            usd_cost=compute_usd_cost(
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cache_read_tokens=cache_read,
                cache_creation_tokens=cache_create,
            ),
        )
