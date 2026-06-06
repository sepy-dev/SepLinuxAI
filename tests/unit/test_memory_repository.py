from pathlib import Path

from archguard.core.models.memory import HistoryEntry, IssueRecord
from archguard.infrastructure.persistence.database import Database
from archguard.infrastructure.persistence.sqlite_repository import SQLiteRepository


def test_sqlite_repository_roundtrip(tmp_path: Path) -> None:
    db = Database(tmp_path / "test.db")
    repo = SQLiteRepository(db)

    issue_id = repo.save_issue(
        IssueRecord(
            title="Test issue",
            description="Disk almost full",
            severity="warning",
            category="disk",
            source="test",
        )
    )
    issues = repo.get_recent_issues()
    assert issues[0].id == issue_id

    action_id = repo.save_action(
        HistoryEntry(
            action_type="view_logs",
            target="system",
            status="success",
            user_approved=True,
        )
    )
    history = repo.get_action_history()
    assert history[0].id == action_id
    db.close()
