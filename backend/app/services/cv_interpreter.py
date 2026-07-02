from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DeterministicInterpretationResult:
    draft: dict[str, Any]
    warnings: tuple[str, ...]


class DeterministicCvInterpreter:
    """Builds a conservative draft from extracted markdown/text using deterministic heuristics."""

    _ROLE_KEYWORDS = [
        "solution architect",
        "backend developer",
        "frontend developer",
        "data engineer",
        "devops engineer",
        "security engineer",
        "software engineer",
        "project manager",
    ]

    _LANGUAGE_KEYWORDS = ["spanish", "espanol", "english", "ingles", "french", "frances", "german", "aleman"]

    _TOOLS_KEYWORDS = [
        "python",
        "java",
        "kotlin",
        "typescript",
        "angular",
        "react",
        "spring",
        "docker",
        "kubernetes",
        "aws",
        "azure",
        "sql",
        "mongodb",
        "kafka",
    ]

    def interpret(self, text: str, file_name: str) -> DeterministicInterpretationResult:
        normalized_text = text.strip()
        lowered = normalized_text.lower()
        lines = [line.strip() for line in normalized_text.splitlines() if line.strip()]

        profile = self._build_profile(lines, lowered)
        skills = self._build_skills(lowered)
        education = self._build_education(lines)

        draft = {
            "profile": profile,
            "education": education,
            "skills": skills,
            "professionalExperience": [],
            "metadata": {
                "sourceFileName": file_name,
                "confidence": "low",
                "warnings": [
                    "Deterministic extraction is heuristic-based and may miss context.",
                ],
            },
        }

        return DeterministicInterpretationResult(
            draft=draft,
            warnings=(
                "Deterministic interpretation provides a conservative baseline for review.",
            ),
        )

    def _build_profile(self, lines: list[str], lowered: str) -> dict[str, str]:
        linked_in = self._extract_first_match(r"https?://[^\s]*linkedin\.com/[^\s]*", lowered)
        github = self._extract_first_match(r"https?://[^\s]*github\.com/[^\s]*", lowered)

        detected_role = next((role.title() for role in self._ROLE_KEYWORDS if role in lowered), "")

        # Heuristic: the first short alphabetic line is usually a candidate display name.
        name_candidate = ""
        for line in lines[:8]:
            if len(line.split()) <= 4 and re.fullmatch(r"[A-Za-z\s'.-]+", line):
                name_candidate = line.strip()
                break

        biography = ""
        if lines:
            biography = " ".join(lines[: min(3, len(lines))])[:300]

        return {
            "name": name_candidate,
            "jobTitle": detected_role,
            "linkedIn": linked_in,
            "gitHub": github,
            "biography": biography,
        }

    def _build_skills(self, lowered: str) -> dict[str, list[dict[str, Any]]]:
        tools = self._skills_from_keywords(lowered, self._TOOLS_KEYWORDS, base_level=70)
        languages = self._skills_from_keywords(lowered, self._LANGUAGE_KEYWORDS, base_level=75)

        return {
            "toolsAndTechnologies": tools,
            "languages": languages,
            "functionals": [],
            "personal": [],
        }

    def _build_education(self, lines: list[str]) -> dict[str, list[dict[str, Any]]]:
        studies: list[dict[str, Any]] = []
        identifier = 1

        for line in lines:
            lowered = line.lower()
            if any(term in lowered for term in ["universidad", "university", "grado", "master", "doctor", "bachelor"]):
                studies.append(
                    {
                        "id": identifier,
                        "degreeName": line[:120],
                        "educationalCenter": "",
                        "level": "",
                        "finishDate": "",
                    }
                )
                identifier += 1
                if len(studies) >= 3:
                    break

        return {
            "studies": studies,
            "certifications": [],
            "courses": [],
        }

    def _skills_from_keywords(self, lowered: str, keywords: list[str], base_level: int) -> list[dict[str, Any]]:
        found: list[dict[str, Any]] = []

        for index, keyword in enumerate(keywords):
            if re.search(rf"\b{re.escape(keyword)}\b", lowered):
                found.append(
                    {
                        "name": self._display_name(keyword),
                        "level": max(50, base_level - index * 2),
                    }
                )

        return found

    def _display_name(self, keyword: str) -> str:
        mapping = {
            "espanol": "Espanol",
            "ingles": "Ingles",
            "frances": "Frances",
            "aleman": "Aleman",
        }
        return mapping.get(keyword, keyword.title())

    def _extract_first_match(self, pattern: str, lowered: str) -> str:
        match = re.search(pattern, lowered, flags=re.IGNORECASE)
        return match.group(0) if match else ""
