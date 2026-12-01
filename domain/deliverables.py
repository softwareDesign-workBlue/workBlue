"""Part D · Deliverables, revision requests and approval."""


class DeliverableService:
    def __init__(self, projects):
        self.projects = projects

    def submit(self, state, db, user, data):
        """TODO D · Check participant access and save a new submission version."""
        raise NotImplementedError

    def review(self, state, user, data):
        """TODO D · Request a revision or approve the current submission."""
        raise NotImplementedError
