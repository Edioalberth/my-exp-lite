from __future__ import annotations

import ast
import json
import os
from dataclasses import dataclass
from typing import Any
from pydantic import BaseModel, Field, ValidationError
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

JSON_CONTENT_TYPE = "application/json"


@dataclass(frozen=True)
class GroqInterpretationResult:
    attempted: bool
    status: str
    warnings: tuple[str, ...]
    provider: str
    model: str
    draft: dict[str, Any] | None


class _DraftProfile(BaseModel):
    name: str | None = None
    jobTitle: str | None = None
    linkedIn: str | None = None
    gitHub: str | None = None
    biography: str | None = None


class _DraftEducation(BaseModel):
    studies: list[dict[str, Any]] = Field(default_factory=list)
    certifications: list[dict[str, Any]] = Field(default_factory=list)
    courses: list[dict[str, Any]] = Field(default_factory=list)


class _DraftSkills(BaseModel):
    toolsAndTechnologies: list[dict[str, Any]] = Field(default_factory=list)
    languages: list[dict[str, Any]] = Field(default_factory=list)
    functionals: list[dict[str, Any]] = Field(default_factory=list)
    personal: list[dict[str, Any]] = Field(default_factory=list)


class _DraftContract(BaseModel):
    profile: _DraftProfile
    education: _DraftEducation
    skills: _DraftSkills
    professionalExperience: list[dict[str, Any]] = Field(default_factory=list)


class GroqCvInterpreter:
    """Attempts CV draft enrichment through the Groq chat completions API (OpenAI-compatible)."""

    def __init__(self) -> None:
        self._provider = "groq"
        self._model = os.getenv("MYEXPLITE_GROQ_MODEL", "llama-3.3-70b-versatile")
        self._api_key = os.getenv("GROQ_API_KEY", "")
        self._endpoint = os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions")
        self._timeout_seconds = float(os.getenv("MYEXPLITE_GROQ_TIMEOUT", "30"))
        self._max_tokens = int(os.getenv("MYEXPLITE_GROQ_MAX_TOKENS", "700"))
        self._repair_enabled = os.getenv("MYEXPLITE_GROQ_JSON_REPAIR", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }

    def interpret(self, text: str) -> GroqInterpretationResult:
        if not self._api_key:
            return GroqInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=("GROQ_API_KEY is not configured; continuing with deterministic draft.",),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        try:
            parsed, parse_warning, response_content = self._attempt_initial_and_strict_parse(text)
            parsed, parse_warning = self._attempt_repair_if_needed(parsed, parse_warning, response_content)
        except Exception as exc:
            return GroqInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(self._failure_warning(exc),),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        if not parsed:
            return GroqInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(parse_warning or "Groq response was not parseable as draft JSON; continuing with deterministic draft.",),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        return GroqInterpretationResult(
            attempted=True,
            status="success",
            warnings=(parse_warning,) if parse_warning else (),
            provider=self._provider,
            model=self._model,
            draft=parsed,
        )

    def _attempt_initial_and_strict_parse(self, text: str) -> tuple[dict[str, Any] | None, str | None, str | None]:
        payload = self._request_completion(text=text, strict_retry=False, max_tokens=self._max_tokens)
        parsed, parse_warning, response_content = self._parse_response(payload)
        if parsed:
            return parsed, parse_warning, response_content

        retry_payload = self._request_completion(text=text, strict_retry=True, max_tokens=self._max_tokens)
        retry_parsed, retry_warning, retry_content = self._parse_response(retry_payload)
        if retry_parsed:
            return retry_parsed, "Initial Groq response was not draft JSON; used strict JSON retry.", retry_content

        return None, retry_warning or parse_warning, retry_content or response_content

    def _attempt_repair_if_needed(
        self,
        parsed: dict[str, Any] | None,
        parse_warning: str | None,
        response_content: str | None,
    ) -> tuple[dict[str, Any] | None, str | None]:
        if parsed or not response_content or not self._repair_enabled:
            return parsed, parse_warning

        repaired, repaired_warning = self._attempt_json_repair(response_content, parse_warning)
        if repaired:
            return repaired, repaired_warning

        return parsed, parse_warning

    def _request_completion(self, text: str, strict_retry: bool, max_tokens: int) -> dict[str, Any]:
        request = Request(
            url=self._endpoint,
            data=json.dumps(self._build_request_body(text=text, strict_retry=strict_retry, max_tokens=max_tokens)).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": JSON_CONTENT_TYPE,
                "Accept": JSON_CONTENT_TYPE,
            },
            method="POST",
        )

        with urlopen(request, timeout=self._timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))

    def _request_from_messages(self, messages: list[dict[str, str]]) -> dict[str, Any]:
        request = Request(
            url=self._endpoint,
            data=json.dumps(
                {
                    "model": self._model,
                    "messages": messages,
                    "temperature": 0.0,
                    "max_tokens": self._max_tokens,
                    "response_format": {"type": "json_object"},
                }
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": JSON_CONTENT_TYPE,
                "Accept": JSON_CONTENT_TYPE,
            },
            method="POST",
        )

        with urlopen(request, timeout=self._timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))

    def _build_request_body(self, text: str, strict_retry: bool, max_tokens: int) -> dict[str, Any]:
        return {
            "model": self._model,
            "messages": [
                {
                    "role": "system",
                    "content": self._system_prompt(strict_retry=strict_retry),
                },
                {"role": "user", "content": self._build_prompt(text=text, strict_retry=strict_retry)},
            ],
            "temperature": 0.1,
            "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
        }

    def _system_prompt(self, strict_retry: bool) -> str:
        if strict_retry:
            return "You are a JSON API. Your entire response must be one JSON object and must start with { and end with }."
        return "Return one valid JSON object only. Do not use markdown or explanations."

    def _build_prompt(self, text: str, strict_retry: bool) -> str:
        truncated = text[:4000]
        prefix = "The previous response was invalid. " if strict_retry else ""
        return (
            f"{prefix}Extract a structured CV draft from the following text. "
            "Return JSON only. The first character must be { and the last character must be }. "
            "The document may be in any language (Spanish, English, French, etc.). "
            "Recognize section headings regardless of language and map them to the correct JSON key: "
            "'Experiencia profesional', 'Experiencia laboral', 'Trayectoria' → professionalExperience; "
            "'Formación', 'Educación', 'Estudios' → education; "
            "'Competencias', 'Habilidades', 'Conocimientos', 'Tecnologías' → skills.toolsAndTechnologies; "
            "'Idiomas' → skills.languages. "
            "Use exactly this JSON shape and keep all keys present: "
            '{"profile":{"name":"","jobTitle":"","linkedIn":"","gitHub":"","biography":""},'
            '"education":{"studies":[],"certifications":[],"courses":[]},'
            '"skills":{"toolsAndTechnologies":[],"languages":[],"functionals":[],"personal":[]},'
            '"professionalExperience":[]}. '
            "Keep unknown values empty. For skill arrays, use objects with a name field. "
            "For education arrays, use objects with the most relevant source field names.\n\n"
            f"CV_TEXT:\n{truncated}"
        )

    def _parse_response(self, response: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None, str | None]:
        content = self._extract_message_content(response)
        if not content:
            return None, "Groq response did not include message content; continuing with deterministic draft.", None

        parsed = self._parse_json_text(content)
        if not isinstance(parsed, dict):
            content_type = type(parsed).__name__ if parsed is not None else "no JSON object"
            return (
                None,
                f"Groq response content was not draft JSON ({content_type}); continuing with deterministic draft.",
                content,
            )

        draft = self._extract_draft_object(parsed)
        if not draft:
            return (
                None,
                "Groq response JSON did not match the CV draft shape; continuing with deterministic draft.",
                content,
            )

        validated_draft, validation_error = self._validate_draft_with_pydantic(draft)
        if not validated_draft:
            warning = "Groq response JSON did not satisfy draft contract types"
            if validation_error:
                warning = f"{warning} ({validation_error})"
            return (
                None,
                f"{warning}; continuing with deterministic draft.",
                content,
            )

        normalized_draft = self._normalize_draft(validated_draft)
        if not normalized_draft:
            return (
                None,
                "Groq response JSON did not satisfy draft contract types; continuing with deterministic draft.",
                content,
            )

        return normalized_draft, None, content

    def _attempt_json_repair(self, response_content: str, validation_hint: str | None) -> tuple[dict[str, Any] | None, str | None]:
        hint_segment = ""
        if validation_hint:
            hint_segment = f"Validation error to fix: {validation_hint}\n"

        repair_prompt = (
            "Convert the following model output into one valid JSON CV draft object. "
            "Return ONLY JSON. Do not include markdown or explanations. "
            "Keep this exact top-level shape with keys profile, education, skills, professionalExperience. "
            "If a field is unknown, use null for scalar fields and [] for array fields.\n"
            f"{hint_segment}\n"
            f"MODEL_OUTPUT:\n{response_content[:3500]}"
        )

        repaired_payload = self._request_from_messages(
            messages=[
                {
                    "role": "system",
                    "content": "You are a JSON repair API. Reply with one JSON object only.",
                },
                {"role": "user", "content": repair_prompt},
            ]
        )
        repaired_draft, _, _ = self._parse_response(repaired_payload)

        if not repaired_draft:
            return None, None

        return repaired_draft, "Initial Groq responses were non-JSON; repaired output through strict JSON conversion."

    def _extract_message_content(self, response: dict[str, Any]) -> str | None:
        choices = response.get("choices")
        if not isinstance(choices, list) or not choices:
            return None

        first_choice = choices[0]
        if not isinstance(first_choice, dict):
            return None

        message = first_choice.get("message")
        if not isinstance(message, dict):
            return None

        return self._content_to_text(message.get("content"))

    def _content_to_text(self, content: Any) -> str | None:
        if isinstance(content, str):
            stripped = content.strip()
            return stripped if stripped else None
        if isinstance(content, list):
            parts = [part for item in content if (part := self._content_to_text(item))]
            return "\n".join(parts) if parts else None
        return None

    def _validate_draft_with_pydantic(self, draft: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        try:
            validated = _DraftContract.model_validate(draft)
            return validated.model_dump(), None
        except ValidationError as exc:
            first_error = exc.errors()[0] if exc.errors() else None
            if not first_error:
                return None, "schema validation failed"
            location = ".".join(str(part) for part in first_error.get("loc", ())) or "unknown"
            message = first_error.get("msg", "invalid value")
            return None, f"{location}: {message}"

    def _parse_json_text(self, payload: str) -> Any:
        stripped = self._strip_json_fence(payload)
        direct = self._load_json_candidate(stripped)
        if isinstance(direct, str):
            return self._parse_json_text(direct)
        if direct is not None:
            return direct
        candidate = self._extract_json_candidate(stripped)
        return self._load_json_candidate(candidate) if candidate else None

    def _extract_draft_object(self, parsed: dict[str, Any]) -> dict[str, Any] | None:
        if self._looks_like_draft(parsed):
            return parsed
        for wrapper_key in ["draft", "data", "result"]:
            wrapped = parsed.get(wrapper_key)
            if isinstance(wrapped, dict) and self._looks_like_draft(wrapped):
                return wrapped
        return None

    def _looks_like_draft(self, parsed: dict[str, Any]) -> bool:
        expected_keys = {"profile", "education", "skills", "professionalExperience"}
        return bool(expected_keys.intersection(parsed.keys()))

    def _normalize_draft(self, draft: dict[str, Any]) -> dict[str, Any] | None:
        profile = self._normalize_profile(draft.get("profile"))
        education = self._normalize_education(draft.get("education"))
        skills = self._normalize_skills(draft.get("skills"))
        experience = self._normalize_collection(draft.get("professionalExperience"))
        if profile is None or education is None or skills is None or experience is None:
            return None
        return {
            "profile": profile,
            "education": education,
            "skills": skills,
            "professionalExperience": experience,
        }

    def _normalize_profile(self, value: Any) -> dict[str, Any] | None:
        if value is None:
            value = {}
        if not isinstance(value, dict):
            return None
        return {
            "name": self._normalize_nullable_string(value.get("name")),
            "jobTitle": self._normalize_nullable_string(value.get("jobTitle")),
            "linkedIn": self._normalize_nullable_string(value.get("linkedIn")),
            "gitHub": self._normalize_nullable_string(value.get("gitHub")),
            "biography": self._normalize_nullable_string(value.get("biography")),
        }

    def _normalize_education(self, value: Any) -> dict[str, Any] | None:
        if value is None:
            value = {}
        if not isinstance(value, dict):
            return None
        studies = self._normalize_collection(value.get("studies"))
        certifications = self._normalize_collection(value.get("certifications"))
        courses = self._normalize_collection(value.get("courses"))
        if studies is None or certifications is None or courses is None:
            return None
        return {"studies": studies, "certifications": certifications, "courses": courses}

    def _normalize_skills(self, value: Any) -> dict[str, Any] | None:
        if value is None:
            value = {}
        if not isinstance(value, dict):
            return None
        tools = self._normalize_collection(value.get("toolsAndTechnologies"))
        languages = self._normalize_collection(value.get("languages"))
        functionals = self._normalize_collection(value.get("functionals"))
        personal = self._normalize_collection(value.get("personal"))
        if tools is None or languages is None or functionals is None or personal is None:
            return None
        return {
            "toolsAndTechnologies": tools,
            "languages": languages,
            "functionals": functionals,
            "personal": personal,
        }

    def _normalize_collection(self, value: Any) -> list[dict[str, Any]] | None:
        if value is None:
            return []
        if not isinstance(value, list):
            return None
        return [item for item in value if isinstance(item, dict)]

    def _normalize_nullable_string(self, value: Any) -> str | None:
        if value is None:
            return None
        if isinstance(value, str):
            stripped = value.strip()
            return stripped if stripped else None
        return str(value).strip() or None

    def _strip_json_fence(self, payload: str) -> str:
        stripped = payload.strip()
        if not stripped.startswith("```"):
            return stripped
        lines = stripped.splitlines()
        if len(lines) >= 3 and lines[0].startswith("```") and lines[-1].strip() == "```":
            return "\n".join(lines[1:-1]).strip()
        return stripped.strip("`").strip()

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

    def _failure_warning(self, exc: Exception) -> str:
        if isinstance(exc, HTTPError):
            detail = exc.read().decode("utf-8", errors="replace").replace("\n", " ").strip()
            detail = detail[:220] if detail else exc.reason
            return f"Groq inference failed (HTTP {exc.code}: {detail}); continuing with deterministic draft."
        if isinstance(exc, URLError):
            detail = str(exc.reason).replace("\n", " ").strip()
            return f"Groq inference failed (network error: {detail[:180]}); continuing with deterministic draft."
        detail = str(exc).replace("\n", " ").strip()
        error_detail = f"{type(exc).__name__}: {detail[:180]}" if detail else type(exc).__name__
        return f"Groq inference failed ({error_detail}); continuing with deterministic draft."
