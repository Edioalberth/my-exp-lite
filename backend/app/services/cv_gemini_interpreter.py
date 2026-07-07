from __future__ import annotations

import ast
import json
import os
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class GeminiInterpretationResult:
    attempted: bool
    status: str
    warnings: tuple[str, ...]
    provider: str
    model: str
    draft: dict[str, Any] | None


class GeminiCvInterpreter:
    """Attempts CV draft enrichment through Google Gemini."""

    def __init__(self) -> None:
        self._provider = "gemini"
        self._model = os.getenv("MYEXPLITE_GEMINI_MODEL", "gemini-2.0-flash")
        self._fallback_models = self._parse_fallback_models(
            os.getenv(
                "MYEXPLITE_GEMINI_FALLBACK_MODELS",
                "gemini-2.0-flash-lite,gemini-1.5-flash,gemini-1.5-flash-latest",
            )
        )
        self._api_key = os.getenv("GEMINI_API_KEY", "")

    def interpret(self, text: str) -> GeminiInterpretationResult:
        if not self._api_key:
            return GeminiInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=("GEMINI_API_KEY is not configured; continuing with deterministic draft.",),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        try:
            payload, model_used = self._request_completion(text=text)
            parsed, parse_warning = self._parse_response(payload)
        except Exception as exc:
            return GeminiInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(self._failure_warning(exc),),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        if not parsed:
            return GeminiInterpretationResult(
                attempted=True,
                status="degraded",
                warnings=(parse_warning or "Gemini response was not parseable as draft JSON; continuing with deterministic draft.",),
                provider=self._provider,
                model=self._model,
                draft=None,
            )

        return GeminiInterpretationResult(
            attempted=True,
            status="success",
            warnings=(parse_warning,) if parse_warning else (),
            provider=self._provider,
            model=model_used,
            draft=parsed,
        )

    def _request_completion(self, text: str) -> tuple[dict[str, Any], str]:
        try:
            from google import genai
        except ImportError as exc:
            raise RuntimeError("google-genai is not installed. Run 'pip install google-genai'.") from exc

        client = genai.Client(api_key=self._api_key)
        last_error: Exception | None = None
        for model in self._candidate_models():
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=self._build_prompt(text=text),
                    config={
                        "temperature": 0.1,
                        "max_output_tokens": 3500,
                        "response_mime_type": "application/json",
                        "response_json_schema": self._response_json_schema(),
                    },
                )
                return self._extract_response_payload(response), model
            except Exception as exc:
                last_error = exc
                if not self._is_model_not_found_error(exc):
                    raise

        if last_error:
            raise last_error
        raise RuntimeError("No Gemini model candidates configured.")

    def _extract_response_payload(self, response: Any) -> dict[str, Any]:
        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, dict):
            return parsed

        response_text = getattr(response, "text", None)
        if isinstance(response_text, str):
            return {"text": response_text}

        candidates = getattr(response, "candidates", None)
        if isinstance(candidates, list) and candidates:
            return {"candidates": candidates}

        return {}

    def _candidate_models(self) -> list[str]:
        ordered = [self._model, *self._fallback_models]
        unique: list[str] = []
        for model in ordered:
            if model and model not in unique:
                unique.append(model)
        return unique

    def _parse_fallback_models(self, raw: str) -> tuple[str, ...]:
        return tuple(part.strip() for part in raw.split(",") if part.strip())

    def _is_model_not_found_error(self, exc: Exception) -> bool:
        detail = str(exc).lower()
        return "404" in detail and ("not_found" in detail or "not found" in detail or "models/" in detail)

    def _response_json_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "object",
                    "properties": {
                        "name": {"type": ["string", "null"]},
                        "jobTitle": {"type": ["string", "null"]},
                        "linkedIn": {"type": ["string", "null"]},
                        "gitHub": {"type": ["string", "null"]},
                        "biography": {"type": ["string", "null"]},
                    },
                },
                "education": {
                    "type": "object",
                    "properties": {
                        "studies": {"type": "array", "items": {"type": "object"}},
                        "certifications": {"type": "array", "items": {"type": "object"}},
                        "courses": {"type": "array", "items": {"type": "object"}},
                    },
                },
                "skills": {
                    "type": "object",
                    "properties": {
                        "toolsAndTechnologies": {"type": "array", "items": {"type": "object"}},
                        "languages": {"type": "array", "items": {"type": "object"}},
                        "functionals": {"type": "array", "items": {"type": "object"}},
                        "personal": {"type": "array", "items": {"type": "object"}},
                    },
                },
                "professionalExperience": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["profile", "education", "skills", "professionalExperience"],
        }

    def _build_prompt(self, text: str) -> str:
        truncated = text[:6000]
        return (
            "Extract a structured CV draft from the following text. "
            "Return JSON only. "
            "The document may be in any language (Spanish, English, French, etc.). "
            "Recognize section headings regardless of language and map them to the correct JSON key: "
            "'Experiencia profesional', 'Experiencia laboral', 'Trayectoria' -> professionalExperience; "
            "'Formacion', 'Educacion', 'Estudios' -> education; "
            "'Competencias', 'Habilidades', 'Conocimientos', 'Tecnologias' -> skills.toolsAndTechnologies; "
            "'Idiomas' -> skills.languages. "
            "Use exactly this JSON shape and keep all keys present: "
            '{"profile":{"name":"","jobTitle":"","linkedIn":"","gitHub":"","biography":""},'
            '"education":{"studies":[],"certifications":[],"courses":[]},'
            '"skills":{"toolsAndTechnologies":[],"languages":[],"functionals":[],"personal":[]},'
            '"professionalExperience":[]}. '
            "Keep unknown values empty. For skill arrays, use objects with a name field. "
            "For education arrays, use objects with the most relevant source field names.\n\n"
            f"CV_TEXT:\n{truncated}"
        )

    def _parse_response(self, response: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        parsed = self._extract_draft_object(response)

        if not parsed:
            content = self._extract_message_content(response)
            if not content:
                return None, "Gemini response did not include message content; continuing with deterministic draft."

            raw_parsed = self._parse_json_text(content)
            if not isinstance(raw_parsed, dict):
                return None, "Gemini response content was not draft JSON; continuing with deterministic draft."

            parsed = self._extract_draft_object(raw_parsed)
            if not parsed:
                return None, "Gemini response JSON did not match the CV draft shape; continuing with deterministic draft."

        normalized_draft = self._normalize_draft(parsed)
        if not normalized_draft:
            return None, "Gemini response JSON did not satisfy draft contract types; continuing with deterministic draft."

        return normalized_draft, None

    def _extract_message_content(self, response: dict[str, Any]) -> str | None:
        text = response.get("text")
        if isinstance(text, str) and text.strip():
            return text.strip()

        candidates = response.get("candidates")
        if not isinstance(candidates, list):
            return None

        for candidate in candidates:
            content = candidate.get("content") if isinstance(candidate, dict) else None
            parts = content.get("parts") if isinstance(content, dict) else None
            if not isinstance(parts, list):
                continue
            for part in parts:
                if isinstance(part, dict):
                    part_text = part.get("text")
                    if isinstance(part_text, str) and part_text.strip():
                        return part_text.strip()

        return None

    def _parse_json_text(self, payload: str) -> Any:
        stripped = self._strip_json_fence(payload)
        direct = self._load_json_candidate(stripped)

        if isinstance(direct, str):
            return self._parse_json_text(direct)

        if direct is not None:
            return direct

        candidate = self._extract_json_candidate(stripped)
        return self._load_json_candidate(candidate) if candidate else None

    def _extract_draft_object(self, parsed: Any) -> dict[str, Any] | None:
        if isinstance(parsed, dict) and self._looks_like_draft(parsed):
            return parsed

        if not isinstance(parsed, dict):
            return None

        for wrapper_key in ["draft", "data", "result"]:
            wrapped = parsed.get(wrapper_key)
            if isinstance(wrapped, dict) and self._looks_like_draft(wrapped):
                return wrapped

            if isinstance(wrapped, list):
                first_dict = next((item for item in wrapped if isinstance(item, dict)), None)
                if isinstance(first_dict, dict) and self._looks_like_draft(first_dict):
                    return first_dict

        if isinstance(parsed.get("items"), list):
            first_item = next((item for item in parsed["items"] if isinstance(item, dict)), None)
            if isinstance(first_item, dict) and self._looks_like_draft(first_item):
                return first_item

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

        return {
            "studies": studies,
            "certifications": certifications,
            "courses": courses,
        }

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

        normalized_items: list[dict[str, Any]] = []
        for item in value:
            if isinstance(item, dict):
                normalized_items.append(item)

        return normalized_items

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
        detail = str(exc).replace("\n", " ").strip()
        error_detail = f"{type(exc).__name__}: {detail[:180]}" if detail else type(exc).__name__
        return f"Gemini inference failed ({error_detail}); continuing with deterministic draft."
