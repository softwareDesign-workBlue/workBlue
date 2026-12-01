"""HTTP-to-domain map for the API. Implement dispatch after adding storage."""

from data.external import MockNotificationGateway
from domain.accounts import AccountService
from domain.collaboration import CollaborationService
from domain.community import CommunityService
from domain.deliverables import DeliverableService
from domain.matching import MatchingService
from domain.moderation import ModerationService
from domain.notifications import NotificationService
from domain.projects import ProjectService

GET_ROUTES = {
    "bootstrap": "workspace.bootstrap",
    "account-impact": "accounts.impact",
    "admin": "workspace.admin",
}
GET_BY_ID = {
    "project": "workspace.detail",
    "proposal": "matching.see",
    "file": "workspace.file",
}
POST_ROUTES = {
    "signup": "accounts.authenticate",
    "login": "accounts.authenticate",
    "logout": "accounts.authenticate",
    "recover": "accounts.authenticate",
    "account-close": "accounts.close",
    "profile": "accounts.save_profile",
    "portfolio": "accounts.portfolio",
    "post": "community.save",
    "project": "projects.save",
    "cancel": "projects.cancel",
    "proposal": "matching.add",
    "proposal-decision": "matching.respond",
    "terms": "collaboration.save",
    "terms-decision": "collaboration.decide",
    "progress": "projects.progress",
    "termination": "projects.terminate",
    "read-alerts": "workspace.change",
    "deliverable": "deliverables.submit",
    "review": "deliverables.review",
    "report": "moderation.report",
    "moderate": "moderation.moderate",
}


class Workspace:
    def __init__(self):
        self.projects = ProjectService(NotificationService(MockNotificationGateway()))
        self.accounts = AccountService(self.projects)
        self.community = CommunityService()
        self.matching = MatchingService(self.projects)
        self.collaboration = CollaborationService(self.projects)
        self.deliverables = DeliverableService(self.projects)
        self.moderation = ModerationService(self.projects)

    def bootstrap(self, state, user):
        """TODO · Build the initial view with records visible to the caller."""
        raise NotImplementedError

    def detail(self, state, user, ident):
        """TODO · Return project details for the caller's access level."""
        raise NotImplementedError

    def admin(self, state, user):
        """TODO D · Restrict operational views to administrators."""
        raise NotImplementedError

    def file(self, state, user, ident):
        """TODO · Resolve an attachment after checking access to its owner record."""
        raise NotImplementedError

    def change(self, state, db, user, action, data):
        """TODO · Wire validated write requests to the services and transaction."""
        raise NotImplementedError
