from domain.access import AccessControl as Access
from domain.model import HOUR_72, add, now, require, string

class MatchingService:
    def __init__(self, projects):
        self.projects = projects

    def add(self, state, user, data):
        actor = Access.check(user)
        project = self.projects.get(state, data.get("project"))
        owner = project["owner"]
        if user["role"] == "CLIENT":
            require(actor == owner, "본인 프로젝트에서 협업을 제안해 주세요.", 403)
            freelancer = state["users"].get(data.get("freelancer"))
            profile = state["profiles"].get(data.get("freelancer"))
            require(freelancer and freelancer["role"] == "FREELANCER" and profile and profile["public"],
                    "공개 프리랜서를 선택해 주세요.", 404)
            partner, target, direction = freelancer["id"], freelancer["id"], "CLIENT_TO_FREELANCER"
        else:
            partner, target, direction = actor, owner, "FREELANCER_TO_CLIENT"
        require(project["status"] == "OPEN", "모집 중인 프로젝트에만 제안할 수 있습니다.", 409)
        Access.active_parties(state, (owner, partner))
        require(not any(p["project"] == project["id"] and p["freelancer"] == partner and
                        p["status"] in ("PENDING", "NEGOTIATING") for p in state["proposals"].values()),
                "이 프로젝트에 같은 당사자의 유효한 제안이 있습니다. 제안함에서 확인해 주세요.", 409)
        item = add(state["proposals"], project=project["id"], sender=actor, receiver=target,
                   client=owner, freelancer=partner, status="PENDING", direction=direction,
                   content=string(data, "content", "제안 내용", 2000), expires=now()+HOUR_72)
        self.projects.notifications.send(state, target, f"{project['title']} · 새 제안이 도착했습니다.",
                                         f"proposals/{item['id']}")
        return item["id"]

    def see(self, state, user, ident):
        actor = Access.check(user)
        item = Access.get(state["proposals"], ident)
        require(actor in (item["sender"], item["receiver"]), "제안 당사자만 확인할 수 있습니다.", 403)
        if actor == item["receiver"] and "seenAt" not in item:
            item["seenAt"] = now()
        return item

    def respond(self, state, user, data):
        actor = Access.check(user)
        item = Access.get(state["proposals"], data.get("id"))
        require(actor in (item["sender"], item["receiver"]), "제안 당사자만 처리할 수 있습니다.", 403)
        require(item["status"] == "PENDING", "대기 중인 제안만 처리할 수 있습니다.", 409)
        action = data.get("decision")
        require(action in ("ACCEPT", "REJECT", "WITHDRAW"), "제안 결정을 선택해 주세요.")
        require((actor == item["sender"]) == (action == "WITHDRAW"), "이 결정을 할 권한이 없습니다.", 403)
        project = self.projects.get(state, item["project"])
        if action == "ACCEPT":
            require(project["status"] == "OPEN", "이 프로젝트는 이미 다른 후보와 조율 중이거나 종료되었습니다.", 409)
            Access.active_parties(state, (item["client"], item["freelancer"]))
            item.update(status="NEGOTIATING", acceptedAt=now())
            project.update(selected=item["id"], negotiationDue=now()+HOUR_72)
            self.projects.transition(project, "NEGOTIATING", actor, "제안 수락으로 조건 조율 시작")
            label = "제안 수락 · 조건 조율 시작"
        else:
            status, label = ("REJECTED", "제안 거절") if action == "REJECT" else ("WITHDRAWN", "제안 철회")
            self.projects.close_proposal(item, status, label)
        other = item["receiver"] if actor == item["sender"] else item["sender"]
        self.projects.notifications.send(state, other, f"{project['title']} · {label}", f"proposals/{item['id']}")
        return item["id"]
