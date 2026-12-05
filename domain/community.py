from domain.access import AccessControl as Access
from domain.model import add, flag, now, require, string

def post_visible(state, item, viewer):
    return item["status"] == "VISIBLE" and (item["owner"] == viewer or
        (item["public"] and state["users"][item["owner"]]["status"] == "ACTIVE"))

def profile_visible(state, item, viewer):
    return item["id"] == viewer or (item["public"] and state["users"][item["id"]]["status"] == "ACTIVE")

class CommunityService:
    def save(self, state, user, data):
        actor = Access.check(user)
        post = Access.get(state["posts"], data["id"]) if data.get("id") else None
        require(not post or post["owner"] == actor, "작성자만 게시물을 변경할 수 있습니다.", 403)
        if data.get("delete") is True:
            require(post and post["status"] != "DELETED" and flag(data, "confirm"), "삭제를 확인해 주세요.")
            post.update(status="DELETED", updated=now())
        else:
            require(not post or post["status"] == "VISIBLE", "현재 상태에서는 글을 수정할 수 없습니다.", 409)
            fields = dict(title=string(data, "title", "제목", 100), body=string(data, "body", "본문", 4000),
                          public=flag(data, "public"))
            if post:
                post.update(**fields, updated=now())
            else:
                post = add(state["posts"], owner=actor, status="VISIBLE", **fields)
        return post["id"]
