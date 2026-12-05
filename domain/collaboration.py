from domain.access import AccessControl as Access
from domain.model import ACTIVE_WORK, HOUR_72, budget, now, require, schedule, string

class CollaborationService:
    def __init__(self, projects):
        self.projects = projects

    def context(self, state, user, data):
        project = self.projects.get(state, data.get("id"))
        actor = Access.check(user)
        initial = project["status"] == "NEGOTIATING"
        require(initial or project["status"] in ACTIVE_WORK, "현재 상태에서는 조건을 조율할 수 없습니다.", 409)
        proposal = state["proposals"].get(project.get("selected"))
        people = (project["owner"], proposal["freelancer"] if initial else project.get("freelancer"))
        require(actor in people, "협업 당사자만 조건을 조율할 수 있습니다.", 403)
        Access.active_parties(state, people)
        return project, actor, initial, proposal, people

    def save(self, state, user, data):
        project, actor, initial, _, people = self.context(state, user, data)
        pending = self.projects.pending_term(project)
        require(data.get("baseVersion") == (pending["version"] if pending else project.get("agreed")),
                "조건이 갱신되었습니다. 최신 버전을 확인해 주세요.", 409)
        item = dict(version=len(project["terms"])+1, author=actor, time=now(), expires=now()+HOUR_72,
                    proposal=project["selected"],
                    kind="INITIAL" if initial else "CHANGE", status="PENDING", consents={}, decisions=[],
                    scope=string(data, "scope", "작업 범위", 4000),
                    outcome=string(data, "outcome", "기대 결과", 2000),
                    criteria=string(data, "criteria", "제출 기준", 2000),
                    reason=string(data, "reason", "변경 사유", 2000, 0 if initial and not pending else 1),
                    budget=budget(data), **schedule(data))
        if pending:
            pending["status"] = "SUPERSEDED"
            self.projects.decision(pending, "SUPERSEDED", actor)
        project["terms"].append(item)
        self.projects.record(project, f"협업 조건 v{item['version']} 등록", actor, item["reason"])
        self.projects.notify(state, project, actor, "새 협업 조건을 확인해 주세요.", people)
        return project["id"]

    def decide(self, state, user, data):
        project, actor, initial, proposal, people = self.context(state, user, data)
        action = data.get("decision")
        if initial and action == "END":
            self.projects.end_negotiation(state, project, string(data, "reason", "조율 종료 사유", 2000), actor)
            return project["id"]
        term = self.projects.pending_term(project)
        require(term and data.get("version") == term["version"], "동의 가능한 최신 조건을 확인해 주세요.", 409)
        require(action in ("CONSENT", "REVOKE", "REJECT", "WITHDRAW"), "조건 결정을 선택해 주세요.")
        if action == "REVOKE":
            require(actor in term["consents"], "철회할 동의가 없습니다.", 409)
            del term["consents"][actor]
        elif action == "CONSENT":
            if actor in term["consents"]:
                return project["id"]
            term["consents"][actor] = now()
        else:
            require(not initial, "최초 조율은 조율 종료로 처리해 주세요.", 409)
            require((action == "WITHDRAW") == (actor == term["author"]), "이 결정을 할 권한이 없습니다.", 403)
            term["status"] = "WITHDRAWN" if action == "WITHDRAW" else "REJECTED"
        self.projects.decision(term, action, actor)
        labels = {"CONSENT": "조건 동의", "REVOKE": "조건 동의 철회", "REJECT": "변경안 거절", "WITHDRAW": "변경안 철회"}
        self.projects.record(project, labels[action], actor, f"조건 v{term['version']}")
        if all(person in term["consents"] for person in people) and term["status"] == "PENDING":
            self.confirm(state, project, term, proposal, actor, initial)
        else:
            self.projects.notify(state, project, actor, f"{project['title']} · {labels[action]}", people)
        return project["id"]

    def confirm(self, state, project, term, proposal, actor, initial):
        term.update(status="CONFIRMED", confirmedAt=now())
        project["agreed"] = term["version"]
        if initial:
            project["freelancer"] = proposal["freelancer"]
            proposal.update(status="CONFIRMED", confirmedAt=now())
            for other in state["proposals"].values():
                if other["project"] == project["id"] and other["status"] == "PENDING":
                    self.projects.close_proposal(other, "CLOSED", "다른 후보와 협업 확정")
                    self.projects.notifications.send(state, other["freelancer"], "다른 후보와 협업이 확정되어 제안이 종료되었습니다.",
                                                     f"proposals/{other['id']}")
            self.projects.transition(project, "IN_PROGRESS", actor, "같은 최신 조건에 양측 동의")
            label = "협업 확정 · 진행 중"
        else:
            self.projects.record(project, "변경 합의 반영", actor, f"조건 v{term['version']}")
            label = "변경 합의 반영"
        for person in Access.parties(project):
            self.projects.notifications.send(state, person, f"{project['title']} · {label}", f"project/{project['id']}")
