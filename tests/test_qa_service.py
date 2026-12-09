from app.services.qa_service import _tokens, build_extractive_answer


def test_tokens_normalize_common_submission_synonyms():
    assert "submit" in _tokens("submitted submission submitting")
    assert "file" in _tokens("files")


def test_extracts_complete_numbered_submission_list():
    source = """Submission requirements:
1. ARMv8 code file (.s)
2. README file (.txt)
3. Report (.docx or .pdf)"""
    answer, selected = build_extractive_answer(
        "What files must be submitted?",
        [(0.8, source)],
    )
    assert "ARMv8 code file" in answer
    assert "README file" in answer
    assert "Report" in answer
    assert len(selected) >= 1


def test_returns_no_answer_when_no_relevant_content_exists():
    answer, selected = build_extractive_answer(
        "What files must be submitted?",
        [(0.1, "The weather is sunny today.")],
    )
    assert answer == ""
    assert selected == []


def test_duplicate_passages_are_not_repeated():
    passage = "The report must include memory snapshots and test outputs."
    answer, selected = build_extractive_answer(
        "What must the report include?",
        [(0.9, passage), (0.8, passage)],
    )
    assert answer.count(passage) == 1
    assert len(selected) == 1
