from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
import os
from typing import Any

from app.services.cv_hf_interpreter import HuggingFaceCvInterpreter
from app.services.cv_groq_interpreter import GroqCvInterpreter
from app.services.cv_interpreter import DeterministicCvInterpreter
from app.services.cv_mistral_interpreter import MistralCvInterpreter


@dataclass(frozen=True)
class CombinedInterpretationResult:
    draft: dict[str, Any]
    ai_attempted: bool
    ai_status: str
    ai_provider: str
    ai_model: str
    provenance: str
    warnings: tuple[str, ...]


class CvInterpretationOrchestrator:
    def __init__(self) -> None:
        self._deterministic = DeterministicCvInterpreter()
        self._ai = self._build_ai_interpreter()
        self._fallback_ai = self._build_fallback_interpreter()

    def _build_ai_interpreter(self) -> Any:
        provider = os.getenv("MYEXPLITE_AI_PROVIDER", "mistral").strip().lower()

        if provider == "mistral":
            return MistralCvInterpreter()

        if provider == "groq":
            return GroqCvInterpreter()

        return HuggingFaceCvInterpreter()

    def _build_fallback_interpreter(self) -> Any | None:
        primary_provider = os.getenv("MYEXPLITE_AI_PROVIDER", "mistral").strip().lower()
        if primary_provider == "mistral":
            default_fallback = "groq"
        elif primary_provider == "groq":
            default_fallback = "mistral"
        else:
            default_fallback = ""
        fallback_provider = os.getenv("MYEXPLITE_AI_FALLBACK_PROVIDER", default_fallback).strip().lower()
        if not fallback_provider:
            return None

        if fallback_provider == "mistral":
            return MistralCvInterpreter()

        if fallback_provider == "groq":
            return GroqCvInterpreter()

        if fallback_provider == "huggingface":
            return HuggingFaceCvInterpreter()

        return None

    def _should_use_fallback(self, ai_result: Any) -> bool:
        if self._fallback_ai is None:
            return False

        if ai_result.draft:
            return False

        return ai_result.status in {"degraded", "failed"}

    def interpret(self, text: str, file_name: str) -> CombinedInterpretationResult:
        deterministic = self._deterministic.interpret(text=text, file_name=file_name)
        ai_result = self._ai.interpret(text=text)
        fallback_warnings: list[str] = []

        if self._should_use_fallback(ai_result):
            fallback_result = self._fallback_ai.interpret(text=text)
            fallback_warnings.append(
                f"Primary AI provider '{ai_result.provider}' returned '{ai_result.status}'; attempted fallback provider '{fallback_result.provider}'."
            )
            fallback_warnings.extend(fallback_result.warnings)

            if fallback_result.draft:
                ai_result = fallback_result

        merged_draft = deepcopy(deterministic.draft)
        provenance = "deterministic"
        warnings = list(deterministic.warnings)

        if ai_result.draft:
            merged_draft, merged_count = self._merge_drafts(merged_draft, ai_result.draft)
            if merged_count > 0:
                provenance = "hybrid"
            else:
                warnings.append(
                    "AI draft was valid but did not add new structured fields over deterministic baseline."
                )

        warnings.extend(ai_result.warnings)
        warnings.extend(fallback_warnings)

        return CombinedInterpretationResult(
            draft=merged_draft,
            ai_attempted=ai_result.attempted,
            ai_status=ai_result.status,
            ai_provider=ai_result.provider,
            ai_model=ai_result.model,
            provenance=provenance,
            warnings=tuple(warnings),
        )

    def _merge_drafts(self, base: dict[str, Any], ai_draft: dict[str, Any]) -> tuple[dict[str, Any], int]:
        merged_count = 0
        profile_base = base.get("profile", {})
        profile_ai = ai_draft.get("profile", {})

        for key in ["name", "jobTitle", "linkedIn", "gitHub", "biography"]:
            candidate = profile_ai.get(key)
            if isinstance(candidate, str) and candidate.strip() and not str(profile_base.get(key, "")).strip():
                profile_base[key] = candidate.strip()
                merged_count += 1

        base["profile"] = profile_base

        base_skills = base.get("skills", {})
        ai_skills = ai_draft.get("skills", {})
        for section in ["toolsAndTechnologies", "languages", "functionals", "personal"]:
            merged_items, section_count = self._merge_named_collections(
                base_skills.get(section, []),
                ai_skills.get(section, []),
            )
            base_skills[section] = merged_items
            merged_count += section_count
        base["skills"] = base_skills

        base_education = base.get("education", {})
        ai_education = ai_draft.get("education", {})
        for section in ["studies", "certifications", "courses"]:
            merged_items, section_count = self._merge_named_collections(
                base_education.get(section, []),
                ai_education.get(section, []),
            )
            base_education[section] = merged_items
            merged_count += section_count
        base["education"] = base_education

        return base, merged_count

    def _merge_named_collections(self, baseline: Any, enriched: Any) -> tuple[list[dict[str, Any]], int]:
        items: list[dict[str, Any]] = []
        seen: set[str] = set()
        merged_from_enriched = 0

        for index, source in enumerate([baseline, enriched]):
            if not isinstance(source, list):
                continue

            for item in source:
                if not isinstance(item, dict):
                    continue

                key = self._normalized_identity(item)
                if not key or key in seen:
                    continue

                seen.add(key)
                items.append(item)
                if index == 1:
                    merged_from_enriched += 1

        return items, merged_from_enriched

    def _normalized_identity(self, item: dict[str, Any]) -> str:
        identity_parts = [
            str(item.get("name", "")),
            str(item.get("degreeName", "")),
            str(item.get("certificateName", "")),
            str(item.get("courseName", "")),
            str(item.get("educationalCenter", "")),
            str(item.get("center", "")),
            str(item.get("partner", "")),
        ]

        joined = "|".join(part.strip().lower() for part in identity_parts if part and str(part).strip())
        return joined
