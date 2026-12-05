from domain.access import AccessControl as Access
from domain.model import CATEGORIES, add, budget, now, require, schedule, string, tags, today
from domain.project_lifecycle import ProjectLifecycle


class ProjectService(ProjectLifecycle):
    def __init__(self, notifications):
        self.notifications = notifications

    def get(self, state, ident):
        return Access.get(state["projects"], ident)

    def save(self, state, user, data):
        actor = Access.check(user, ("CLIENT",))
        project = self.get(state, data["id"]) if data.get("id") else None
        if project:
            require(project["owner"] == actor, "공고 작성자만 수정할 수 있습니다.", 403)
            require(project["status"] == "OPEN", "모집 중인 공고만 직접 수정할 수 있습니다.", 409)
        category = tags(data, "categories", CATEGORIES)
        fields = dict(title=string(data, "title", "제목", 100),
                      description=string(data, "description", "작업 내용", 4000),
                      outcome=string(data, "outcome", "기대 결과", 2000),
                      category=category[0], categories=category,
                      skills=tags(data, "skills") if data.get("skills") else category,
                      budget=budget(data), **schedule(data, project.get("registrationDate", today()) if project else today()))
        if project is None:
            project = add(state["projects"], owner=actor, status="OPEN", registrationDate=today(),
                          terms=[], history=[], deliveries=[], progress=[], terminations=[], **fields)
            self.record(project, "프로젝트 등록", actor, status="OPEN")
        else:
            project.update(fields)
            self.record(project, "공고 수정", actor)
        return project["id"]

    @staticmethod
    def close_proposal(proposal, status, reason):
        proposal.update(status=status, closeReason=reason, closedAt=now())

    def cancel(self, state, user, data):
        actor = Access.check(user, ("CLIENT",))
        project = self.get(state, data.get("id"))
        require(project["owner"] == actor, "공고 작성자만 취소할 수 있습니다.", 403)
        require(data.get("confirm") is True, "취소에 동의해 주세요.")
        require(project["status"] in ("OPEN", "NEGOTIATING"), "협업 확정 전 프로젝트만 취소할 수 있습니다.", 409)
        self.cancel_open(state, project, actor, "공고 작성자가 프로젝트를 취소했습니다.")
        return project["id"]

    def cancel_open(self, state, project, actor, reason):
        for proposal in state["proposals"].values():
            if proposal["project"] == project["id"] and proposal["status"] in ("PENDING", "NEGOTIATING"):
                self.close_proposal(proposal, "CLOSED", reason)
                self.notify(state, project, actor, reason, (proposal["client"], proposal["freelancer"]))
        term = self.pending_term(project)
        if term:
            term["status"] = "CLOSED"
            self.decision(term, "CLOSED", actor)
        self.transition(project, "CANCELLED", actor, reason)
