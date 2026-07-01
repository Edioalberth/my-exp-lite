from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(description="Service status.")
    service: str = Field(description="Backend service name.")


class CvTextExtractionResponse(BaseModel):
    file_name: str = Field(description="Original uploaded file name.")
    content_type: str = Field(description="Uploaded file content type.")
    character_count: int = Field(description="Number of extracted text characters.", ge=0)
    preview: str = Field(description="Bounded preview of extracted CV text.")
    warnings: list[str] = Field(default_factory=list, description="Extraction caveats for human review.")
