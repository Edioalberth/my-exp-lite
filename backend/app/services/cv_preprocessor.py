from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re


_PAGE_NUMBER_RE = re.compile(r"^(?:page|pagina|página)\s+\d+(?:\s*(?:/|of|de)\s*\d+)?$", re.IGNORECASE)
_STANDALONE_DIGITS_RE = re.compile(r"^\d{1,3}$")
_MARKDOWN_IMAGE_RE = re.compile(r"^!\[[^\]]*\]\([^)]*\)$")
_MARKDOWN_LINK_ONLY_RE = re.compile(r"^\[[^\]]+\]\([^)]*\)$")


@dataclass(frozen=True)
class ProcessedCvText:
    text: str
    warnings: tuple[str, ...]


class CvMarkdownPreprocessor:
    def preprocess(self, text: str) -> ProcessedCvText:
        normalized_lines = self._normalize_lines(text)
        repeated_lines = self._detect_repeated_noise(normalized_lines)
        cleaned_lines, removed_page_noise, removed_image_noise, removed_repeated_noise = self._build_cleaned_lines(
            normalized_lines,
            repeated_lines,
        )
        cleaned_text = "\n".join(cleaned_lines).strip()
        warnings = self._build_warnings(
            removed_repeated_noise=removed_repeated_noise,
            removed_page_noise=removed_page_noise,
            removed_image_noise=removed_image_noise,
        )

        if not cleaned_text:
            cleaned_text = text.strip()
            warnings.append(
                "Pre-processing could not safely reduce the extracted markdown; original extracted text was preserved."
            )

        return ProcessedCvText(text=cleaned_text, warnings=tuple(warnings))

    def _build_cleaned_lines(
        self,
        normalized_lines: list[str],
        repeated_lines: set[str],
    ) -> tuple[list[str], bool, bool, bool]:

        cleaned_lines: list[str] = []
        removed_page_noise = False
        removed_image_noise = False
        removed_repeated_noise = False
        previous_blank = True

        for line in normalized_lines:
            stripped = line.strip()

            if stripped in repeated_lines:
                removed_repeated_noise = True
                continue

            if self._is_page_noise(stripped):
                removed_page_noise = True
                continue

            if self._is_media_noise(stripped):
                removed_image_noise = True
                continue

            collapsed = self._collapse_inline_whitespace(stripped)
            if not collapsed:
                if not previous_blank:
                    cleaned_lines.append("")
                previous_blank = True
                continue

            cleaned_lines.append(collapsed)
            previous_blank = False

        return cleaned_lines, removed_page_noise, removed_image_noise, removed_repeated_noise

    def _build_warnings(
        self,
        *,
        removed_repeated_noise: bool,
        removed_page_noise: bool,
        removed_image_noise: bool,
    ) -> list[str]:
        warnings: list[str] = []

        if removed_repeated_noise:
            warnings.append(
                "Pre-processing removed repeated header/footer-like lines before AI extraction."
            )

        if removed_page_noise:
            warnings.append("Pre-processing removed page-number noise before AI extraction.")

        if removed_image_noise:
            warnings.append("Pre-processing removed markdown image placeholders before AI extraction.")

        return warnings

    def _normalize_lines(self, text: str) -> list[str]:
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        return normalized.split("\n")

    def _detect_repeated_noise(self, lines: list[str]) -> set[str]:
        candidates = [
            self._collapse_inline_whitespace(line.strip())
            for line in lines
            if self._looks_like_repeatable_noise(line.strip())
        ]
        counts = Counter(candidate for candidate in candidates if candidate)
        return {line for line, count in counts.items() if count >= 3}

    def _looks_like_repeatable_noise(self, line: str) -> bool:
        if not line:
            return False

        if len(line) > 80:
            return False

        if line.startswith("#"):
            return False

        return True

    def _is_page_noise(self, line: str) -> bool:
        if not line:
            return False

        return bool(_PAGE_NUMBER_RE.match(line) or _STANDALONE_DIGITS_RE.match(line))

    def _is_media_noise(self, line: str) -> bool:
        if not line:
            return False

        if _MARKDOWN_IMAGE_RE.match(line):
            return True

        if _MARKDOWN_LINK_ONLY_RE.match(line) and "image" in line.lower():
            return True

        return False

    def _collapse_inline_whitespace(self, line: str) -> str:
        return re.sub(r"[ \t]+", " ", line).strip()
