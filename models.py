"""Application data model — mirrors the `applications` table in supabase/schema.sql."""
from dataclasses import dataclass
from datetime import date
from typing import Any

STATUS_OPTIONS = ["Not Applied", "Applied", "Interview", "Rejected", "Offer"]


@dataclass
class Application:
    id: str | None
    university_name: str
    job_posting_link: str
    application_portal_link: str
    city_country: str
    username: str
    password: str
    application_status: str
    deadline: date | None
    submission_date: date | None
    result_date: date | None
    references_submitted: bool
    comments: str
    decision: str
    source: str

    @staticmethod
    def blank() -> "Application":
        return Application(
            id=None,
            university_name="",
            job_posting_link="",
            application_portal_link="",
            city_country="",
            username="",
            password="",
            application_status="Not Applied",
            deadline=None,
            submission_date=None,
            result_date=None,
            references_submitted=False,
            comments="",
            decision="",
            source="Manual",
        )

    @staticmethod
    def from_row(row: dict[str, Any]) -> "Application":
        return Application(
            id=row["id"],
            university_name=_str(row.get("university_name")),
            job_posting_link=_str(row.get("job_posting_link")),
            application_portal_link=_str(row.get("application_portal_link")),
            city_country=_str(row.get("city_country")),
            username=_str(row.get("username")),
            password=_str(row.get("password")),
            application_status=row.get("application_status") or "Not Applied",
            deadline=_date(row.get("deadline")),
            submission_date=_date(row.get("submission_date")),
            result_date=_date(row.get("result_date")),
            references_submitted=bool(row.get("references_submitted")),
            comments=_str(row.get("comments")),
            decision=_str(row.get("decision")),
            source=_str(row.get("source")) or "Manual",
        )

    def to_payload(self) -> dict[str, Any]:
        """Field values for insert/update, excluding id/user_id (set by caller)."""
        return {
            "university_name": self.university_name,
            "job_posting_link": self.job_posting_link,
            "application_portal_link": self.application_portal_link,
            "city_country": self.city_country,
            "username": self.username,
            "password": self.password,
            "application_status": self.application_status,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "submission_date": self.submission_date.isoformat() if self.submission_date else None,
            "result_date": self.result_date.isoformat() if self.result_date else None,
            "references_submitted": self.references_submitted,
            "comments": self.comments,
            "decision": self.decision,
        }


def _str(value: Any) -> str:
    return "" if value is None else str(value)


def _date(value: Any) -> date | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))
