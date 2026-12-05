import {badge,button,empty,fileLinks,formatDate,h,icon,label,namesFor,panel,stamp,title} from "./ui.js";

export function deliveries({project: p,names}, user, now) {
  const latest = p.deliveries.at(-1);
  const canSubmit = user.role === "FREELANCER" && ["IN_PROGRESS","REVISION"].includes(p.status);
  const canReview = user.role === "CLIENT" && p.status === "REVIEW";
  const agreed = p.terms.find((item)=>item.version === p.agreed);
  const currentDate = new Date((now+32400)*1000).toISOString().slice(0,10);
  const pastDue = canSubmit && agreed && currentDate > agreed.due;
  const delayed = (p.status === "REVIEW" && now >= (latest?.time ?? now)+259200) ||
    (p.status === "REVISION" && now >= (latest?.feedback?.time ?? now)+259200);
  return `<div class="split">${panel("결과물 제출 이력",`<div class="panel-body stack">${delayed ? '<p class="notice">응답 대기가 72시간을 넘었습니다.</p>' : ""}
    ${pastDue ? '<p class="notice">제출 기한이 지났습니다. 지금도 제출할 수 있습니다.</p>' : ""}
    ${p.deliveries.length ? [...p.deliveries].reverse().map(item=> `<article class="version-card"><div class="card-top"><h3>결과물 v${item.version} ${item === latest ? '<span class="badge blue">최신</span>' : ""}</h3>${badge(item.status)}</div>
    <p class="pre">${h(item.description)}</p>${fileLinks(item)}
    <p class="muted">${namesFor(names,item.author)} · ${stamp(item.time)} · 조건 v${item.agreement}${item.revisionOf ? " · v"+item.revisionOf+" 수정본" : ""}${item.late ? " · 기한 이후 제출" : ""}</p>
    ${item.feedback ? `<div class="feedback"><strong>수정 요청</strong><p class="pre">${h(item.feedback.items)}</p><small>${h(item.feedback.reason)} · ${stamp(item.feedback.time)}</small></div>` : ""}
    ${item === latest && canReview ? `<div class="actions">${button("수정 요청","request-revision","outline")}${button("승인 및 완료","approve")}</div>` : ""}</article>`).join("") : empty("제출된 결과물이 없습니다.")}
    </div>`,canSubmit ? button(latest ? "수정본 재제출" : "결과물 제출","deliverable","primary","plus") : "")}
    ${panel("제출 기준",agreed ? `<div class="panel-body"><p class="pre">${h(agreed.criteria)}</p><dl class="facts"><dt>합의 버전</dt><dd>v${agreed.version}</dd><dt>제출 기한</dt><dd>${formatDate(agreed.due)}</dd>${p.completedAt ? `<dt>완료 시각</dt><dd>${stamp(p.completedAt)}</dd>` : ""}</dl></div>` : empty("확정된 합의가 없습니다."))}</div>`;
}

export function reports(data) {
  return `${title("내 신고","접수 번호와 운영팀의 처리 결과를 확인하세요.")}
  ${data.reports.length ? `<section class="panel">${[...data.reports].reverse().map(item=>`<article class="list-row"><div><h3>신고 ${h(item.id.slice(0,8))}</h3><p>${h(item.reason)} · ${stamp(item.created)}</p>${item.result ? `<p>처리 내용 · ${h(item.result)}</p>` : ""}</div>${badge(item.status)}</article>`).join("")}</section>` : empty("접수한 신고가 없습니다.")}`;
}
const typeLabel = {user:"사용자",project:"프로젝트",post:"게시물"};

export function admin(data, page = "projects") {
  const sections = {projects:"프로젝트", users:"사용자", reports:"신고", posts:"게시물", audits:"운영 이력"};
  const rows = {
    projects: data.projects.map(item=>`<tr><td><strong>${h(item.title)}</strong><small>${h(item.id)}</small></td><td>${h(item.owner)} / ${h(item.freelancer || "—")}</td><td>${badge(item.status)}</td><td>${stamp(item.updated)}</td><td>${item.reports}</td></tr>`),
    users: data.users.map(item=>`<tr><td><strong>${h(item.name)}</strong><small>${h(item.id)}</small></td><td>${h(label(item.role))}</td><td>${badge(item.status)}</td><td>${item.projects}</td><td>
       ${item.role !== "ADMIN" && ["ACTIVE","SUSPENDED"].includes(item.status) ? button(item.status === "ACTIVE" ? "이용정지" : "정지 해제", "moderate:"+(item.status === "ACTIVE" ? "SUSPEND" : "LIFT")+":"+item.id,"outline") : "—"}</td></tr>`),
    reports: [...data.reports].reverse().map(item=>`<tr><td><strong>${h(item.id.slice(0,8))}</strong><small>${h(typeLabel[item.type])} · ${h(item.target)}</small></td>
       <td><span class="pre">${h(item.reason)}</span>${fileLinks(item)}${item.result ? `<small>${h(item.result)}</small>` : ""}</td><td>${badge(item.status)}</td><td>${stamp(item.created)}</td><td>
       ${item.status === "RECEIVED" ? button("검토 시작","moderate:INVESTIGATING:"+item.id,"outline") :
        item.status === "INVESTIGATING" ? `<div class="actions">${button("처리 완료","moderate:RESOLVED:"+item.id,"outline")}${button("반려","moderate:DISMISSED:"+item.id,"outline")}</div>` : "—"}</td></tr>`),
    posts: data.posts.map(item=>`<tr><td><strong>${h(item.title)}</strong><small>${h(item.id)}</small></td><td>${h(item.owner)}</td><td>${badge(item.status)}</td>
       <td>${item.public ? "공개" : "비공개"}</td><td>${item.status === "DELETED" ? "—" : `<div class="actions">${button("내용 보기","admin-post:"+item.id,"outline")}${button(item.status === "VISIBLE" ? "숨김" : "복원","moderate:"+(item.status === "VISIBLE" ? "HIDE" : "RESTORE")+":"+item.id,"outline")}</div>`}</td></tr>`),
    audits: [...data.audits].reverse().map(item=>`<tr><td>${h(({SUSPEND:"이용정지",LIFT:"정지 해제",HIDE:"숨김",RESTORE:"복원"})[item.action] || label(item.action))}</td><td>${h(item.actor)}</td><td>${h(item.target)}</td><td class="pre">${h(item.reason)}</td><td>${stamp(item.created)}</td></tr>`)
  };
  const headers = {projects:["프로젝트","참여자 ID","상태","갱신 시각","신고"],users:["사용자","역할","상태","프로젝트","조치"],
    reports:["접수 번호","신고 내용","상태","접수 시각","조치"],posts:["게시물","작성자 ID","상태","공개 범위","조치"],
    audits:["업무","담당자 ID","대상 ID","사유","처리 시각"]};
  const tab = Object.hasOwn(sections,page) ? page : "projects";
  return `${title("운영 관리","사용자, 프로젝트 운영 현황, 신고와 콘텐츠 조치를 확인하세요.")}
    <nav class="tabs" aria-label="운영 메뉴">${Object.entries(sections).map(([id,text])=>`<a href="#/admin/${id}" class="${id===tab?"active":""}">${text}</a>`).join("")}</nav>
    ${rows[tab].length ? `<div class="panel table-wrap"><table><thead><tr>${headers[tab].map(text=>`<th scope="col">${text}</th>`).join("")}</tr></thead><tbody>${rows[tab].join("")}</tbody></table></div>` : empty("등록된 항목이 없습니다.")}`;
}
