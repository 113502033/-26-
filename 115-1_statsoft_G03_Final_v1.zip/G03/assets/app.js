// G03 NCCU TaxiShare — lightweight static interactions (offline, no backend, no personal data)

document.addEventListener("DOMContentLoaded", () => {
  // Mobile navigation toggle
  const navToggle = document.getElementById("nav-toggle");
  const navList = document.getElementById("nav-list");
  if (navToggle && navList) {
    navToggle.addEventListener("click", () => {
      const open = navList.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.textContent = open ? "✕ 關閉" : "☰ 選單";
    });
    navList.querySelectorAll("a").forEach((a) => {
      a.addEventListener("click", () => {
        navList.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
        navToggle.textContent = "☰ 選單";
      });
    });
  }

  // Highlight active nav item on scroll
  const sections = Array.from(document.querySelectorAll("section[id]"));
  const navLinks = Array.from(document.querySelectorAll(".nav-list a"));
  if ("IntersectionObserver" in window && sections.length && navLinks.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const id = entry.target.getAttribute("id");
            navLinks.forEach((link) => {
              link.classList.toggle("active", link.getAttribute("href") === `#${id}`);
            });
          }
        });
      },
      { rootMargin: "-35% 0px -55% 0px" }
    );
    sections.forEach((sec) => observer.observe(sec));
  }

  // FAQ accordion
  document.querySelectorAll(".faq-q").forEach((btn) => {
    btn.addEventListener("click", () => {
      const expanded = btn.getAttribute("aria-expanded") === "true";
      const panel = document.getElementById(btn.getAttribute("aria-controls"));
      const sign = btn.querySelector(".faq-sign");
      btn.setAttribute("aria-expanded", String(!expanded));
      if (sign) sign.textContent = expanded ? "＋" : "－";
      if (panel) panel.hidden = expanded;
    });
  });

  // Demo Fare Split Calculator
  // 註：以下路線車資為「示意車資，非真實跳表費率」；400 元為報告範例數值，350／150 元為原型示意數值。
  // 規則與 skills/web-prototype-qa-auditor/SKILL.md 一致：唯讀系統總車資、ROUND_HALF_UP 至小數第 2 位。
  const DEMO_FARES = {
    "政大校門口|台北車站": 400, // 示意車資（報告第六節範例，非真實跳表費率）
    "動物園站|台北車站": 350,   // 示意車資（非真實跳表費率）
    "政大校門口|動物園站": 150, // 示意車資（非真實跳表費率）
  };

  const formEl = document.getElementById("fare-form");
  const originEl = document.getElementById("calc-origin");
  const destEl = document.getElementById("calc-dest");
  const paxEl = document.getElementById("calc-pax");
  const totalEl = document.getElementById("calc-total");
  const errEl = document.getElementById("calc-error");
  const perEl = document.getElementById("res-per-person");
  const saveEl = document.getElementById("res-save");
  const pctEl = document.getElementById("res-pct");
  const minusBtn = document.getElementById("pax-minus");
  const plusBtn = document.getElementById("pax-plus");

  // ROUND_HALF_UP to 2 decimal places for non-negative numbers
  function roundHalfUp2(val) {
    return Math.floor(val * 100 + 0.5 + 1e-12) / 100;
  }

  function format2(val) {
    return val.toFixed(2);
  }

  function lookupDemoFare(a, b) {
    return DEMO_FARES[`${a}|${b}`] ?? DEMO_FARES[`${b}|${a}`] ?? null;
  }

  function resetOutputs(msg) {
    perEl.textContent = "—";
    saveEl.textContent = "—";
    pctEl.textContent = "—";
    errEl.textContent = msg;
  }

  function syncStepperButtons(pax) {
    if (minusBtn) minusBtn.disabled = Number.isInteger(pax) && pax <= 1;
    if (plusBtn) plusBtn.disabled = Number.isInteger(pax) && pax >= 4;
  }

  function calculate() {
    if (!originEl || !destEl || !paxEl) return;
    const o = originEl.value;
    const d = destEl.value;
    const rawPax = paxEl.value.trim();
    const pax = Number(rawPax);

    errEl.textContent = "";
    syncStepperButtons(pax);

    if (o === d) {
      totalEl.value = "—";
      resetOutputs("✕ 出發地與目的地不可相同，請重新選擇。");
      return;
    }

    const total = lookupDemoFare(o, d);
    if (total === null) {
      totalEl.value = "—";
      resetOutputs("✕ 查無此路線的示意車資設定。");
      return;
    }
    totalEl.value = `NT$ ${format2(total)}`;

    if (!rawPax || !Number.isInteger(pax) || pax < 1 || pax > 4) {
      resetOutputs("✕ 乘客人數請輸入 1 至 4 之整數（不接受小數或超限值）。");
      return;
    }

    const perPerson = roundHalfUp2(total / pax);
    const saving = roundHalfUp2(total - perPerson);
    const savingPct = roundHalfUp2((saving / total) * 100);

    perEl.textContent = `NT$ ${format2(perPerson)}`;
    saveEl.textContent = `NT$ ${format2(saving)}`;
    pctEl.textContent = `${format2(savingPct)}%`;
  }

  if (minusBtn && paxEl) {
    minusBtn.addEventListener("click", () => {
      const cur = parseInt(paxEl.value, 10);
      paxEl.value = String(Number.isNaN(cur) ? 1 : Math.max(1, cur - 1));
      calculate();
    });
  }
  if (plusBtn && paxEl) {
    plusBtn.addEventListener("click", () => {
      const cur = parseInt(paxEl.value, 10);
      paxEl.value = String(Number.isNaN(cur) ? 4 : Math.min(4, cur + 1));
      calculate();
    });
  }
  if (formEl) {
    formEl.addEventListener("submit", (e) => {
      e.preventDefault();
      calculate();
    });
    [originEl, destEl, paxEl].forEach((el) => {
      if (el) el.addEventListener("input", calculate);
      if (el) el.addEventListener("change", calculate);
    });
    calculate();
  }
});
