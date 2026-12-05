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

## 발표 시연 데이터

`python seed_demo.py`를 실행하고 의뢰자와 프리랜서의 시연용 비밀번호를 입력합니다. 스크립트는 SQLite에 `showcase-client@workblue.example`과 `showcase-freelancer@workblue.example` 계정을 추가합니다. 이미 이 계정으로 시연 중인 DB에는 `--reuse-accounts`를 붙여 기존 계정과 진행 이력을 유지하면서 새 시나리오를 추가합니다. 같은 시나리오를 중복으로 추가하지 않습니다.

비로그인 첫 화면은 커뮤니티입니다. 공개 게시물의 목록과 상세를 열람할 수 있습니다. 프로젝트 탐색, 프리랜서 찾기, 포트폴리오 첨부와 게시물 작성에는 로그인이 필요합니다.

시연 계정으로 로그인한 뒤 **내 프로젝트**에서 모아캠퍼스 행사 공고, 예약 조건 v2와 동의 현황, 대시보드 진행 질의응답, 브랜드 가이드 검토, FAQ 수정 요청, 뉴스레터 재제출·승인을 확인할 수 있습니다. 프리랜서는 프로젝트 탐색에서 신입생 공간 안내 콘텐츠에도 새 제안을 보낼 수 있습니다. 대기 중인 제안과 조건에는 서비스의 72시간 기한이 적용됩니다.

PostgreSQL에 적용하려면 `DATABASE_URL`을 설정하고 `python seed_demo.py --postgres`를 실행합니다. Neon SQL Editor를 이용할 경우 `python seed_demo.py --postgres-sql demo-seed.sql`로 생성한 SQL을 실행합니다. 새 계정을 만드는 SQL에는 비밀번호 해시가 포함되므로 저장소에 커밋하지 않습니다.
