# 워크블루 스켈레톤

프리랜서 프로젝트 협업 플랫폼의 참고용 코드입니다. 기존 구현에서 서비스 책임, 주요 메서드 시그니처, 프로젝트 상태와 API 경로를 추렸습니다. 각 `TODO`는 해당 파트가 구현할 지점입니다.

## 파트별 담당 코드

| 파트 | 담당 기능 | 주요 파일 |
|---|---|---|
| A 김예원 | 계정·역할·프로필·포트폴리오·커뮤니티 | `domain/accounts.py`, `domain/access.py`, `domain/community.py`, `presentation/accounts.js` |
| B 라피크 마니하 | 공고 등록·검색·양방향 제안 | `domain/projects.py`의 공고 메서드, `domain/matching.py`, `presentation/matching.js` |
| C 신무진 | 조건 버전·양측 동의·진행·변경·종료·알림 | `domain/collaboration.py`, `domain/projects.py`의 상태·진행 메서드, `domain/notifications.py`, `data/external.py`, `presentation/collaboration.js` |
| D 정현호 | 제출·재제출·수정 요청·승인·신고·운영 | `domain/deliverables.py`, `domain/moderation.py`, `presentation/deliverables.js` |

제안을 수락하면 B의 메서드가 프로젝트를 `NEGOTIATING`으로 전환합니다. C는 양측이 같은 최신 조건 버전에 동의했을 때 `IN_PROGRESS`로 전환합니다. D는 결과물이 제출되면 `REVIEW`, 수정 요청 시 `REVISION`, 최신 결과물 승인 시 `COMPLETED`로 전환합니다.

`server.py`는 HTTP 서버의 진입점입니다. `domain/workspace.py`에서 API 경로와 서비스의 연결을 확인할 수 있습니다. 프로젝트 상태와 역할은 `domain/model.py`, 저장소 인터페이스는 `data/repository.py`에 있습니다.
