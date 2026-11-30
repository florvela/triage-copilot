from triage_copilot.validation.moderation import moderate_text


def test_masks_aws_key_and_email():
    result = moderate_text("contact admin@corp.com key AKIAIOSFODNN7EXAMPLE now")
    assert "admin@corp.com" not in result.text
    assert "AKIAIOSFODNN7EXAMPLE" not in result.text
    assert "[REDACTED]" in result.text
    assert set(result.categories) == {"aws_access_key", "email"}
    assert result.flagged is True


def test_masks_credential_assignment():
    result = moderate_text("the runbook says password: hunter2 and token=abc123")
    assert "hunter2" not in result.text
    assert "abc123" not in result.text
    assert "credential_assignment" in result.categories


def test_clean_text_untouched():
    text = "Isolate the host and review the authentication logs."
    result = moderate_text(text)
    assert result.text == text
    assert result.categories == []
    assert result.flagged is False
