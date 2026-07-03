from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BusinessMappingResult:
    draft: dict[str, Any]
    warnings: tuple[str, ...]


class CollaboratorCvBusinessMapper:
    def map_draft(self, draft: dict[str, Any], file_name: str) -> BusinessMappingResult:
        warnings: list[str] = []
        mapped_experience = self._map_professional_experience(draft.get("professionalExperience"))

        mapped = {
            "profile": self._map_profile(draft.get("profile")),
            "education": self._map_education(draft.get("education")),
            "skills": self._map_skills(draft.get("skills")),
            "professionalExperience": mapped_experience,
            "metadata": self._map_metadata(draft.get("metadata"), file_name),
        }

        if draft.get("professionalExperience") and not mapped_experience:
            warnings.append(
                "Business mapping dropped malformed professional experience items that could not be normalized."
            )

        return BusinessMappingResult(draft=mapped, warnings=tuple(warnings))

    def _map_profile(self, profile: Any) -> dict[str, str]:
        source = profile if isinstance(profile, dict) else {}
        return {
            "name": self._string_value(source, "name"),
            "jobTitle": self._string_value(source, "jobTitle", "job_title", "title"),
            "linkedIn": self._string_value(source, "linkedIn", "linkedin", "linked_in"),
            "gitHub": self._string_value(source, "gitHub", "github", "git_hub"),
            "biography": self._string_value(source, "biography", "summary", "description"),
        }

    def _map_education(self, education: Any) -> dict[str, list[dict[str, Any]]]:
        source = education if isinstance(education, dict) else {}
        return {
            "studies": [self._map_study(item) for item in self._as_dict_list(source.get("studies"))],
            "certifications": [
                self._map_certification(item) for item in self._as_dict_list(source.get("certifications"))
            ],
            "courses": [self._map_course(item) for item in self._as_dict_list(source.get("courses"))],
        }

    def _map_skills(self, skills: Any) -> dict[str, list[dict[str, Any]]]:
        source = skills if isinstance(skills, dict) else {}
        return {
            "toolsAndTechnologies": self._map_skill_collection(source.get("toolsAndTechnologies")),
            "languages": self._map_skill_collection(source.get("languages")),
            "functionals": self._map_skill_collection(source.get("functionals")),
            "personal": self._map_skill_collection(source.get("personal")),
        }

    def _map_professional_experience(self, experience: Any) -> list[dict[str, Any]]:
        entries: list[dict[str, Any]] = []
        for item in self._as_dict_list(experience):
            entries.append(
                {
                    "id": self._scalar_value(item, "id"),
                    "company": self._string_value(item, "company", "employer"),
                    "startDate": self._string_value(item, "startDate", "start_date"),
                    "endDate": self._string_value(item, "endDate", "end_date"),
                    "projects": [
                        self._map_project(project) for project in self._as_dict_list(item.get("projects"))
                    ],
                }
            )
        return entries

    def _map_metadata(self, metadata: Any, file_name: str) -> dict[str, Any]:
        source = metadata if isinstance(metadata, dict) else {}
        warnings = source.get("warnings") if isinstance(source.get("warnings"), list) else []
        return {
            "sourceFileName": self._string_value(source, "sourceFileName") or file_name,
            "confidence": self._string_value(source, "confidence") or "low",
            "warnings": [str(item).strip() for item in warnings if str(item).strip()],
        }

    def _map_study(self, item: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": self._scalar_value(item, "id"),
            "degreeName": self._string_value(item, "degreeName", "degree_name", "name"),
            "educationalCenter": self._string_value(
                item, "educationalCenter", "educational_center", "center"
            ),
            "level": self._string_value(item, "level", "studiesLevel", "studies_level"),
            "finishDate": self._string_value(item, "finishDate", "finish_date"),
        }

    def _map_certification(self, item: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": self._scalar_value(item, "id"),
            "certificateName": self._string_value(item, "certificateName", "certificate_name", "name"),
            "partner": self._string_value(item, "partner", "partnerName", "partner_name"),
            "center": self._string_value(item, "center"),
            "acquireDate": self._string_value(item, "acquireDate", "acquire_date"),
            "expiredDate": self._string_value(item, "expiredDate", "expired_date"),
            "validated": bool(item.get("validated")) if "validated" in item else False,
        }

    def _map_course(self, item: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": self._scalar_value(item, "id"),
            "courseName": self._string_value(item, "courseName", "course_name", "name"),
            "educationalCenter": self._string_value(
                item, "educationalCenter", "educational_center", "center"
            ),
            "finishDate": self._string_value(item, "finishDate", "finish_date"),
            "hoursAmount": self._scalar_value(item, "hoursAmount", "hours_amount", "hours"),
            "typology": self._string_value(item, "typology", "type"),
        }

    def _map_skill_collection(self, items: Any) -> list[dict[str, Any]]:
        mapped: list[dict[str, Any]] = []
        for item in self._as_dict_list(items):
            name = self._string_value(item, "name", "label")
            if not name:
                continue

            mapped.append({"name": name, "level": self._scalar_value(item, "level")})
        return mapped

    def _map_project(self, item: dict[str, Any]) -> dict[str, Any]:
        responsibilities = self._to_list_of_strings(item.get("responsibilities"))
        if not responsibilities:
            responsibilities = self._split_multiline_value(item.get("functions"))

        technologies = self._to_list_of_strings(item.get("technologies"))
        if not technologies:
            technologies = self._split_multiline_value(item.get("technologies"))

        return {
            "id": self._scalar_value(item, "id"),
            "project": self._string_value(item, "project", "name"),
            "client": self._string_value(item, "client", "clientName", "client_name"),
            "sector": self._string_value(item, "sector", "sectorName", "sector_name"),
            "role": self._string_value(item, "role"),
            "responsibilities": responsibilities,
            "technologies": technologies,
            "startDate": self._string_value(item, "startDate", "start_date"),
            "endDate": self._string_value(item, "endDate", "end_date"),
        }

    def _as_dict_list(self, value: Any) -> list[dict[str, Any]]:
        if not isinstance(value, list):
            return []

        return [item for item in value if isinstance(item, dict)]

    def _string_value(self, source: dict[str, Any], *keys: str) -> str:
        for key in keys:
            value = source.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return ""

    def _scalar_value(self, source: dict[str, Any], *keys: str) -> Any:
        for key in keys:
            if key in source:
                return source.get(key)
        return None

    def _to_list_of_strings(self, value: Any) -> list[str]:
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return []

    def _split_multiline_value(self, value: Any) -> list[str]:
        if not isinstance(value, str):
            return []

        return [part.strip() for part in value.splitlines() if part.strip()]
