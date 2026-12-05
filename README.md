# 워크블루

프리랜서와 의뢰자가 공고를 등록하고, 협업 조건에 합의한 뒤 결과물을 제출하고 검토하는 웹 애플리케이션입니다.

## 파트별 담당 코드

| 파트 | 담당 기능 | 주요 파일 |
|---|---|---|
| A 김예원 | 계정·역할·프로필·포트폴리오·커뮤니티 | `domain/accounts.py`, `domain/access.py`, `domain/community.py`, `presentation/accounts.js` |
| B 라피크 마니하 | 공고 등록·검색·양방향 제안 | `domain/projects.py`의 공고 메서드, `domain/matching.py`, `presentation/matching.js` |
| C 신무진 | 조건 버전·양측 동의·진행·변경·종료·알림 | `domain/collaboration.py`, `domain/project_lifecycle.py`, `domain/notifications.py`, `data/external.py`, `presentation/collaboration.js` |
| D 정현호 | 제출·재제출·수정 요청·승인·신고·운영 | `domain/deliverables.py`, `domain/moderation.py`, `presentation/deliverables.js` |

제안을 수락하면 B의 메서드가 프로젝트를 `NEGOTIATING`으로 전환합니다. C는 양측이 같은 최신 조건 버전에 동의했을 때 `IN_PROGRESS`로 전환합니다. D는 결과물이 제출되면 `REVIEW`, 수정 요청 시 `REVISION`, 최신 결과물 승인 시 `COMPLETED`로 전환합니다.

`server.py`는 HTTP 서버의 진입점입니다. `domain/workspace.py`에서 API 경로와 서비스의 연결을 확인할 수 있습니다. 프로젝트 상태와 역할은 `domain/model.py`, 저장소 인터페이스는 `data/repository.py`에 있습니다.

## 실행

A~D 변경 사항을 모두 합친 뒤 Python 3.10 이상에서 `python server.py`를 실행합니다. [http://127.0.0.1:18437](http://127.0.0.1:18437/)을 열고, 필요하면 `python verify.py`로 검증합니다. 로컬 실행은 SQLite를 사용합니다.
