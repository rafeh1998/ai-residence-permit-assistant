"""Pydantic models that define the single typed API contract."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field

AnswerValue = str | bool | list[str] | list[dict[str, Any]]


class ErrorResponse(BaseModel):
    message: str
    field_errors: dict[str, list[str]] = Field(default_factory=dict)


class BootstrapPreset(BaseModel):
    id: str
    label: str
    answers: dict[str, AnswerValue]


class BootstrapResponse(BaseModel):
    version: str
    presets: list[BootstrapPreset]


class ValidateAnswerRequest(BaseModel):
    question_id: str
    value: AnswerValue


class ValidateAnswerResponse(BaseModel):
    valid: bool
    errors: list[str]


class OpenAction(BaseModel):
    kind: Literal["open"]


class BackAction(BaseModel):
    kind: Literal["back"]
    question_id: str


class EditAction(BaseModel):
    kind: Literal["edit"]
    question_id: str


class AcceptAction(BaseModel):
    kind: Literal["accept"]
    question_id: str
    value: AnswerValue


class AcceptEditAction(BaseModel):
    kind: Literal["accept_edit"]
    question_id: str
    value: AnswerValue


FlowAction = Annotated[
    OpenAction | BackAction | EditAction | AcceptAction | AcceptEditAction,
    Field(discriminator="kind"),
]


class FlowRequest(BaseModel):
    answers: dict[str, AnswerValue] = Field(default_factory=dict)
    action: FlowAction


class ReviewWarning(BaseModel):
    id: str
    message: str


class QuestionChoice(BaseModel):
    value: str
    label: str


class QuestionView(BaseModel):
    id: str
    text: str
    type: str
    required: bool
    choices: list[QuestionChoice] = Field(default_factory=list)
    min_items: int = 0
    max_items: int | None = None
    default: Any = None
    item_fields: dict[str, "QuestionView"] = Field(default_factory=dict)
    section: str


class ProgressView(BaseModel):
    answered: int
    number: int
    section: str


class QuestionScreen(BaseModel):
    kind: Literal["question"]
    question: QuestionView
    mode: Literal["normal", "edit"]
    progress: ProgressView
    answer: AnswerValue | None = None
    warnings: list[ReviewWarning] = Field(default_factory=list)


class SummaryItem(BaseModel):
    id: str
    label: str
    value: Any


class SummarySection(BaseModel):
    title: str
    items: list[SummaryItem]


class SummaryScreen(BaseModel):
    kind: Literal["summary"]
    sections: list[SummarySection]
    warnings: list[ReviewWarning] = Field(default_factory=list)


Screen = Annotated[
    QuestionScreen | SummaryScreen,
    Field(discriminator="kind"),
]


class FlowResponse(BaseModel):
    screen: Screen
    answers: dict[str, AnswerValue]


class PdfRequest(BaseModel):
    answers: dict[str, AnswerValue] = Field(default_factory=dict)
