from __future__ import annotations

import json
import os
import ast
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class HuggingFaceInterpretationResult:
    attempted: bool
    status: str
    warnings: tuple[str, ...]
    provider: str
    model: str
    draft: dict[str, Any] | None


class HuggingFaceCvInterpreter:
    """Attempts AI enrichment from Hugging Face on every request.

    The adapter is mandatory to attempt, but returns degraded status if inference is not available.
    """

    def __init__(self) -> None:
        self._provider = "huggingface"
        self._model = os.getenv("MYEXPLITE_HF_MODEL", "google/flan-t5-small")
        self._token = os.getenv("HUGGINGFACEHUB_API_TOKEN", "")
        self._preferred_provider = os.getenv("MYEXPLITE_HF_PROVIDER", "hf-inference")

    def interpret(self, text: str) -> HuggingFaceInterpretationResult:
        prompt = self._build_prompt(text)

        try:
            from huggingface_hub import InferenceClient
        except Exception:
            return HuggingFaceInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(
                    "Hugging Face client is unavailable in this environment; continuing with deterministic draft.",
                ),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        if not self._token:
            return HuggingFaceInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(
                    "HUGGINGFACEHUB_API_TOKEN is not configured; continuing with deterministic draft.",
                ),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        try:
            parsed, model_name, attempt_failures = self._try_model_candidates(
                inference_client=InferenceClient,
                prompt=prompt,
            )

            if parsed:
                return HuggingFaceInterpretationResult(
                    attempted=True,
                    status="success",
                    warnings=self._success_warnings(model_name),
                    provider=self._provider,
                    model=model_name,
                    draft=parsed,
                )

            warning = self._build_failure_warning(attempt_failures)

            return HuggingFaceInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(warning,),
                provider=self._provider,
                model=self._model,
                draft=None,
            )
        except Exception as exc:
            error_detail = str(exc).replace("\n", " ").strip()
            if error_detail:
                error_detail = f"{type(exc).__name__}: {error_detail[:180]}"
            else:
                error_detail = type(exc).__name__

            return HuggingFaceInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(
                    f"Hugging Face inference failed ({error_detail}); continuing with deterministic draft.",
                ),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

    def _build_prompt(self, text: str) -> str:
        truncated = text[:4000]
        return (
            "Extract a structured CV draft from the following text. "
            "Return one valid JSON object only. Do not use markdown, comments, or explanations. "
            "Use exactly this shape: "
            '{"profile":{"name":"","jobTitle":"","linkedIn":"","gitHub":"","biography":""},'
            '"education":{"studies":[],"certifications":[],"courses":[]},'
            '"skills":{"toolsAndTechnologies":[],"languages":[],"functionals":[],"personal":[]},'
            '"professionalExperience":[]}. '
            "Keep unknown values empty. For skill arrays, use objects with a name field.\n\n"
            f"CV_TEXT:\n{truncated}"
        )

    def _try_model_candidates(
        self,
        inference_client: Any,
        prompt: str,
    ) -> tuple[dict[str, Any] | None, str, list[str]]:
        attempt_failures: list[str] = []

        for model_name in self._model_candidates():
            parsed, failures = self._infer_with_model(
                inference_client=inference_client,
                model_name=model_name,
                prompt=prompt,
            )

            if parsed:
                return parsed, model_name, attempt_failures

            attempt_failures.append(self._summarize_model_failure(model_name, failures))

        return None, self._model, attempt_failures

    def _model_candidates(self) -> list[str]:
        candidates = [self._model, *self._fallback_models()]
        seen_models: set[str] = set()
        normalized_candidates: list[str] = []

        for candidate in candidates:
            normalized = candidate.strip()
            if normalized and normalized not in seen_models:
                seen_models.add(normalized)
                normalized_candidates.append(normalized)

        return normalized_candidates

    def _success_warnings(self, model_name: str) -> tuple[str, ...]:
        warnings: list[str] = []

        if model_name != self._model:
            warnings.append(f"Configured model '{self._model}' was unavailable; used fallback model '{model_name}'.")

        return tuple(warnings)

    def _build_failure_warning(self, attempt_failures: list[str]) -> str:
        if not attempt_failures:
            return "Hugging Face response was not parseable as draft JSON; continuing with deterministic draft."

        failure_summary = " | ".join(attempt_failures).replace("\n", " ").strip()
        return f"Hugging Face inference failed ({failure_summary}); continuing with deterministic draft."

    def _infer_with_model(
        self,
        inference_client: Any,
        model_name: str,
        prompt: str,
    ) -> tuple[dict[str, Any] | None, list[str]]:
        client = self._create_client(inference_client=inference_client, model_name=model_name)
        payload, failures = self._run_inference(client=client, prompt=prompt)
        parsed = self._parse_response(payload) if payload else None

        if parsed:
            return parsed, failures

        if self._should_retry_with_auto_provider(failures):
            fallback_client = inference_client(model=model_name, token=self._token)
            fallback_payload, fallback_failures = self._run_inference(
                client=fallback_client,
                prompt=prompt,
            )
            fallback_parsed = self._parse_response(fallback_payload) if fallback_payload else None
            failures.extend(f"auto-provider {failure}" for failure in fallback_failures)
            if fallback_parsed:
                return fallback_parsed, failures

        return None, failures

    def _create_client(self, inference_client: Any, model_name: str) -> Any:
        if self._preferred_provider == "auto":
            return inference_client(model=model_name, token=self._token)

        return inference_client(
            model=model_name,
            token=self._token,
            provider=self._preferred_provider,
        )

    def _fallback_models(self) -> list[str]:
        configured = os.getenv(
            "MYEXPLITE_HF_FALLBACK_MODELS",
            "mistralai/Mistral-7B-Instruct-v0.3,meta-llama/Llama-3.1-8B-Instruct,Qwen/Qwen2.5-7B-Instruct,google/flan-t5-small",
        )
        return [model.strip() for model in configured.split(",") if model.strip()]

    def _run_inference(self, client: Any, prompt: str) -> tuple[str | list[Any] | None, list[str]]:
        payload: str | list[Any] | None = None
        failures: list[str] = []

        try:
            chat_response = client.chat_completion(
                messages=[
                    {
                        "role": "system",
                        "content": "Return only valid JSON matching the requested CV draft schema.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=500,
            )
            payload = self._extract_chat_payload(chat_response)
        except Exception as exc:
            failures.append(f"chat_completion {type(exc).__name__}: {exc}")

        if not payload:
            try:
                payload = client.text_generation(
                    prompt,
                    max_new_tokens=500,
                    temperature=0.1,
                    return_full_text=False,
                )
            except Exception as exc:
                failures.append(f"text_generation {type(exc).__name__}: {exc}")

        return payload, failures

    def _should_retry_with_auto_provider(self, failures: list[str]) -> bool:
        if self._preferred_provider != "hf-inference":
            return False

        combined = " | ".join(failures).lower()
        return "model not supported by provider" in combined

    def _summarize_model_failure(self, model_name: str, failures: list[str]) -> str:
        combined = " | ".join(failures).lower()

        if not failures:
            reason = "empty or unparsable response"
        elif "not supported by any provider" in combined:
            reason = "unsupported by available providers"
        elif "model not supported by provider" in combined:
            reason = f"unsupported by provider {self._preferred_provider}"
        elif "gated" in combined or "access" in combined:
            reason = "access not granted"
        elif "unauthorized" in combined or "401" in combined:
            reason = "token unauthorized"
        elif "rate" in combined or "429" in combined:
            reason = "rate limited"
        elif "timeout" in combined or "timed out" in combined:
            reason = "timed out"
        else:
            reason = "request failed or response was not parseable"

        return f"{model_name}: {reason}"

    def _parse_response(self, response: str | list[Any] | dict[str, Any]) -> dict[str, Any] | None:
        normalized_response = self._normalize_response(response)
        if isinstance(normalized_response, dict):
            return normalized_response

        payload = str(normalized_response).strip()
        if not payload:
            return None

        payload = self._strip_json_fence(payload)
        candidate = self._extract_json_candidate(payload)
        if not candidate:
            return None

        parsed = self._load_json_candidate(candidate)
        return parsed if isinstance(parsed, dict) else None

    def _normalize_response(self, response: str | list[Any] | dict[str, Any]) -> str | dict[str, Any]:
        if isinstance(response, dict):
            direct_text = self._extract_generated_text(response)
            return direct_text if direct_text else response

        if isinstance(response, list):
            return "\n".join(self._response_item_to_text(item) for item in response)

        return response

    def _response_item_to_text(self, item: Any) -> str:
        if not isinstance(item, dict):
            return str(item)

        generated_text = self._extract_generated_text(item)
        return generated_text if generated_text else json.dumps(item)

    def _extract_json_candidate(self, payload: str) -> str | None:
        start = payload.find("{")
        end = payload.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None

        return payload[start : end + 1]

    def _load_json_candidate(self, candidate: str) -> Any:
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            try:
                return ast.literal_eval(candidate)
            except (SyntaxError, ValueError):
                return None

    def _strip_json_fence(self, payload: str) -> str:
        stripped = payload.strip()
        if not stripped.startswith("```"):
            return stripped

        lines = stripped.splitlines()
        if len(lines) >= 3 and lines[0].startswith("```") and lines[-1].strip() == "```":
            return "\n".join(lines[1:-1]).strip()

        return stripped.strip("`").strip()

    def _extract_generated_text(self, response: dict[str, Any]) -> str | None:
        for key in ["generated_text", "text", "content"]:
            value = response.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()

        return None

    def _extract_chat_payload(self, response: Any) -> str | None:
        choices = self._read_choices(response)
        if not choices:
            return None

        message = self._read_message(choices[0])
        content = self._read_content(message)

        if isinstance(content, str):
            stripped = content.strip()
            return stripped if stripped else None

        if isinstance(content, list):
            return self._join_content_segments(content)

        return None

    def _read_choices(self, response: Any) -> list[Any] | None:
        choices = getattr(response, "choices", None)
        if choices is None and isinstance(response, dict):
            choices = response.get("choices")

        return choices if isinstance(choices, list) else None

    def _read_message(self, first_choice: Any) -> Any:
        message = getattr(first_choice, "message", None)
        if message is None and isinstance(first_choice, dict):
            message = first_choice.get("message")

        return message

    def _read_content(self, message: Any) -> Any:
        if message is None:
            return None

        content = getattr(message, "content", None)
        if content is None and isinstance(message, dict):
            content = message.get("content")

        return content

    def _join_content_segments(self, content: list[Any]) -> str | None:
        parts: list[str] = []

        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str) and text.strip():
                    parts.append(text.strip())
            elif isinstance(item, str) and item.strip():
                parts.append(item.strip())

        if not parts:
            return None

        return "\n".join(parts)
