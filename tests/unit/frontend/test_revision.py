"""Regression coverage for Rahul J's revision features."""

from frontend.revision import make_bookmark, quiz_report, quiz_review, save_bookmark


def test_bookmark_retains_sources_and_deduplicates():
    payload = {
        "request_id": "r1",
        "document_name": "chapter.pdf",
        "study_notes": {
            "chapter_name": "Memory",
            "summary": "Pages map to frames.",
            "topic_explanations": [
                {
                    "topic_title": "Paging",
                    "explanation": "A method.",
                    "citations": [{"page_number": 4}],
                }
            ],
        },
    }
    saved = save_bookmark([], payload)
    assert len(save_bookmark(saved, payload)) == 1
    assert "page 4" in saved[0]["markdown"]
    assert "Pages map" in saved[0]["markdown"]
    assert make_bookmark(payload)["id"] == saved[0]["id"]


def test_review_does_not_count_unanswered_missing_keys_as_correct():
    questions = [
        {"question_text": "Missing key"},
        {"question_id": "q2", "correct_answer": "B"},
        {"question_id": "q3", "question_type": "descriptive", "correct_answer": "text"},
    ]
    result = quiz_review(questions, {"q2": "B"})
    assert result["correct"] == 1 and result["total_mcq"] == 2
    assert result["revisit"][0]["number"] == 1


def test_report_uses_index_fallback_and_excludes_descriptive_grades():
    payload = {
        "request_id": "r",
        "quiz_generation": {
            "chapter_name": "Paging",
            "questions": [
                {
                    "question_text": "Which?",
                    "correct_answer": "A",
                    "citations": [{"document_name": "os.pdf", "page_number": 2}],
                },
                {
                    "question_text": "Explain",
                    "question_type": "descriptive",
                    "correct_answer": "Model answer",
                },
            ],
        },
    }
    text = quiz_report(payload, {"q_0": "B", "q_1": "My response"})
    assert "MCQ score: 0 / 1" in text
    assert "Revisit Q1" in text and "My response" in text
    assert "page 2" in text and "not automatically graded" in text


def test_backend_string_citations_survive_export():
    payload = {
        "study_notes": {
            "chapter_title": "Chapter",
            "topic_explanations": [
                {"topic": "Paging", "explanation": "Notes", "citations": ["[os.pdf, Page 3]"]}
            ],
        },
        "quiz_generation": {
            "questions": [
                {
                    "question_text": "Which?",
                    "correct_answer": "A",
                    "citations": ["[os.pdf, Page 3]"],
                }
            ]
        },
    }
    assert "[os.pdf, Page 3]" in make_bookmark(payload)["markdown"]
    assert "### Paging" in make_bookmark(payload)["markdown"]
    assert "[os.pdf, Page 3]" in quiz_report(payload, {})
