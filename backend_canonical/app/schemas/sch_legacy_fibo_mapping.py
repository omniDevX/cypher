from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, field_validator, model_validator

EXPECTED_TARGET_KIND = {
    "entity": "class",
    "field": "property",
    "relationship": "relationship",
}


class MappingInput(BaseModel):
    """Shape and cheap cross-field rules only. Vocabulary/lineage checks live in the service."""

    source_ref: str
    source_kind: Literal["entity", "field", "relationship"]
    source_table: str
    source_field: str | None = None
    graph_element: str
    fibo_target_kind: Literal["class", "property", "relationship"]
    fibo_iri: str | None = None
    fibo_label: str
    rationale: str = ""
    is_cde: bool = False
    cde_definition: str | None = None
    review_status: Literal["draft", "reviewed"] = "draft"

    @field_validator("fibo_iri")
    @classmethod
    def require_absolute_iri_when_provided(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        value = value.strip()
        if not value.startswith(("https://", "http://")):
            raise ValueError("FIBO IRI must be an absolute HTTP or HTTPS URI")
        return value

    @model_validator(mode="after")
    def validate_kind_and_cde(self) -> MappingInput:
        expected = EXPECTED_TARGET_KIND[self.source_kind]
        if self.fibo_target_kind != expected:
            raise ValueError(
                f"{self.source_kind} sources must map to a FIBO {expected}"
            )
        if self.is_cde and self.source_kind != "field":
            raise ValueError("CDE designation applies to legacy fields")
        if self.is_cde and not (self.cde_definition or "").strip():
            raise ValueError("Enter a CDE definition when marking a field as a CDE")
        if not self.is_cde:
            self.cde_definition = None
        return self

