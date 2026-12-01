"""Part A · Role, ownership and project access rules."""

from domain.model import BUSINESS


class AccessControl:
    @staticmethod
    def check(user, roles=BUSINESS):
        """TODO A · Validate the current account and allowed roles."""
        raise NotImplementedError

    @staticmethod
    def parties(project):
        """TODO A · Return the confirmed participants for a project."""
        raise NotImplementedError

    @classmethod
    def participant(cls, user, project):
        """TODO A · Require participant access before private data is returned."""
        raise NotImplementedError
