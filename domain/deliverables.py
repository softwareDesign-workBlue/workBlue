from domain.access import AccessControl as Access
from domain.attachments import attachments
from domain.model import flag, now, require, string, today

class DeliverableService:
    def __init__(self, projects):
        self.projects = projects

    def submit(self, state, db, user, data):
        project = self.projects.get(state, data.get("id"))
        actor = Access.participant(user, project)
        require(user["role"] == "FREELANCER", "확정 프리랜서만 제출할 수 있습니다.", 403)
        require(project["status"] in ("IN_PROGRESS", "REVISION"), "현재 상태에서는 결과물을 제출할 수 없습니다.", 409)
        versions = project["deliveries"]
        require(data.get("baseVersion") == len(versions), "최신 결과물과 수정 요청을 확인해 주세요.", 409)
        feedback = versions[-1].get("feedback") if versions else None
        agreed = project["terms"][project["agreed"]-1]
        item = dict(version=len(versions)+1, description=string(data, "description", "제출 설명", 2000),
                    author=actor, time=now(), status="SUBMITTED", agreement=project["agreed"],
                    revisionOf=len(versions) if feedback else None, late=today() > agreed["due"],
                    **attachments(db, data))
        versions.append(item)
        self.projects.transition(project, "REVIEW", actor, f"결과물 v{item['version']} 제출")
        self.projects.notify(state, project, actor, f"{project['title']} · 결과물 검토가 필요합니다.")
        return project["id"]

    def review(self, state, user, data):
        project = self.projects.get(state, data.get("id"))
        actor = Access.participant(user, project)
        require(user["role"] == "CLIENT", "의뢰자만 결과물을 검토할 수 있습니다.", 403)
        require(project["status"] == "REVIEW", "검토 중인 결과물만 처리할 수 있습니다.", 409)
        current = project["deliveries"][-1]
        require(current["version"] == data.get("version"), "최신 제출 버전을 선택해 주세요.", 409)
        action = data.get("decision")
        if action == "REVISE":
            current["status"] = "REVISION_REQUESTED"
            current["feedback"] = dict(items=string(data, "items", "수정 항목", 2000),
                                       reason=string(data, "reason", "수정 사유", 2000), author=actor, time=now())
            status, message = "REVISION", "수정 요청"
        else:
            require(action == "APPROVE" and flag(data, "confirm"), "최종 완료 안내에 동의해 주세요.")
            require(not self.projects.pending_term(project), "진행 중인 변경 조율을 먼저 처리해 주세요.", 409)
            current.update(status="APPROVED", approvedAt=now())
            pending = self.projects.pending_end(project)
            if pending:
                pending.update(status="CLOSED", closedAt=now(), reasonClosed="프로젝트 완료")
            project.update(completedAt=now(), completedVersion=current["version"])
            status, message = "COMPLETED", "결과물 승인 및 완료"
        self.projects.transition(project, status, actor, message)
        self.projects.notify(state, project, actor, f"{project['title']} · {message}")
        return project["id"]
