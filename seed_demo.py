"""Populate a WorkBlue database with presentation projects and two demo accounts."""

import argparse
import base64
import json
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

FIXTURE = Path(__file__).with_name("demo_data.json")
BATCH_PROJECT = "showcase-v2-event"


class DemoFiles(dict):
    def save(self, ident, content):
        self[ident] = content


def text_attachment(name, body):
    return dict(name=name, content=base64.b64encode(body.encode()).decode("ascii"))


def make_demo(passwords=None):
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    state = empty_workspace()
    files = DemoFiles()
    workspace = Workspace()
    for ident, (name, email, role) in DEMO_USERS.items():
        state["users"][ident] = dict(id=ident, name=name, email=email, role=role, status="ACTIVE", created=now())
        if passwords is not None:
            state["users"][ident]["password"] = password_hash(passwords[role])
    client = state["users"]["showcase-client"]
    freelancer = state["users"]["showcase-freelancer"]

    def change(user, action, **data):
        return workspace.change(state, files, user, action, data)

    by_role = {"CLIENT": client, "FREELANCER": freelancer}
    change(freelancer, "profile", title="교육 서비스 UX·콘텐츠 프리랜서", specialties=["기획", "UI/UX", "콘텐츠"],
           experience="교육기관 예약과 행사 안내의 사용자 흐름을 설계하고, 결과물에 검수 기준을 함께 정리합니다.", public=True)
    portfolio = fixture["portfolio"]
    change(freelancer, "portfolio", title="[시연] " + portfolio["title"], description=portfolio["description"],
           files=[text_attachment(portfolio["file"], portfolio["body"])], public=True)
    for role, public, title, body in fixture["posts"]:
        post = change(by_role[role], "post", title="[시연] " + title, body=body, public=public)
        if title == "행사 페이지 제안서에서 꼭 확인한 두 항목":
            change(freelancer, "report", type="post", target=post, reason="정원 및 신청 마감의 표기 확인을 요청하는 가상 신고입니다.")

    start = today()
    for spec in fixture["projects"]:
        due = (date.fromisoformat(start) + timedelta(days=spec["days"])).isoformat()
        original = change(client, "project", title="[시연] " + spec["title"], categories=spec["categories"],
                          skills=spec["skills"], description=spec["brief"], outcome=spec["outcome"],
                          start=start, due=due, budget=spec["budget"])
        project = "showcase-v2-" + spec["key"]
        item = state["projects"].pop(original)
        item["id"] = project
        state["projects"][project] = item
        if spec["stage"] == "OPEN":
            if spec.get("proposal"):
                change(freelancer, "proposal", project=project, content=spec["proposal"])
            continue

        proposal = change(client, "proposal", project=project, freelancer=freelancer["id"],
                          content=spec["proposal"])
        change(freelancer, "proposal-decision", id=proposal, decision="ACCEPT")
        terms = dict(id=project, scope=spec["scope"], outcome=spec["outcome"],
                     criteria=spec["criteria"], start=start, due=due, budget=spec["budget"])
        change(client, "terms", **terms)
        if spec["stage"] == "NEGOTIATING":
            change(freelancer, "terms", baseVersion=1, reason=spec["changeReason"], **{**terms, "scope": spec["scopeChange"]})
            change(client, "terms-decision", id=project, version=2, decision="CONSENT")
            continue

        for user in (client, freelancer):
            change(user, "terms-decision", id=project, version=1, decision="CONSENT")
        for role, kind, body in spec.get("progress", []):
            change(by_role[role], "progress", id=project, kind=kind, body=body)
        deliveries = spec.get("deliveries", [])
        for index, delivery in enumerate(deliveries):
            change(freelancer, "deliverable", id=project, baseVersion=index, description=delivery["summary"],
                   files=[text_attachment(delivery["name"], delivery["body"])])
            if index == 0 and spec.get("feedback"):
                change(client, "review", id=project, version=1, decision="REVISE", **spec["feedback"])
        if spec["stage"] == "COMPLETED":
            change(client, "review", id=project, version=len(deliveries), decision="APPROVE", confirm=True)
        if item["status"] != spec["stage"]:
            raise ValueError(f"Unexpected fixture status for {project}: {item['status']}")
    if passwords is None:
        del state["users"], state["profiles"]
    return {key: values for key, values in state.items() if values}, files


def apply_sqlite(path, seed, files):
    with Repository(path).transaction() as (state, attachments):
        if BATCH_PROJECT in state["projects"]:
            return "already_seeded"
        if "users" not in seed:
            for ident, (_, _, role) in DEMO_USERS.items():
                user = state["users"].get(ident, {})
                if user.get("role") != role or user.get("status") != "ACTIVE":
                    raise ValueError("Reusing demo accounts requires two active accounts with the expected roles.")
            if "showcase-freelancer" not in state["profiles"]:
                raise ValueError("Reusing demo accounts requires the freelancer profile.")
        emails = {user.get("email") for user in state["users"].values()}
        if emails.intersection(user["email"] for user in seed.get("users", {}).values()):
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
      AND (
          demo.state -> 'users' IS NOT NULL OR (
              w.state::jsonb #> '{{users,showcase-client}}' @> '{{"role":"CLIENT","status":"ACTIVE"}}'::jsonb
              AND w.state::jsonb #> '{{users,showcase-freelancer}}' @> '{{"role":"FREELANCER","status":"ACTIVE"}}'::jsonb
              AND (w.state::jsonb -> 'profiles') ? 'showcase-freelancer'
          )
      )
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
        AND (state::jsonb -> 'projects') ? '{BATCH_PROJECT}'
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
    parser.add_argument("--reuse-accounts", action="store_true", help="Keep existing active demo accounts and append the new scenarios.")
    args = parser.parse_args()
    dsn = os.environ.get("DATABASE_URL")
    if args.postgres and not dsn:
        parser.error("Set DATABASE_URL before using --postgres.")

    passwords = None
    if not args.reuse_accounts:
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
