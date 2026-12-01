"""Part C · Versioned terms, agreement and collaboration changes."""


class CollaborationService:
    def __init__(self, projects):
        self.projects = projects

    def save(self, state, user, data):
        """TODO C · Register an initial version or an after-start change."""
        raise NotImplementedError

    def decide(self, state, user, data):
        """TODO C · Record a participant's decision for the current version."""
        raise NotImplementedError

    def confirm(self, state, project, term, proposal, actor, initial):
        """TODO C · Confirm matching consent and apply the project transition."""
        raise NotImplementedError
