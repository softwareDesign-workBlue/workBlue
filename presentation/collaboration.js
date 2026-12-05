import {badge,button,empty,formatDate,h,icon,label,namesFor,panel,stamp,title,won} from "./ui.js";

const active = ["IN_PROGRESS", "REVIEW", "REVISION"];

function termCard(item, isCurrent, names, people) {
  return `<article class="version-card"><div class="card-top"><h3>조건 v${item.version} ${isCurrent ? '<span class="badge blue">적용 중</span>' : ""}</h3>${badge(item.status)}</div>
    <p class="muted">${namesFor(names,item.author)} · ${stamp(item.time)} ${item.status === "PENDING" ? " · 동의 기한 " + stamp(item.expires) : ""}</p>
    <dl class="facts terms-facts"><dt>작업 범위</dt><dd>${h(item.scope)}</dd><dt>기대 결과</dt><dd>${h(item.outcome)}</dd><dt>제출 기준</dt><dd>${h(item.criteria)}</dd>
      <dt>일정</dt><dd>${formatDate(item.start)} – ${formatDate(item.due)}</dd><dt>예산</dt><dd>${won(item.budget)}</dd>
      ${item.reason ? `<dt>작성 사유</dt><dd>${h(item.reason)}</dd>` : ""}</dl>
    ${item.status === "PENDING" ? `<div class="consents">${people.filter(Boolean).map(person=> `<span>${namesFor(names,person)} ${item.consents[person] ? '<b>동의 완료</b>' : '<small>동의 대기</small>'}</span>`).join("")}</div>` : ""}
    ${item.decisions.length ? `<details><summary>결정 이력</summary><ul class="compact">${item.decisions.map(row=> `<li>${namesFor(names,row.actor)} · ${h(label(row.action))} · ${stamp(row.time)}</li>`).join("")}</ul></details>` : ""}</article>`;
}

export function terms({project: p,names,partner}, user) {
  const item = p.terms.at(-1);
  const pending = item?.status === "PENDING" ? item : null;
  const agreed = p.terms.find((term)=>term.version===p.agreed);
  const initial = p.status === "NEGOTIATING";
  const available = initial || active.includes(p.status);
  const people = [p.owner, partner];
  const controls = available && pending
    ? (pending.consents[user.id] ? button("내 동의 철회","term-revoke","outline") : button("최신 조건에 동의","term-consent")) +
    (!initial ? (pending.author === user.id ? button("변경안 철회","term-withdraw","danger-quiet") : button("변경안 거절","term-reject","outline")) : "") : "";
  return `<div class="stack">${p.status === "ON_HOLD" ? '<p class="notice">보류 상태에서는 조건을 변경할 수 없습니다.</p>' : ""}
    ${initial && !pending ? `<p class="notice">첫 조건 등록 기한 · ${stamp(p.negotiationDue)}</p>` : ""}
    ${panel("협업 조건", `<div class="panel-body stack">
      ${pending ? `${termCard(pending,false,names,people)}<div class="actions">${controls}</div>` : ""}
      ${agreed ? termCard(agreed,true,names,people) : ""}
      ${!pending && !agreed ? empty("협업 조건이 아직 없습니다.",initial ? "작업 범위와 결과물의 제출 기준을 작성해 주세요." : "") : ""}</div>`,
      available ? button(initial && !pending ? "조건 작성" : "새 조건 제안","terms-edit","primary","plus") : "")}
    ${p.terms.some(term=>term !== pending && term !== agreed) ? panel("이전 조건 버전",`<div class="panel-body stack">${[...p.terms].reverse().filter(term=>term !== pending && term !== agreed).map(term=>termCard(term,false,names,people)).join("")}</div>`) : ""}
    ${initial ? button("최초 조율 종료","term-end","danger-quiet") : ""}</div>`;
}

export function progress({project: p,names}, user) {
  const pending = p.terminations.at(-1);
  const editable = active.includes(p.status);
  const canEnd = editable ? pending?.status === "PENDING" ?
    pending.author === user.id ? button("종료 요청 철회","end-withdraw","outline") :
    button("종료에 동의","end-accept","danger")+" "+button("거절","end-reject","outline") :
    button("중도 종료 요청","end-request","danger-quiet") : "";
  return `<div class="split"><div class="stack">${panel("작업 진행 기록",p.progress.length ? [...p.progress].reverse().map(item => `<article class="list-row"><div><h3>${h(item.kind)}</h3><p class="pre">${h(item.body)}</p><small>${namesFor(names,item.author)} · ${stamp(item.time)}</small></div></article>`).join("") :
    empty("진행 기록이 아직 없습니다.","진행 상황, 질문과 답변, 참고 정보를 남길 수 있어요."),editable ? button("기록 추가","progress-add","primary","plus") : "")}
    ${panel("중도 종료",`<div class="panel-body stack">${p.terminations.length ? [...p.terminations].reverse().map(item=> `<article class="version-card"><div class="card-top"><h3>${namesFor(names,item.author)}</h3>${badge(item.status)}</div><p class="pre">${h(item.reason)}</p><small>요청 ${stamp(item.time)} · 응답 기한 ${stamp(item.expires)}</small></article>`).join("") : "<p>종료 요청이 없습니다.</p>"}<div class="actions">${canEnd}</div></div>`)}</div>
    ${panel("프로젝트 타임라인",p.history.length ? `<ol class="timeline">${[...p.history].reverse().map(item => `<li><strong>${item.status ? h(label(item.status)) : h(item.action)}</strong><span>${namesFor(names,item.actor)} · ${stamp(item.time)}</span>${item.reason ? `<p>${h(item.reason)}</p>` : ""}</li>`).join("")}</ol>` : empty("기록이 아직 없습니다."))}</div>`;
}

export function alerts(data) {
  const items = [...data.alerts].sort((a,b)=>b.created-a.created);
  return `${title("알림","제안, 협업 및 검토에 관한 업데이트를 확인하세요.",items.some(item=>!item.read) ? button("모두 읽음","read-alerts","outline") : "")}
    ${items.length ? `<section class="panel">${items.map(item=> `<a class="list-row clickable" href="#/${h(item.path)}"><div class="row-leading">${icon("bell")}<div><h3>${h(item.message)}</h3><p>${stamp(item.created)}</p></div></div>${!item.read ? '<span class="badge blue">새 알림</span>' : ""}</a>`).join("")}</section>` : empty("새 소식이 아직 없습니다.")}`;
}
