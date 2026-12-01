"""Part D · Reports and administrator actions."""


class ModerationService:
    def __init__(self, projects):
        self.projects = projects

    def report(self, state, db, user, data, accessible):
        """TODO D · Verify reportable targets and persist a report."""
        raise NotImplementedError

    def moderate(self, state, user, data):
        """TODO D · Apply an authorized action and append an audit entry."""
        raise NotImplementedError
