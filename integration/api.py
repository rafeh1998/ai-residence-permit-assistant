"""Typed baseline API for the stateless residence permit flow."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import JSONResponse, Response

from backend.flow import (
    FlowValidationError,
    QuestionNotFoundError,
    accept_answer,
    clean_answers,
    go_back,
    open_flow,
    show_question_for_edit,
)
from backend.spec import DEMO_QUESTION_IDS, load_contract, load_runtime_contract
from backend.validation import validate_answer, validate_answers
from integration.api_models import (
    BootstrapPreset,
    BootstrapResponse,
    ErrorResponse,
    FlowRequest,
    FlowResponse,
    PdfRequest,
    ValidateAnswerRequest,
    ValidateAnswerResponse,
)
from pdf_service.fill_pdf import make_template, render_pdf

CONTRACT = load_runtime_contract()
FULL_CONTRACT = load_contract()
TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "placeholder.pdf"

router = APIRouter(prefix="/api")


def error_response(
    message: str,
    status_code: int,
    field_errors: dict[str, list[str]] | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        message=message,
        field_errors=field_errors or {},
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


@router.get("/bootstrap", response_model=BootstrapResponse)
def bootstrap() -> BootstrapResponse:
    return BootstrapResponse(
        version=CONTRACT.version,
        presets=[
            BootstrapPreset(id=preset.id, label=preset.label, answers=preset.answers)
            for preset in CONTRACT.presets
        ],
    )


@router.post(
    "/validate-answer",
    response_model=ValidateAnswerResponse,
    responses={404: {"model": ErrorResponse}},
)
def validate_one_answer(request: ValidateAnswerRequest):
    try:
        question = FULL_CONTRACT.question(request.question_id)
    except KeyError:
        return error_response("Question not found.", 404)
    errors = validate_answer(question, request.value)
    return ValidateAnswerResponse(valid=not errors, errors=errors)


def _flow_result(request: FlowRequest) -> dict:
    action = request.action
    if action.kind == "open":
        return open_flow(CONTRACT, request.answers)
    if action.kind == "back":
        return go_back(CONTRACT, request.answers, action.question_id)
    if action.kind == "edit":
        return show_question_for_edit(CONTRACT, request.answers, action.question_id)
    mode = "edit" if action.kind == "accept_edit" else "normal"
    return accept_answer(
        CONTRACT,
        request.answers,
        action.question_id,
        action.value,
        mode=mode,
    )


@router.post(
    "/flow",
    response_model=FlowResponse,
    responses={
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
def flow(request: FlowRequest):
    try:
        return _flow_result(request)
    except QuestionNotFoundError:
        return error_response("Question not found.", 404)
    except FlowValidationError as error:
        return error_response(
            "Answer validation failed.",
            422,
            error.field_errors,
        )


@router.post(
    "/pdf",
    responses={
        200: {"content": {"application/pdf": {}}},
        422: {"model": ErrorResponse},
    },
)
def pdf(request: PdfRequest):
    submitted = {
        question_id: value
        for question_id, value in request.answers.items()
        if question_id not in DEMO_QUESTION_IDS
    }
    errors = validate_answers(CONTRACT, submitted)
    if errors:
        return error_response("Answer validation failed.", 422, errors)
    answers = clean_answers(CONTRACT, submitted)
    # The temporary placeholder form only has a single name field.
    name = " ".join(
        part for part in (answers.get("first_name"), answers.get("family_name")) if part
    )
    pdf_answers = {**answers, "full_name": name}

    if not TEMPLATE_PATH.exists():
        make_template(str(TEMPLATE_PATH))
    data = render_pdf(pdf_answers, FULL_CONTRACT.field_map, str(TEMPLATE_PATH))
    return Response(
        content=data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="residence-permit-form.pdf"',
        },
    )
