import { avatar, badge, button, category, dateShort, empty, h, icon, navButton, stamp, tags, title, won } from "./ui.js";

const categoryIcons = { "개발": "code", "디자인": "design", "기획": "grid", "콘텐츠": "write", "번역": "translate", "데이터": "data" };

export function projectCard(item, workspace = false) {
  const route = `project/${item.id}${workspace ? "/overview" : ""}`;
  return `<article class="project-card"><div class="card-top">${category(item.category)}${badge(item.status)}</div>
  <span class="card-category">${h((item.categories || [item.category]).join(" · "))}</span>
  <h3><a class="card-link" href="#/${h(route)}">${h(item.title)}</a></h3>
  <p class="clamp">${h(item.description)}</p>${tags(item.skills)}
  <footer class="card-foot"><span>${icon("won")}<strong>${won(item.budget)}</strong></span><span>${icon("calendar")}${dateShort(item.due)} 마감</span></footer></article>`;
}

export function explore(data, filters) {
  const create = data.user?.role === "CLIENT" ? button("프로젝트 등록", "create-project", "primary", "plus") : "";
  const heroAction = data.user?.role === "CLIENT" ? button("프로젝트 등록", "create-project", "hero-btn", "plus") :
    data.user ? (data.user.role === "ADMIN" ? navButton("운영 관리", "admin", "hero-btn", "shield") :
      navButton("내 프로젝트", "mine", "hero-btn", "folder")) : button("프로젝트 등록", "guest-project", "hero-btn", "plus");
  return `<section class="hero">
    <div class="hero-copy"><span class="hero-kicker">${icon("projects")} 프로젝트 마켓</span>
    <h1>프로젝트 탐색</h1><p>프로젝트를 찾고, 함께 일할 파트너를 만나세요.</p>
    <div class="hero-actions">${heroAction}${navButton("프리랜서 찾기", "people", "hero-link")}</div></div>
    <div class="hero-art" aria-hidden="true"><div class="orbit orbit-one"></div><div class="orbit orbit-two"></div><div class="orbit orbit-three"></div>
      <div class="hero-tile hero-tile-back"><span>${icon("people")}</span><b>협업 조건</b><i></i><i></i></div>
      <div class="hero-tile hero-tile-front"><span>${icon("projects")}</span><b>프로젝트</b><i></i><i></i></div>
      <span class="art-check">${icon("check")}</span>
    </div></section>
    <section class="catalog" aria-labelledby="catalog-title"><div class="section-heading"><div><h2 id="catalog-title">모집 중인 프로젝트</h2><p>분야와 작업 조건에 맞는 공고를 확인하세요.</p></div>${create}</div>
      <div class="search-control">${icon("search")}<input type="search" id="project-search" placeholder="프로젝트명, 업무, 기술을 검색해 보세요" aria-label="프로젝트 검색" value="${h(filters.query)}"></div>
      <div class="chips" aria-label="분야 선택">${["전체", ...data.categories].map((value) => `<button type="button" class="chip ${filters.category === value ? "selected" : ""}" data-action="filter:${h(value)}" aria-pressed="${filters.category === value}">${icon(categoryIcons[value] || "grid")}${h(value)}</button>`).join("")}</div>
      <div class="listbar"><span id="result-count" aria-live="polite"></span><label class="sort"><span class="sr-only">정렬</span><select id="project-sort"><option value="latest" ${filters.sort === "latest" ? "selected" : ""}>최신 등록순</option><option value="due" ${filters.sort === "due" ? "selected" : ""}>마감 임박순</option><option value="budget" ${filters.sort === "budget" ? "selected" : ""}>높은 예산순</option></select></label></div>
      <div id="project-results"></div>
    </section>`;
}

export function projectResults(data, filters) {
  const query = filters.query.trim().toLowerCase();
  return data.projects.filter((p) => (filters.category === "전체" || (p.categories || [p.category]).includes(filters.category))
    && [p.title, p.description, p.outcome, ...p.skills, ...(p.categories || [p.category])].join(" ").toLowerCase().includes(query))
    .sort((a, b) => filters.sort === "budget" ? (b.budget ?? -1) - (a.budget ?? -1) :
      filters.sort === "due" ? a.due.localeCompare(b.due) : b.created - a.created);
}

export function people(data, query) {
  return `${title("프리랜서 찾기", "전문 분야와 공개 포트폴리오를 살펴보세요.", data.user?.role === "FREELANCER" ? button("내 프로필 편집", "profile") : "")}
    <div class="search-control">${icon("search")}<input type="search" id="people-search" aria-label="프리랜서 검색" placeholder="이름, 분야, 경험으로 검색" value="${h(query)}"></div>
    <div id="people-results" class="catalog"></div>`;
}

export function peopleResults(data, query) {
  const items = data.profiles.filter((p) => [p.name, p.title, p.experience, ...p.specialties].join(" ").toLowerCase().includes(query.trim().toLowerCase()));
  return items.length ? `<div class="card-grid">${items.map((p) => `<article class="project-card people-card"><div class="card-top">${avatar(p.name)}${!p.public ? '<span class="badge neutral">비공개</span>' : ""}</div>
    <h3><a class="card-link" href="#/people/${h(p.id)}">${h(p.name)}</a></h3><strong>${h(p.title)}</strong><p class="clamp">${h(p.experience)}</p>${tags(p.specialties)}
    <footer class="card-foot"><span>${icon("file")}포트폴리오 ${p.portfolios.length}개</span><span>${icon("chevron")}</span></footer></article>`).join("")}</div>` : empty("검색 결과가 없습니다.", "이름이나 전문 분야를 변경해 보세요.");
}

export function myProjects(data) {
  const items = [...data.mine].sort((a, b) => b.updated - a.updated);
  return `${title("내 프로젝트", "등록하거나 제안에 참여한 프로젝트를 확인하세요.", data.user.role === "CLIENT" ? button("프로젝트 등록", "create-project", "primary", "plus") : "")}
    ${items.length ? `<div class="card-grid">${items.map((p) => projectCard(p, true)).join("")}</div>` :
      empty("참여한 프로젝트가 없습니다.", "모집 중인 프로젝트를 확인하고 참여를 제안할 수 있어요.", navButton("프로젝트 탐색", "explore", "outline"))}`;
}

export function proposalList(data, mode) {
  const received = mode !== "sent";
  const current = data.proposals.filter(p => (received ? p.receiver : p.sender) === data.user.id).sort((a, b) => b.created - a.created);
  return `${title("제안함", "보낸 제안과 받은 제안의 진행 상태를 확인하세요.")}
    <div class="tabs"><a href="#/proposals" class="${received ? "active" : ""}">받은 제안</a><a href="#/proposals/sent" class="${received ? "" : "active"}">보낸 제안</a></div>
    ${current.length ? `<section class="panel">${current.map((item) => `<a class="list-row clickable" href="#/proposals/${h(item.id)}"><div class="row-leading">${icon("inbox")}<div><h3>${h(item.projectTitle)}</h3><p>${h(received ? item.senderName : item.receiverName)} · ${item.direction === "CLIENT_TO_FREELANCER" ? "협업 제안" : "참여 제안"}</p></div></div><div class="row-end">${badge(item.status)}${icon("chevron")}</div></a>`).join("")}</section>` :
      empty(received ? "받은 제안이 없습니다." : "보낸 제안이 없습니다.", "제안이 도착하거나 전송되면 이곳에 표시됩니다.")}`;
}

export function proposalView(data, item) {
  const receiver = item.receiver === data.user.id;
  const pending = item.status === "PENDING";
  const actions = pending ? (receiver ? button("수락하고 조율 시작", "proposal-accept") + button("거절", "proposal-reject", "outline") : button("제안 철회", "proposal-withdraw", "danger-quiet")) : "";
  const canOpen = ["NEGOTIATING", "CONFIRMED"].includes(item.status);
  return `${navButton("제안함", receiver ? "proposals" : "proposals/sent", "quiet")}${title(item.projectTitle, item.direction === "CLIENT_TO_FREELANCER" ? "의뢰자가 보낸 협업 제안" : "프리랜서가 보낸 참여 제안", badge(item.status))}
    <div class="split"><section class="panel padded"><h2>제안 내용</h2><p class="pre">${h(item.content)}</p>${item.closeReason ? `<p class="notice">${h(item.closeReason)}</p>` : ""}
    <div class="actions spaced">${actions}${canOpen ? navButton("협업 조건 보기", "project/" + item.project + "/terms", "primary") : ""}</div>
    ${pending && receiver ? '<p class="muted">수락하면 작업 조건 조율이 시작됩니다. 양측이 같은 최신 조건에 동의하면 협업이 확정됩니다.</p>' : ""}</section>
    <aside class="panel padded"><h2>제안 정보</h2><dl class="facts"><dt>발신자</dt><dd>${h(item.senderName)}</dd><dt>수신자</dt><dd>${h(item.receiverName)}</dd><dt>응답 기한</dt><dd>${stamp(item.expires)}</dd><dt>최초 열람</dt><dd>${stamp(item.seenAt)}</dd></dl></aside></div>`;
}
