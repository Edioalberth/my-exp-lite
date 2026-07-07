from dataclasses import dataclass
from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption


class CvParsingError(Exception):
    """Raised when Docling cannot extract usable CV text."""


@dataclass(frozen=True)
class ParsedCvText:
    text: str
    warnings: tuple[str, ...]


class DoclingCvParser:
    def __init__(self) -> None:
        pdf_options = PdfPipelineOptions()
        pdf_options.do_ocr = False
        pdf_options.do_table_structure = False

        self._converter = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_options)}
        )

    def parse(self, file_path: Path) -> ParsedCvText:
        try:
            result = self._converter.convert(file_path)
            text = result.document.export_to_markdown().strip()
        except Exception as exc:
            raise CvParsingError("Docling could not parse the uploaded document.") from exc

        if not text:
            raise CvParsingError("Docling did not find usable text in the uploaded document.")

        return ParsedCvText(
            text=text,
            warnings=(
                "OCR is disabled in this first backend slice; scanned PDFs may return little or no text.",
                "Table structure extraction is disabled to keep local setup lightweight.",
            ),
        )
