"""Part A · Accounts, profiles and portfolios."""


class AccountService:
    def __init__(self, projects):
        self.projects = projects

    def authenticate(self, state, action, data, token):
        """TODO A · Handle signup, login, logout and account recovery."""
        raise NotImplementedError

    def impact(self, state, user):
        """TODO A · Ask the project service which collaborations affect closure."""
        raise NotImplementedError

    def close(self, state, db, user, data):
        """TODO A · Validate account closure and handle affected work."""
        raise NotImplementedError

    def save_profile(self, state, user, data):
        """TODO A · Save a freelancer's profile and visibility."""
        raise NotImplementedError

    def portfolio(self, state, db, user, data):
        """TODO A · Manage portfolio entries and attachments."""
        raise NotImplementedError
