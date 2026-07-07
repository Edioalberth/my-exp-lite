from pydantic import BaseModel, Field
from typing import Literal


class HealthResponse(BaseModel):
    status: str = Field(description="Service status.")
    service: str = Field(description="Backend service name.")


class CvTextExtractionResponse(BaseModel):
    file_name: str = Field(description="Original uploaded file name.")
    content_type: str = Field(description="Uploaded file content type.")
    character_count: int = Field(description="Number of extracted text characters.", ge=0)
    preview: str = Field(description="Bounded preview of extracted CV text.")
    warnings: list[str] = Field(default_factory=list, description="Extraction caveats for human review.")
    draft: dict = Field(default_factory=dict, description="Structured CV draft for review/apply flow.")
    interpretation: "InterpretationMetadata" = Field(description="Interpretation diagnostics and AI status.")


class InterpretationMetadata(BaseModel):
    ai_attempted: bool = Field(description="Whether backend AI interpretation was attempted for this import.")
    ai_status: Literal["success", "degraded", "failed"] = Field(
        description="AI interpretation outcome for this request."
    )
    ai_provider: str = Field(description="AI provider identifier.")
    ai_model: str = Field(description="AI model identifier.")
    provenance: Literal["deterministic", "ai", "hybrid"] = Field(
        description="Primary provenance for the resulting draft fields."
    )
