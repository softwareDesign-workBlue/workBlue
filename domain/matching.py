"""Part B · Client-to-freelancer and freelancer-to-client proposals."""


class MatchingService:
    def __init__(self, projects):
        self.projects = projects

    def add(self, state, user, data):
        """TODO B · Resolve direction, participants and eligibility."""
        raise NotImplementedError

    def see(self, state, user, ident):
        """TODO B · Return a proposal visible to the caller."""
        raise NotImplementedError

    def respond(self, state, user, data):
        """TODO B · Record the decision. Acceptance enters NEGOTIATING."""
        raise NotImplementedError
