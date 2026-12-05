"""Session-only revision shelf and honest, deterministic quiz-report export."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def make_bookmark(payload: dict[str, Any]) -> dict[str, str]:
    notes = payload.get("study_notes") or {}
    title = str(
        notes.get("chapter_name")
        or notes.get("chapter_title")
        or payload.get("chapter_name")
        or "Study notes"
    )
    summary = str(notes.get("summary") or notes.get("chapter_summary") or "No summary available.")
    request_id = str(payload.get("request_id") or "")
    document = str(payload.get("document_name") or payload.get("document_id") or "Course document")
    identifier = hashlib.sha256(
        json.dumps([request_id, document, title, summary]).encode()
    ).hexdigest()[:20]
    lines = [
        f"## {title}",
        "",
        f"Document: {document}",
        f"Request: {request_id or 'Not supplied'}",
        "",
        summary,
        "",
    ]
    for topic in notes.get("topic_explanations") or []:
        lines.extend(
            [
                f"### {topic.get('topic_title') or topic.get('topic') or 'Topic'}",
                str(topic.get("explanation") or ""),
                "",
            ]
        )
    cites = notes.get("citations") or []
    for topic in notes.get("topic_explanations") or []:
        cites = cites + (topic.get("citations") or [])
    if cites:
        lines.append("### Source references")
        for cite in cites:
            if isinstance(cite, dict):
                lines.append(
                    f"- {cite.get('document_name', document)}, page {cite.get('page_number', '?')}"
                )
            elif isinstance(cite, str):
                lines.append(f"- {cite}")
    return {
        "id": identifier,
        "title": title,
        "document": document,
        "request_id": request_id,
        "markdown": "\n".join(lines),
    }


def save_bookmark(shelf: list[dict], payload: dict) -> list[dict]:
    item = make_bookmark(payload)
    return [b for b in shelf if b["id"] != item["id"]] + [item]


def question_id(question: dict, index: int) -> str:
    return str(question.get("question_id") or f"q_{index}")


def quiz_review(questions: list[dict], answers: dict[str, str]) -> dict:
    mcqs = [
        (i, q)
        for i, q in enumerate(questions)
        if str(q.get("question_type") or "mcq").lower() == "mcq"
    ]
    correct = 0
    revisit = []
    for i, q in mcqs:
        selected = answers.get(question_id(q, i))
        expected = q.get("correct_answer")
        if selected is not None and expected is not None and selected == expected:
            correct += 1
        else:
            revisit.append({"number": i + 1, "question": q, "answer": selected})
    return {"correct": correct, "total_mcq": len(mcqs), "revisit": revisit}


def quiz_report(payload: dict, answers: dict[str, str]) -> str:
    quiz = payload.get("quiz_generation") or {}
    questions = quiz.get("questions") or []
    review = quiz_review(questions, answers)
    lines = [
        "# ScholarDesk · Rahul J",
        "",
        f"## {quiz.get('chapter_name') or 'Quiz attempt'}",
        "",
        f"Request: {payload.get('request_id') or 'Not supplied'}",
        f"MCQ score: {review['correct']} / {review['total_mcq']}",
        "Grading: local exact match against the supplied answer key. Descriptive answers are not automatically graded.",
        "",
    ]
    for i, q in enumerate(questions):
        lines.extend(
            [
                f"### Q{i + 1}. {q.get('question_text', '')}",
                f"Your answer: {answers.get(question_id(q, i)) or '(Not answered)'}",
                f"Answer key: {q.get('correct_answer') or '(Not supplied)'}",
                str(q.get("explanation") or ""),
                "",
            ]
        )
        for cite in q.get("citations") or []:
            if isinstance(cite, dict):
                lines.append(
                    f"Source: {cite.get('document_name', 'Document')}, page {cite.get('page_number', '?')}"
                )
            elif isinstance(cite, str):
                lines.append(f"Source: {cite}")
    lines.extend(
        [
            "",
            "## Focused revision",
            *[
                f"- Revisit Q{item['number']}: {item['question'].get('question_text', '')}"
                for item in review["revisit"]
            ],
            "",
            "This export includes answer keys. Keep it private while an assessment is active.",
        ]
    )
    return "\n".join(lines)
