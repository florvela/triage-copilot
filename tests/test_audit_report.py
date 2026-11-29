from app.adapters.local.audit import AuditLog
from app.adapters.local.audit_report import summarize


def test_summary_counts_runs_and_categories(tmp_path):
    audit = AuditLog(tmp_path)
    audit.log("run1", "plan_created", subquestions=2)
    audit.log("run1", "injection_suspected", source="matched_event", score=1.0)
    audit.log("run1", "action_pending_approval", tool="block_ip", args={})
    audit.log("run2", "action_executed", tool="notify", args={})

    report = summarize(tmp_path)
    assert report["runs"] == 2
    assert report["total_events"] == 4
    assert report["by_category"]["guardrail"] == 1
    assert report["by_category"]["approval"] == 1
    assert report["by_category"]["action"] == 1
    assert report["by_event"]["plan_created"] == 1


def test_summary_empty_when_no_log(tmp_path):
    report = summarize(tmp_path)
    assert report["runs"] == 0
    assert report["total_events"] == 0
