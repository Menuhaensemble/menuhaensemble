/* 모든 페이지 공통: 상단 메뉴, 맺음(푸터), 언어 전환, 작은 도우미 함수.
   메뉴 항목을 바꾸려면 NAV 만 고치면 됩니다. data.js 다음에 불러옵니다. */
const NAV = [
  ["about.html",    "소개",      "About"],
  ["artists.html",  "연주자",    "Artists"],
  ["schedule.html", "사역 일정", "Schedule"],
  ["media.html",    "영상",      "Media"],
  ["prayer.html",   "기도 · 후원", "Pray & Give"],
];
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const bi = (ko, en) => `<span data-ko>${ko}</span><span data-en>${en}</span>`;   // 한/영 같이 넣기
const MON_EN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const DOW_KO = { Sun: "일", Mon: "월", Tue: "화", Wed: "수", Thu: "목", Fri: "금", Sat: "토" };
const TODAY = new Date(new Date().toDateString());
const isPast = row => new Date((row[4] || row[0]) + "T23:59:59") < TODAY;

(() => {
  const R = document.body.dataset.root || "";   // 하위 폴더 페이지는 <body data-root="../">
  const here = document.body.dataset.page || location.pathname.split("/").pop() || "index.html";
  const mark = `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="mark" viewBox="0 0 24 34"><circle cx="11" cy="10" r="8" fill="currentColor"/><path d="M18.4 12.6C17.6 21 13.4 27.4 6 31.4" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/></symbol></svg>`;
  const links = NAV.map(([h, ko, en]) => `<li><a href="${R}${h}"${here === h || (h === "artists.html" && here === "artist.html") ? ' aria-current="page"' : ""}>${bi(ko, en)}</a></li>`).join("");
  document.body.insertAdjacentHTML("afterbegin", `${mark}
  <nav id="nav">
    <a class="logo" href="${R}index.html" aria-label="Ensemble Menuha"><svg><use href="#mark"/></svg><b><small>Ensemble</small>Menuha</b></a>
    <ul id="menu">${links}
      <li><button class="lang" id="lang" type="button" aria-label="Switch language">EN</button></li>
      <li><a class="nav-cta" href="${R}invite.html">${bi("초청하기", "Invite")}</a></li>
    </ul>
    <button class="burger" id="burger" type="button" aria-label="메뉴" aria-expanded="false"><span></span><span></span></button>
  </nav>`);

  document.body.insertAdjacentHTML("beforeend", `
  <footer>
    <div class="wrap">
      <blockquote>“The Lord is my shepherd, I lack nothing. He makes me lie down in green pastures, he leads me beside quiet waters.”
        <small data-ko>시편 23:1–2 — 여호와는 나의 목자시니 내게 부족함이 없으리로다 그가 나를 푸른 풀밭에 누이시며 쉴 만한 물 가로 인도하시는도다</small>
        <small data-en>Psalm 23:1–2</small></blockquote>
      <div class="fcols">
        <div><h4>Korea</h4><p>${bi(SITE.officeKR.ko, SITE.officeKR.en)}<br><a href="tel:${SITE.phoneKR.replace(/-/g, "")}">${SITE.phoneKR}</a></p></div>
        <div><h4>New York</h4><p>${SITE.officeNY.en}<br><a href="tel:${SITE.phoneUS.replace(/-/g, "")}">${SITE.phoneUS}</a></p></div>
        <div><h4>Contact</h4><p><a href="mailto:${SITE.email}">${SITE.email}</a><br><a href="${SITE.youtube}">YouTube</a><br><a href="${SITE.instagram}">Instagram @menuha_ensemble_official</a></p></div>
      </div>
      <div class="bottom">
        <a class="logo" href="${R}index.html"><svg><use href="#mark"/></svg><b><small>Ensemble</small>Menuha</b></a>
        <span>Classical Music Missionary · Seoul · New York · © 2026 Ensemble Menuha</span>
      </div>
    </div>
  </footer>`);

  const nav = document.getElementById("nav");
  const f = () => nav.classList.toggle("solid", window.scrollY > 20 || document.body.dataset.solid !== undefined);
  window.addEventListener("scroll", f, { passive: true }); f();

  const burger = document.getElementById("burger");
  burger.addEventListener("click", () => { const o = nav.classList.toggle("open"); burger.setAttribute("aria-expanded", o); });

  const root = document.documentElement, btn = document.getElementById("lang");
  const set = l => { root.lang = l; btn.textContent = l === "ko" ? "EN" : "한국어"; try { localStorage.setItem("lang", l); } catch (e) {} document.dispatchEvent(new Event("langchange")); };
  let saved = null; try { saved = localStorage.getItem("lang"); } catch (e) {}
  set(saved === "en" ? "en" : "ko");
  btn.addEventListener("click", () => set(root.lang === "ko" ? "en" : "ko"));
})();

/* 일정 한 줄 그리기 (홈과 일정 페이지에서 같이 씀) */
function eventRow(r) {
  const [d, dow, place, region, end, link, ko] = r, dt = new Date(d + "T12:00:00");
  const m = dt.getMonth(), day = dt.getDate();
  const endTxt = end ? `–${new Date(end + "T12:00:00").getDate()}` : "";
  const us = region === "us";
  return `<li data-city="${region}"${isPast(r) ? ' class="past"' : ""}>
    <span class="d">${m + 1}.${String(day).padStart(2, "0")}${endTxt}<small>${bi(`${dt.getFullYear()} · ${DOW_KO[dow]}요일`, `${dow}, ${MON_EN[m]} ${day}`)}</small></span>
    <span class="chip${us ? " ny" : ""}">${us ? bi("미국", "USA") : bi("한국", "KOREA")}</span>
    <div><h3>${ko ? `${esc(ko)}<small class="sub">${esc(place)}</small>` : esc(place)}</h3>${isPast(r) ? `<p>${bi("지난 사역", "Completed")}</p>` : ""}</div>
    ${link ? `<a class="go" href="${esc(link)}">${bi("자세히", "Details")} →</a>` : "<span></span>"}
  </li>`;
}
