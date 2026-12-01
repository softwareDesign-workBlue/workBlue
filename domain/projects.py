"""Parts B and C · Project posting and lifecycle."""


class ProjectService:
    def __init__(self, notifications):
        self.notifications = notifications

    def get(self, state, ident):
        """TODO B · Look up a project by ID."""
        raise NotImplementedError

    def save(self, state, user, data):
        """TODO B · Create or edit an OPEN project owned by the client."""
        raise NotImplementedError

    def cancel(self, state, user, data):
        """TODO B · Cancel an eligible posting and close pending proposals."""
        raise NotImplementedError

    def transition(self, project, status, actor, reason):
        """TODO C · Apply the transition and append its timeline entry."""
        raise NotImplementedError

    def refresh(self, state):
        """TODO C · Expire deadlines and update affected project states."""
        raise NotImplementedError

    def progress(self, state, user, data):
        """TODO C · Record collaboration progress."""
        raise NotImplementedError

    def terminate(self, state, user, data):
        """TODO C · Coordinate a termination request and its decision."""
        raise NotImplementedError

    def account_impact(self, state, ident):
        """TODO C · Describe projects and proposals affected by account closure."""
        raise NotImplementedError
