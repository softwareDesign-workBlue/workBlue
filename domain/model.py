"""Shared role and state names used by the Workblue API."""

BUSINESS = ("CLIENT", "FREELANCER")
ADMIN = "ADMIN"
CATEGORIES = ("개발", "디자인", "기획", "콘텐츠", "번역", "데이터")

PROPOSAL_DIRECTIONS = ("CLIENT_TO_FREELANCER", "FREELANCER_TO_CLIENT")
PROJECT_STATES = (
    "OPEN", "NEGOTIATING", "IN_PROGRESS", "REVIEW", "REVISION",
    "COMPLETED", "CANCELLED", "TERMINATED", "ON_HOLD",
)
ACTIVE_WORK = ("IN_PROGRESS", "REVIEW", "REVISION")
FINAL = ("COMPLETED", "CANCELLED", "TERMINATED")


class DomainError(Exception):
    """A domain rule failure that the HTTP layer can translate to a response."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status
