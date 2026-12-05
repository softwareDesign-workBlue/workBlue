import {badge,button,category,empty,formatDate,h,namesFor,navButton,tags,title,won} from "./ui.js";
import {progress,terms} from "./collaboration.js";
import {deliveries} from "./deliverables.js";

function facts(project, names, partner, isPrivate) {
  return `<dl class="facts"><dt>의뢰자</dt><dd>${namesFor(names,project.owner)}</dd>${isPrivate && partner ? `<dt>프리랜서</dt><dd>${namesFor(names,partner)}</dd>` : ""}
    <dt>분야</dt><dd>${h((project.categories || [project.category]).join(" · "))}</dd><dt>예산</dt><dd>${won(project.budget)}</dd>
    <dt>시작일</dt><dd>${formatDate(project.start)}</dd><dt>제출 기한</dt><dd>${formatDate(project.due)}</dd></dl>`;
}

export function projectView(data, detail, tab = "overview") {
  const {project: p, names, partner} = detail;
  const user = data.user;
  const own = p.owner === user?.id;
  const isPrivate = detail.private;
  const base = "project/"+p.id;
  const nextAction = ({
    NEGOTIATING: "최신 조건을 확인하고 각자 동의하면 협업이 시작됩니다.",
    IN_PROGRESS: "합의한 작업을 진행하고 결과물을 제출하세요.",
    REVIEW: "최신 결과물을 검토하고 수정 요청 또는 완료를 선택하세요.",
    REVISION: "수정 요청을 확인하고 새 버전으로 제출하세요.",
    ON_HOLD: "운영 보류 상태입니다. 기존 기록을 조회할 수 있습니다.",
    COMPLETED: "결과물 승인과 프로젝트 완료가 기록되었습니다."
  })[p.status];
  const exploreBack = isPrivate && user ? "mine" : "explore";
  const isAlreadyProposed = data.proposals.some(item => item.project === p.id && ["PENDING","NEGOTIATING"].includes(item.status));
  const actions = (own && p.status === "OPEN" ? button("공고 편집","edit-project","outline") : "") +
    (p.status === "OPEN" && !own && !isAlreadyProposed ?
      user?.role === "FREELANCER" ? button("참여 제안","apply") : !user ? button("로그인하고 참여 제안","login") : "" : "");
  const tabs = [["overview","개요"],["terms","협업 조건"],["progress","진행 기록"],["deliverables","결과물"]];
  return `${navButton(isPrivate && user ? "내 프로젝트" : "프로젝트 탐색",exploreBack,"quiet")}
    <section class="detail-header"><div class="card-top">${category(p.category)}${badge(p.status)}</div>${title(p.title,nextAction || "",actions)}</section>
    ${isPrivate ? `<nav class="tabs" aria-label="프로젝트 작업공간">${tabs.map(([id, text])=> `<a class="${id === tab ? "active" : ""}" href="#/${h(base+"/"+id)}" ${id === tab ? 'aria-current="page"' : ""}>${text}</a>`).join("")}</nav>` : ""}
    ${!isPrivate || tab === "overview" ? overview(data, detail, own) : tab === "terms" ? terms(detail, user) :
      tab === "progress" ? progress(detail, user) : tab === "deliverables" ? deliveries(detail, user, data.serverTime) :
      empty("요청한 작업공간 탭을 찾을 수 없습니다.")}`;
}

function overview(data, context, own) {
  const {project: p,names,partner} = context;
  const agreed = p.terms?.find(item => item.version === p.agreed);
  const summary = agreed ? {...p, ...agreed} : p;
  const canReport = data.user && !own && data.user.role !== "ADMIN";
  const affected = p.status === "ON_HOLD" && p.history?.findLast(row=>row.status === "ON_HOLD");
  return `<div class="split"><div class="stack"><section class="panel padded"><h2>작업 내용</h2><p class="pre">${h(agreed?.scope || p.description)}</p>${tags(p.skills)}</section>
    <section class="panel padded"><h2>기대 결과</h2><p class="pre">${h(summary.outcome)}</p>${agreed ? `<h3>제출 기준</h3><p class="pre">${h(agreed.criteria)}</p>` : ""}</section>
    ${affected ? `<p class="notice">보류 사유 · ${h(affected.reason)}</p>` : ""}
    ${context.private && own && ["OPEN","NEGOTIATING"].includes(p.status) ? button("프로젝트 취소","cancel-project","danger-quiet") : ""}
    ${canReport ? `<div class="actions">${button("프로젝트 신고","report:project:"+p.id,"quiet","flag")}${button("의뢰자 신고","report:user:"+p.owner,"quiet","flag")}</div>` : ""}</div>
    <aside><section class="panel padded"><h2>프로젝트 정보</h2>${facts(summary,names,partner,context.private)}</section></aside></div>`;
}
