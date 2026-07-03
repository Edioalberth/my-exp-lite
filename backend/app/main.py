from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from app.schemas.cv_import import CvTextExtractionResponse, HealthResponse, InterpretationMetadata
from app.services.cv_business_mapper import CollaboratorCvBusinessMapper
from app.services.cv_parser import CvParsingError, DoclingCvParser
from app.services.cv_preprocessor import CvMarkdownPreprocessor
from app.services.cv_orchestrator import CvInterpretationOrchestrator

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PREVIEW_CHARS = 2_000
SUPPORTED_CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
GENERIC_CONTENT_TYPES = {"application/octet-stream", "binary/octet-stream"}

app = FastAPI(title="myExpLite CV Import Backend", version="0.1.0")
parser = DoclingCvParser()
preprocessor = CvMarkdownPreprocessor()
interpreter = CvInterpretationOrchestrator()
business_mapper = CollaboratorCvBusinessMapper()


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="myExpLite CV Import Backend")


@app.post("/api/cv-import", response_model=CvTextExtractionResponse)
async def import_cv(file: UploadFile) -> CvTextExtractionResponse:
    suffix = validate_upload(file)
    uploaded_file_name = file.filename or "uploaded-cv"
    temp_path = await save_temp_upload(file, suffix)

    try:
        parsed = await run_in_threadpool(parser.parse, temp_path)
    except CvParsingError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    finally:
        temp_path.unlink(missing_ok=True)
        await file.close()

    processed = await run_in_threadpool(preprocessor.preprocess, parsed.text)
    interpreted = interpreter.interpret(text=processed.text, file_name=uploaded_file_name)
    mapped = await run_in_threadpool(business_mapper.map_draft, interpreted.draft, uploaded_file_name)

    combined_warnings = list(parsed.warnings) + list(processed.warnings) + list(interpreted.warnings) + list(mapped.warnings)

    return CvTextExtractionResponse(
        file_name=uploaded_file_name,
        content_type=file.content_type or "application/octet-stream",
        character_count=len(processed.text),
        preview=build_preview(processed.text),
        warnings=combined_warnings,
        draft=mapped.draft,
        interpretation=InterpretationMetadata(
            ai_attempted=interpreted.ai_attempted,
            ai_status=interpreted.ai_status,
            ai_provider=interpreted.ai_provider,
            ai_model=interpreted.ai_model,
            provenance=interpreted.provenance,
        ),
    )


def validate_upload(file: UploadFile) -> str:
    file_name = file.filename or ""
    suffix = Path(file_name).suffix.lower()

    if suffix not in SUPPORTED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Upload a PDF or DOCX CV file.",
        )

    content_type = file.content_type or "application/octet-stream"
    expected_content_type = SUPPORTED_CONTENT_TYPES[suffix]
    if content_type != expected_content_type and content_type not in GENERIC_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unexpected content type '{content_type}' for {suffix} upload.",
        )

    return suffix


async def save_temp_upload(file: UploadFile, suffix: str) -> Path:
    total_bytes = 0
    temp_file = NamedTemporaryFile(delete=False, suffix=suffix)
    temp_path = Path(temp_file.name)

    try:
        with temp_file:
            while chunk := await file.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail="CV file is larger than the 10 MB upload limit.",
                    )
                temp_file.write(chunk)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    if total_bytes == 0:
        temp_path.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded CV file is empty.")

    return temp_path


def build_preview(text: str) -> str:
    if len(text) <= MAX_PREVIEW_CHARS:
        return text

    return f"{text[:MAX_PREVIEW_CHARS].rstrip()}..."
