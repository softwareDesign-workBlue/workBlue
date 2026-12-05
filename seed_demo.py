"""Populate a WorkBlue database with presentation projects and two demo accounts."""

import argparse
import base64
import os
from datetime import date, timedelta
from getpass import getpass
from pathlib import Path

from data.repository import Repository, empty_workspace, encode_workspace, password_hash
from domain.model import now, today
from domain.workspace import Workspace


DEMO_USERS = {
    "showcase-client": ("시연 의뢰자", "showcase-client@workblue.example", "CLIENT"),
    "showcase-freelancer": ("시연 프리랜서", "showcase-freelancer@workblue.example", "FREELANCER"),
}

PROJECTS = (
    ("recruiting", "캠퍼스 행사 소개 페이지", "디자인", 900000),
    ("terms", "공유 공간 예약 서비스", "개발", 1800000),
    ("progress", "동아리 운영 대시보드", "데이터", 1600000),
    ("review", "소상공인 브랜드 가이드", "디자인", 1300000),
    ("completed", "지역 행사 뉴스레터", "콘텐츠", 750000),
)


class DemoFiles(dict):
    def save(self, ident, content):
        self[ident] = content


def make_demo(passwords):
    state = empty_workspace()
    files = DemoFiles()
    workspace = Workspace()
    for ident, (name, email, role) in DEMO_USERS.items():
        state["users"][ident] = dict(id=ident, name=name, email=email, role=role, status="ACTIVE",
                                    password=password_hash(passwords[role]), created=now())
    client = state["users"]["showcase-client"]
    freelancer = state["users"]["showcase-freelancer"]

    def change(user, action, **data):
        return workspace.change(state, files, user, action, data)

    change(freelancer, "profile", title="서비스 기획·디자인 프리랜서", specialties=["기획", "UI/UX", "데이터"],
           experience="사용자 흐름 설계부터 결과물 검토까지 참여합니다. 발표를 위해 만든 가상 프로필입니다.", public=True)
    portfolio_note = "검색 → 예약 확인 → 이용 기록의 화면 흐름\n".encode()
    change(freelancer, "portfolio", title="[시연] 캠퍼스 예약 화면 설계",
           description="검색, 예약 확인, 이용 기록의 화면 흐름을 정리한 예시입니다.", public=True,
           files=[dict(name="시연-예약흐름.txt", content=base64.b64encode(portfolio_note).decode("ascii"))])
    post = change(freelancer, "post", title="[시연] 협업을 시작하기 전 확인할 것",
                  body="작업 범위, 결과물 형식, 검토 일정, 변경 요청 방법을 합의합니다.", public=True)
    change(client, "report", type="post", target=post, reason="운영자 신고 접수 흐름을 보여 주기 위한 시연입니다.")
    change(client, "post", title="[시연] 결과물 피드백 작성 예시",
           body="어느 부분을 수정할지, 왜 필요한지, 완료 기준은 무엇인지 함께 적습니다.", public=True)

    start = today()
    due = (date.fromisoformat(start) + timedelta(days=28)).isoformat()
    for key, title, category, budget in PROJECTS:
        original = change(client, "project", title=f"[시연] {title}", categories=[category], skills=[category],
                          description=f"{title}의 기획안을 작성하고 검토 가능한 초안을 공유합니다.",
                          outcome="작업 범위, 주요 화면과 검토 기준을 담은 작업안", start=start, due=due, budget=budget)
        project = "showcase-" + key
        item = state["projects"].pop(original)
        item["id"] = project
        state["projects"][project] = item
        if key == "recruiting":
            change(freelancer, "proposal", project=project, content="행사 소개 화면의 정보 구조를 제안합니다.")
            continue

        proposal = change(client, "proposal", project=project, freelancer=freelancer["id"],
                          content="작업 범위와 검토 일정을 함께 구체화하고 싶습니다.")
        change(freelancer, "proposal-decision", id=proposal, decision="ACCEPT")
        terms = dict(id=project, scope=f"{title} 구성과 시안 작성", outcome="검토용 자료 및 의견 반영본",
                     criteria="합의한 범위와 요구사항을 충족하는 텍스트 산출물", start=start, due=due, budget=budget)
        change(client, "terms", **terms)
        if key == "terms":
            change(freelancer, "terms", baseVersion=1, reason="예약 내역 화면을 작업 범위에 추가",
                   **{**terms, "scope": "예약 화면과 예약 내역 화면의 흐름 설계"})
            change(client, "terms-decision", id=project, version=2, decision="CONSENT")
            continue

        for user in (client, freelancer):
            change(user, "terms-decision", id=project, version=1, decision="CONSENT")
        change(freelancer, "progress", id=project, kind="진행 공유",
               body="요구사항을 정리하고 첫 작업안의 구성을 확정했습니다.")
        if key == "progress":
            continue

        def submit(version, note):
            content = base64.b64encode(f"{title}\n{note}\n".encode()).decode("ascii")
            change(freelancer, "deliverable", id=project, baseVersion=version - 1, description=note,
                   files=[dict(name=f"시연-결과물-v{version}.txt", content=content)])

        submit(1, "초안의 작업 범위와 구성안을 제출합니다.")
        if key == "completed":
            change(client, "review", id=project, version=1, decision="REVISE",
                   items="발행 일정과 검토 담당을 추가해 주세요.", reason="의뢰자가 운영 일정을 확인할 수 있어야 합니다.")
            submit(2, "피드백을 반영해 발행 일정과 검토 담당을 추가했습니다.")
            change(client, "review", id=project, version=2, decision="APPROVE", confirm=True)
    return {key: values for key, values in state.items() if values}, files


def apply_sqlite(path, seed, files):
    with Repository(path).transaction() as (state, attachments):
        if DEMO_USERS.keys() <= state["users"].keys():
            return "already_seeded"
        emails = {user.get("email") for user in state["users"].values()}
        if emails.intersection(user["email"] for user in seed["users"].values()):
            raise ValueError("A presentation email address is already registered.")
        for key, entries in seed.items():
            if entries.keys() & state[key].keys():
                raise ValueError(f"Presentation data conflicts with existing {key}.")
            state[key].update(entries)
        for ident, content in files.items():
            attachments.save(ident, content)
    return "seeded"


def postgres_statement(seed, files):
    def encoded(value):
        return base64.b64encode(encode_workspace(value).encode()).decode("ascii")

    blobs = {ident: base64.b64encode(content).decode("ascii") for ident, content in files.items()}
    # Append entries in their original order. Locking and returning from the
    # update makes the workspace change and its attachment inserts atomic.
    return f"""
WITH demo AS (
    SELECT convert_from(decode('{encoded(seed)}', 'base64'), 'UTF8')::json AS state,
           convert_from(decode('{encoded(blobs)}', 'base64'), 'UTF8')::json AS files
), applied AS (
    UPDATE public.workspace w SET state = (
        SELECT json_object_agg(bucket.key,
            CASE WHEN demo.state -> bucket.key IS NULL THEN bucket.value
                 ELSE (
                     SELECT json_object_agg(entry.key, entry.value ORDER BY entry.source, entry.ordinality)
                     FROM (
                         SELECT 0 AS source, * FROM json_each(bucket.value) WITH ORDINALITY
                         UNION ALL
                         SELECT 1 AS source, * FROM json_each(demo.state -> bucket.key) WITH ORDINALITY
                     ) entry
                 )
            END ORDER BY bucket.ordinality)
        FROM json_each(w.state::json) WITH ORDINALITY AS bucket
    )::text
    FROM demo
    WHERE w.id = 1
      AND NOT EXISTS (
          SELECT 1 FROM json_each(demo.state) AS bucket
          CROSS JOIN LATERAL json_each(bucket.value) AS entry
          WHERE (w.state::jsonb -> bucket.key) ? entry.key
      )
      AND NOT EXISTS (
          SELECT 1 FROM json_each(w.state::json -> 'users') AS existing
          JOIN json_each(demo.state -> 'users') AS added
            ON existing.value ->> 'email' = added.value ->> 'email'
      )
    RETURNING w.id
), saved AS (
    INSERT INTO public.files (id, content)
    SELECT item.key, decode(item.value, 'base64')
    FROM applied CROSS JOIN demo CROSS JOIN LATERAL json_each_text(demo.files) AS item
    RETURNING id
)
SELECT CASE
    WHEN EXISTS (SELECT 1 FROM applied) THEN 'seeded'
    WHEN EXISTS (
        SELECT 1 FROM public.workspace WHERE id = 1
        AND (state::jsonb -> 'users') ?& ARRAY['showcase-client', 'showcase-freelancer']
    ) THEN 'already_seeded'
    ELSE 'conflict_or_missing_workspace'
END AS result, (SELECT count(*) FROM saved) AS attachments;
""".strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    targets = parser.add_mutually_exclusive_group()
    targets.add_argument("--db", type=Path, default=Path("var/workblue.sqlite3"), help="SQLite database path.")
    targets.add_argument("--postgres", action="store_true", help="Use DATABASE_URL and an initialized workspace.")
    targets.add_argument("--postgres-sql", type=Path, help="Write an equivalent SQL statement for the Neon SQL editor.")
    args = parser.parse_args()
    dsn = os.environ.get("DATABASE_URL")
    if args.postgres and not dsn:
        parser.error("Set DATABASE_URL before using --postgres.")

    passwords = {}
    for role in ("CLIENT", "FREELANCER"):
        value = os.environ.get(f"WORKBLUE_DEMO_{role}_PASSWORD") or getpass(f"{role} demo password: ")
        if value != value.strip() or not 12 <= len(value) <= 64:
            parser.error("Each demo password must have 12–64 characters without leading or trailing whitespace.")
        passwords[role] = value

    seed, files = make_demo(passwords)
    if args.postgres_sql:
        args.postgres_sql.write_text(postgres_statement(seed, files) + "\n", encoding="utf-8")
        print(f"SQL written to {args.postgres_sql}.")
    elif args.postgres:
        import psycopg2
        from psycopg2.extensions import parse_dsn

        options = parse_dsn(dsn)
        if options.get("sslmode") not in ("require", "verify-ca", "verify-full"):
            options["sslmode"] = "require"
        with psycopg2.connect(**options) as connection, connection.cursor() as cursor:
            cursor.execute(postgres_statement(seed, files))
            result, _ = cursor.fetchone()
            if result == "conflict_or_missing_workspace":
                parser.error("Check the workspace initialization and existing presentation IDs or emails.")
        print(result)
    else:
        print(apply_sqlite(args.db, seed, files))


if __name__ == "__main__":
    main()
