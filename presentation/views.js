import {avatar,button,h,icon,label} from "./ui.js";

export const menu = {
  explore:["projects","프로젝트 탐색"], people:["people","프리랜서 찾기"], community:["chat","커뮤니티"],
  mine:["folder","내 프로젝트"], proposals:["inbox","제안함"], alerts:["bell","알림"],
  settings:["settings","계정 설정"], reports:["flag","내 신고"], admin:["shield","운영 관리"]
};
const memberPages = ["explore","people","community"];

export function shell(data, route, content) {
  const user = data.user;
  const page = route[0] === "project" ? (route[2] ? "mine" : "explore") : route[0];
  const unread = user ? data.alerts.filter((item) => !item.read).length : 0;
  const home = user ? "explore" : "community";
  const nav = ([key, count]) => `<a class="nav-item ${key === page ? "active" : ""}" href="#/${key}" ${key === page ? 'aria-current="page"' : ''}>${icon(menu[key][0])}<span>${menu[key][1]}</span>${count ? `<b>${count}</b>` : ""}</a>`;
  const workspace = user?.role === "ADMIN" ? [["admin"],["alerts",unread],["settings"]] : [["mine"],["proposals"],["alerts",unread],["reports"],["settings"]];
  return `<div class="layout"><aside class="sidebar" aria-label="주 메뉴">
      <a class="brand" href="#/${home}"><img src="/favicon.svg" alt=""><span>워크블루<span class="brand-dot">.</span><small>프로젝트 협업 플랫폼</small></span></a>
      <nav><div class="nav-label">탐색</div>${(user ? memberPages : ["community"]).map((key)=>nav([key])).join("")}
      ${user ? `<div class="nav-label workspace-label">작업공간</div>${workspace.map(nav).join("")}` : ""}</nav>
      <div class="side-footer">${user ? `<div class="side-account">${avatar(user.name)}<div><strong>${h(user.name)}</strong><small>${label(user.role)}</small></div></div>${button("로그아웃","logout","quiet")}` :
      data.demoLogin ? `<div class="side-sample"><span class="sample-icon">${icon("user")}</span><div><strong>데모 계정</strong><p>역할별 기능을 체험하세요.</p></div>${button("데모로 로그인","demo","outline")}</div>` : ""}</div>
    </aside><button type="button" class="mobile-scrim" data-action="menu" aria-label="메뉴 닫기"></button>
    <div class="main"><header class="top"><div class="top-inner">
      <div class="top-path"><button type="button" class="icon-btn menu-toggle" data-action="menu" aria-label="메뉴" aria-expanded="false">${icon("menu")}</button><a href="#/${home}">홈</a>${icon("chevron")}<strong>${menu[page]?.[1] || "프로젝트 상세"}</strong></div>
      <div class="top-actions">${user ? `<a class="icon-btn" href="#/alerts" aria-label="알림 ${unread}개">${icon("bell")}${unread ? '<i class="unread-dot"></i>' : ""}</a><a class="top-user" href="#/settings">${avatar(user.name)}<span>${h(user.name)}</span></a>` :
       `${button("로그인","login","quiet")}${button("회원가입","signup")}`}</div>
    </div></header><main class="content" id="content" tabindex="-1">${content}</main>
    <footer class="footer"><span>워크블루</span><span>프리랜서 프로젝트 협업 및 커뮤니티 플랫폼</span></footer></div></div>`;
}
