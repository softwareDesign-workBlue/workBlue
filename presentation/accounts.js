import {avatar,badge,button,empty,fileLinks,h,icon,navButton,panel,stamp,tags,title} from "./ui.js";

export function profileView(data, person) {
  const own = data.user?.id === person.id;
  const actions = own ? button("프로필 편집","profile") : data.user?.role === "CLIENT" ? button("협업 제안","invite:" + person.id) : "";
  const cases = person.portfolios.map((item) => `<article class="list-row"><div><h3>${h(item.title)}</h3><p class="pre">${h(item.description)}</p>${fileLinks(item)}</div>
    ${own ? `<div class="actions">${button("편집","portfolio:"+item.id,"outline")}${button("삭제","delete-portfolio:"+item.id,"danger-quiet")}</div>` : ""}</article>`).join("");
  return `${navButton("프리랜서 목록","people","quiet")}${title(person.name,person.title,actions)}
    <div class="split"><section class="panel padded"><h2>전문 분야와 경험</h2>${tags(person.specialties)}<p class="pre">${h(person.experience)}</p>${!own && data.user && data.user.role !== "ADMIN" ? button("신고","report:user:"+person.id,"quiet","flag") : ""}</section>
    ${panel("포트폴리오",cases || empty("등록된 작업 사례가 없습니다."),own ? button("사례 추가","portfolio","outline","plus") : "")}</div>`;
}

export function community(data, mode = "all") {
  const author = data.user && data.user.role !== "ADMIN";
  const items = data.posts.filter(post=>mode === "mine" ? post.owner === data.user?.id : post.public)
    .sort((a,b)=>b.created-a.created);
  return `${title("커뮤니티","협업 경험과 작업 이야기를 공유하세요.", author ? button("게시물 작성","new-post","primary","plus") : "")}
    ${author ? `<nav class="tabs"><a href="#/community" class="${mode === "all" ? "active" : ""}">공개 게시물</a><a href="#/community/mine" class="${mode === "mine" ? "active" : ""}">내 게시물</a></nav>` : ""}
    ${items.length ? `<section class="panel">${items.map(post=> `<a class="list-row clickable" href="#/community/${h(post.id)}"><div class="row-leading">${avatar(post.name)}<div><h3>${h(post.title)}</h3><p>${h(post.name)} · ${stamp(post.created)}</p></div></div><div class="row-end">${!post.public ? '<span class="badge neutral">비공개</span>' : ""}${icon("chevron")}</div></a>`).join("")}</section>` : empty("게시물이 없습니다.")}`;
}

export function postView(data, post) {
  const own = post.owner === data.user?.id;
  return `${navButton("커뮤니티",own && !post.public ? "community/mine" : "community","quiet")}
    ${title(post.title,post.name+" · "+stamp(post.created),own ? button("편집","edit-post","outline") : "")}
    <article class="panel padded"><p class="pre">${h(post.body)}</p>
    ${post.updated ? `<small class="muted">수정 ${stamp(post.updated)}</small>` : ""}</article>
    <div class="actions spaced">${own ? button("게시물 삭제","delete-post","danger-quiet") :
        data.user && data.user.role !== "ADMIN" ? button("신고","report:post:"+post.id,"quiet","flag") : ""}</div>`;
}

export function settings(data) {
  const user = data.user;
  const current = data.profiles.find(profile=>profile.id === user.id);
  return `${title("계정 설정","내 계정과 공개 정보를 관리하세요.")}
    <div class="split"><div class="stack"><section class="panel padded"><div class="row-leading">${avatar(user.name)}<div><h2>${h(user.name)}</h2><p>${h(user.email)}</p></div>${badge(user.role)}</div></section>
    ${user.role === "FREELANCER" ? panel("프리랜서 프로필",`<div class="panel-body"><p>${current ? (current.public ? "공개 설정됨" : "비공개 설정됨") : "전문 분야와 경험을 등록하세요."}</p></div>`,
      current ? navButton("내 프로필","people/"+user.id,"outline") : button("프로필 등록","profile","primary")) : ""}</div>
    <aside class="stack">${user.role !== "ADMIN" ? panel("계정 관리",`<div class="panel-body stack"><p>진행 중인 협업이 있으면 계정을 변경하기 전에 협업을 완료하거나 종료해야 합니다.</p><div class="actions">${button("비활성화","deactivate","outline")}${button("회원 탈퇴","delete-account","danger-quiet")}</div></div>`) : ""}
    ${panel("로그인",`<div class="panel-body">${button("로그아웃","logout","outline")}</div>`)}</aside></div>`;
}
