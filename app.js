/* 약쏘옥 · 탈모약 체크
 * - 모든 기록은 이 브라우저의 localStorage('yak-ssook.v1')에만 저장한다.
 * - 개인정보·실명 없음. 외부 전송 없음.
 */
(() => {
  'use strict';

  const KEY = 'yak-ssook.v1';
  const LOW_STOCK = 7;
  const MAX_STOCK = 9999;
  const MIN_MONTHS_BACK = 24;
  const WEEKDAYS = ['일', '월', '화', '수', '목', '금', '토'];

  const $ = (id) => document.getElementById(id);
  const pad = (n) => String(n).padStart(2, '0');
  const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));

  const el = {
    todayLabel: $('todayLabel'),
    doseCard: $('doseCard'),
    doseStatus: $('doseStatus'),
    doseAction: $('doseAction'),
    takeBtn: $('takeBtn'),
    doseHint: $('doseHint'),
    doseDone: $('doseDone'),
    doneTime: $('doneTime'),
    undoToday: $('undoToday'),
    stockNum: $('stockNum'),
    stockUnit: $('stockUnit'),
    stockBar: $('stockBar'),
    stockFill: $('stockFill'),
    stockMeta: $('stockMeta'),
    stockAlert: $('stockAlert'),
    stockAlertTxt: $('stockAlertTxt'),
    refillBtn: $('refillBtn'),
    rateNum: $('rateNum'),
    rateLabel: $('rateLabel'),
    streakNum: $('streakNum'),
    monthNum: $('monthNum'),
    monthLabel: $('monthLabel'),
    calTitle: $('calTitle'),
    calGrid: $('calGrid'),
    prevMonth: $('prevMonth'),
    nextMonth: $('nextMonth'),
    backupBtn: $('backupBtn'),
    backupLink: $('backupLink'),
    backupWrap: $('backupWrap'),
    backupClose: $('backupClose'),
    backupInfo: $('backupInfo'),
    exportBtn: $('exportBtn'),
    copyBtn: $('copyBtn'),
    fileImportBtn: $('fileImportBtn'),
    importInput: $('importInput'),
    importText: $('importText'),
    pasteBtn: $('pasteBtn'),
    textImportBtn: $('textImportBtn'),
    stockWrap: $('stockWrap'),
    stockTitle: $('stockTitle'),
    stockClose: $('stockClose'),
    stockSave: $('stockSave'),
    stockInput: $('stockInput'),
    stockPreview: $('stockPreview'),
    refillLog: $('refillLog'),
    confirmWrap: $('confirmWrap'),
    confirmTitle: $('confirmTitle'),
    confirmDesc: $('confirmDesc'),
    confirmOk: $('confirmOk'),
    confirmCancel: $('confirmCancel'),
    toast: $('toast'),
    toastText: $('toastText'),
    toastAction: $('toastAction')
  };

  /* ── 날짜 도우미 ───────────────────────── */
  function startOfDay(d) {
    const x = new Date(d.getTime());
    x.setHours(0, 0, 0, 0);
    return x;
  }
  function iso(d) {
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  }
  function parseISO(s) {
    const [y, m, d] = s.split('-').map(Number);
    return new Date(y, m - 1, d);
  }
  function todayISO() { return iso(new Date()); }
  function nowHM() {
    const d = new Date();
    return `${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }
  function fmtDateLong(d) {
    return `${d.getMonth() + 1}월 ${d.getDate()}일 ${WEEKDAYS[d.getDay()]}요일`;
  }
  function fmtMD(value) {
    const d = typeof value === 'string' ? parseISO(value) : value;
    return `${d.getMonth() + 1}월 ${d.getDate()}일`;
  }
  function fmtTime(at) {
    if (!at || !/^\d{2}:\d{2}$/.test(at)) return '';
    const [h, mi] = at.split(':').map(Number);
    const ampm = h < 12 ? '오전' : '오후';
    const h12 = h % 12 === 0 ? 12 : h % 12;
    return `${ampm} ${h12}:${pad(mi)}`;
  }
  function monthIndex(y, m) { return y * 12 + m; }

  /* ── 저장 ───────────────────────── */
  function blank() {
    return {
      v: 1,
      stock: null,
      cap: 90,
      doses: {},
      refills: [],
      startedOn: todayISO(),
      updatedAt: new Date().toISOString()
    };
  }

  function normalize(raw) {
    const src = raw && typeof raw === 'object' && raw.data && typeof raw.data === 'object' ? raw.data : raw;
    if (!src || typeof src !== 'object' || Array.isArray(src)) throw new Error('bad-json');
    if (!src.doses && !src.refills && typeof src.stock !== 'number') throw new Error('not-yak-ssook');

    const doses = {};
    const rawDoses = src.doses && typeof src.doses === 'object' && !Array.isArray(src.doses) ? src.doses : {};
    Object.keys(rawDoses).forEach((key) => {
      if (!/^\d{4}-\d{2}-\d{2}$/.test(key)) return;
      const v = rawDoses[key];
      let at = null;
      let cut = 1;
      if (typeof v === 'string' && /^\d{2}:\d{2}$/.test(v)) {
        at = v;
      } else if (v && typeof v === 'object') {
        if (typeof v.at === 'string' && /^\d{2}:\d{2}$/.test(v.at)) at = v.at;
        if (v.cut === 0 || v.cut === false) cut = 0;
      }
      doses[key] = { at, cut };
    });

    const stock = typeof src.stock === 'number' && isFinite(src.stock)
      ? clamp(Math.round(src.stock), 0, MAX_STOCK)
      : null;
    const cap = typeof src.cap === 'number' && isFinite(src.cap)
      ? clamp(Math.round(src.cap), 1, MAX_STOCK)
      : 90;

    const refills = Array.isArray(src.refills)
      ? src.refills
        .filter((r) => r && /^\d{4}-\d{2}-\d{2}$/.test(r.at) && isFinite(r.amount))
        .slice(-20)
        .map((r) => ({
          at: r.at,
          amount: clamp(Math.round(r.amount), -MAX_STOCK, MAX_STOCK),
          total: isFinite(r.total) ? clamp(Math.round(r.total), 0, MAX_STOCK) : null
        }))
      : [];

    const keys = Object.keys(doses).sort();
    let startedOn = typeof src.startedOn === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(src.startedOn)
      ? src.startedOn
      : (keys[0] || todayISO());
    if (keys[0] && keys[0] < startedOn) startedOn = keys[0];
    if (startedOn > todayISO()) startedOn = keys[0] || todayISO();

    return { v: 1, stock, cap, doses, refills, startedOn, updatedAt: new Date().toISOString() };
  }

  let state = load();

  function load() {
    let raw = null;
    try {
      raw = localStorage.getItem(KEY);
      if (!raw) return blank();
      return normalize(JSON.parse(raw));
    } catch (err) {
      if (raw) {
        try { localStorage.setItem(`${KEY}.broken.${Date.now()}`, raw); } catch (_) { /* ignore */ }
      }
      return blank();
    }
  }

  function save() {
    state.updatedAt = new Date().toISOString();
    try {
      localStorage.setItem(KEY, JSON.stringify(state));
    } catch (err) {
      showToast('폰 저장 공간이 부족해 기록을 저장하지 못했어요');
    }
  }

  /* ── 오늘 복용 ───────────────────────── */
  function addDose(key, opts = {}) {
    if (state.doses[key]) return false;
    const cut = typeof state.stock === 'number' && state.stock > 0 ? 1 : 0;
    state.doses[key] = { at: opts.at || null, cut };
    if (cut) state.stock = Math.max(0, state.stock - 1);
    if (key < state.startedOn) state.startedOn = key;
    save();
    renderAll();
    return true;
  }

  function removeDose(key) {
    const rec = state.doses[key];
    if (!rec) return false;
    delete state.doses[key];
    if (rec.cut && typeof state.stock === 'number') {
      state.stock = Math.min(MAX_STOCK, state.stock + 1);
    }
    save();
    renderAll();
    return true;
  }

  function restoreDose(key, rec) {
    if (state.doses[key]) return;
    state.doses[key] = { at: rec.at || null, cut: rec.cut ? 1 : 0 };
    if (rec.cut && typeof state.stock === 'number') {
      state.stock = Math.max(0, state.stock - 1);
    }
    save();
    renderAll();
  }

  function takeToday() {
    const key = todayISO();
    if (state.doses[key]) return;
    const hadStock = typeof state.stock === 'number';
    addDose(key, { at: nowHM() });
    showToast(
      hadStock ? '오늘 복용 완료 · 남은 약 1알 줄었어요' : '오늘 복용 완료로 기록했어요',
      { action: { label: '되돌리기', run: () => { removeDose(key); showToast('오늘 기록을 취소했어요'); } } }
    );
  }

  function undoToday() {
    const key = todayISO();
    const rec = state.doses[key];
    if (!rec) return;
    removeDose(key);
    showToast('오늘 기록을 취소했어요', {
      action: { label: '되돌리기', run: () => { restoreDose(key, rec); showToast('다시 복용 완료로 돌렸어요'); } }
    });
  }

  function toggleDay(key) {
    const today = startOfDay(new Date());
    const target = parseISO(key);
    if (target.getTime() > today.getTime()) {
      showToast('아직 오지 않은 날이에요');
      return;
    }
    const rec = state.doses[key];
    if (rec) {
      removeDose(key);
      showToast(`${fmtMD(key)} 기록을 지웠어요`, {
        action: { label: '되돌리기', run: () => { restoreDose(key, rec); showToast(`${fmtMD(key)} 기록을 되살렸어요`); } }
      });
      return;
    }
    addDose(key, { at: key === todayISO() ? nowHM() : null });
    showToast(`${fmtMD(key)} 복용으로 기록했어요`, {
      action: { label: '되돌리기', run: () => { removeDose(key); showToast(`${fmtMD(key)} 기록을 지웠어요`); } }
    });
  }

  /* ── 통계 ───────────────────────── */
  function monthStats(y, m) {
    const today = startOfDay(new Date());
    const monthStart = new Date(y, m, 1);
    const monthEnd = new Date(y, m + 1, 0);
    const started = parseISO(state.startedOn);
    if (started.getTime() > monthEnd.getTime()) return { days: 0, taken: 0, rate: 0 };
    if (today.getTime() < monthStart.getTime()) return { days: 0, taken: 0, rate: 0 };

    const startDay = started.getTime() > monthStart.getTime() ? started.getDate() : 1;
    const endDay = today.getTime() < monthEnd.getTime() ? today.getDate() : monthEnd.getDate();
    const days = Math.max(0, endDay - startDay + 1);
    let taken = 0;
    for (let d = startDay; d <= endDay; d += 1) {
      if (state.doses[`${y}-${pad(m + 1)}-${pad(d)}`]) taken += 1;
    }
    return { days, taken, rate: days ? Math.round((taken / days) * 100) : 0 };
  }

  function streak() {
    const d = startOfDay(new Date());
    if (!state.doses[iso(d)]) d.setDate(d.getDate() - 1);
    let n = 0;
    while (state.doses[iso(d)]) {
      n += 1;
      d.setDate(d.getDate() - 1);
      if (n > 3660) break;
    }
    return n;
  }

  /* ── 화면 그리기 ───────────────────────── */
  let view = { y: new Date().getFullYear(), m: new Date().getMonth() };

  function renderAll() {
    renderToday();
    renderStock();
    renderStats();
    renderCalendar();
    renderBackupInfo();
  }

  function renderToday() {
    const key = todayISO();
    const rec = state.doses[key];
    el.todayLabel.textContent = fmtDateLong(new Date());
    if (rec) {
      el.doseCard.classList.add('is-done');
      el.doseAction.hidden = true;
      el.doseDone.hidden = false;
      el.doseStatus.textContent = '오늘 몫 챙겼어요';
      let text = rec.at ? `${fmtTime(rec.at)}에 기록했어요` : '오늘 기록했어요';
      if (rec.cut && typeof state.stock === 'number') text += ` · ${state.stock}알 남음`;
      el.doneTime.textContent = text;
    } else {
      el.doseCard.classList.remove('is-done');
      el.doseAction.hidden = false;
      el.doseDone.hidden = true;
      el.doseStatus.textContent = '아직 안 먹었어요';
      el.doseHint.textContent = typeof state.stock === 'number'
        ? '누르면 오늘 복용이 기록되고, 남은 약이 1알 줄어요'
        : '누르면 오늘 복용이 기록돼요 · 남은 약은 약 채우기에서 맞춰요';
    }
  }

  function renderStock() {
    const s = state.stock;
    if (typeof s === 'number') {
      el.stockNum.textContent = s.toLocaleString('ko-KR');
      el.stockNum.classList.remove('is-empty');
      el.stockUnit.hidden = false;
      const cap = Math.max(state.cap || 0, s, 1);
      const pct = clamp(Math.round((s / cap) * 100), 0, 100);
      el.stockFill.style.width = `${pct}%`;
      el.stockFill.classList.toggle('low', s <= LOW_STOCK);
      el.stockBar.setAttribute('aria-valuenow', String(pct));
      el.stockBar.setAttribute('aria-valuetext', `${s}알 남음`);

      const last = state.refills[state.refills.length - 1];
      if (s === 0) {
        el.stockMeta.textContent = '남은 약이 없어요 · 약을 채워 주세요';
      } else if (last) {
        const sign = last.amount > 0 ? '+' : '';
        el.stockMeta.textContent = `약 ${s}일치 남았어요 · 마지막 리필 ${fmtMD(last.at)} ${sign}${last.amount}알`;
      } else {
        el.stockMeta.textContent = `약 ${s}일치 남았어요 · 먹을 때마다 1알씩 줄어요`;
      }

      el.stockAlert.hidden = s > LOW_STOCK;
      el.stockAlert.classList.toggle('is-out', s === 0);
      el.stockAlertTxt.textContent = s === 0
        ? '약이 다 떨어졌어요. 지금 채워 주세요.'
        : `${s}알 남음 · 처방전 받을 때가 다가와요`;
      el.refillBtn.textContent = '약 채우기';
    } else {
      el.stockNum.textContent = '—';
      el.stockNum.classList.add('is-empty');
      el.stockUnit.hidden = true;
      el.stockFill.style.width = '0%';
      el.stockFill.classList.remove('low');
      el.stockBar.setAttribute('aria-valuenow', '0');
      el.stockBar.setAttribute('aria-valuetext', '남은 약 미설정');
      el.stockMeta.textContent = '처방받은 알 수를 넣어 두면 먹을 때마다 1알씩 줄어요';
      el.stockAlert.hidden = true;
      el.stockAlert.classList.remove('is-out');
      el.refillBtn.textContent = '알 수 입력';
    }
  }

  function renderStats() {
    const st = monthStats(view.y, view.m);
    el.rateNum.textContent = st.days ? `${st.rate}%` : '—';
    el.rateLabel.textContent = `${view.m + 1}월 복용률`;
    el.monthNum.textContent = `${st.taken}일`;
    el.monthLabel.textContent = `${view.m + 1}월 먹은 날`;
    const sk = streak();
    el.streakNum.textContent = `${sk}일`;
    el.streakNum.classList.toggle('hot', sk >= 3);
  }

  function renderCalendar() {
    const now = new Date();
    const { y, m } = view;
    el.calTitle.textContent = `${y}년 ${m + 1}월`;

    const minLimit = new Date(now.getFullYear(), now.getMonth() - MIN_MONTHS_BACK, 1);
    el.prevMonth.disabled = monthIndex(y, m) <= monthIndex(minLimit.getFullYear(), minLimit.getMonth());
    el.nextMonth.disabled = monthIndex(y, m) >= monthIndex(now.getFullYear(), now.getMonth());

    const today = startOfDay(now);
    const first = new Date(y, m, 1);
    const lastDate = new Date(y, m + 1, 0).getDate();
    const lead = first.getDay();

    const frag = document.createDocumentFragment();
    for (let i = 0; i < lead; i += 1) {
      const blankCell = document.createElement('span');
      blankCell.className = 'cal-blank';
      frag.appendChild(blankCell);
    }

    for (let d = 1; d <= lastDate; d += 1) {
      const date = new Date(y, m, d);
      const key = `${y}-${pad(m + 1)}-${pad(d)}`;
      const taken = Boolean(state.doses[key]);
      const isToday = date.getTime() === today.getTime();
      const future = date.getTime() > today.getTime();
      const dow = date.getDay();

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cal-day'
        + (taken ? ' taken' : '')
        + (isToday ? ' today' : '')
        + (future ? ' future' : '')
        + (dow === 0 ? ' sun' : '')
        + (dow === 6 ? ' sat' : '');
      if (future) btn.disabled = true;
      btn.dataset.date = key;
      btn.setAttribute('aria-pressed', taken ? 'true' : 'false');
      btn.setAttribute('aria-label', `${m + 1}월 ${d}일${isToday ? ' 오늘' : ''}${taken ? ' · 복용함' : ''}${future ? ' · 아직 오지 않음' : ''}`);

      const inner = document.createElement('span');
      inner.className = 'cal-d';
      inner.textContent = String(d);
      btn.appendChild(inner);
      frag.appendChild(btn);
    }
    el.calGrid.replaceChildren(frag);
  }

  function renderBackupInfo() {
    const keys = Object.keys(state.doses).sort();
    if (!keys.length) {
      el.backupInfo.textContent = '아직 복용 기록이 없어요';
      return;
    }
    el.backupInfo.textContent = `복용 기록 ${keys.length}일 · 마지막 복용 ${fmtMD(keys[keys.length - 1])}`;
  }

  /* ── 오버레이 ───────────────────────── */
  const overlays = [];
  let lockedAt = 0;

  function lockScroll() {
    lockedAt = window.scrollY || 0;
    document.body.style.top = `-${lockedAt}px`;
    document.body.classList.add('modal-open');
  }
  function unlockScroll() {
    document.body.classList.remove('modal-open');
    document.body.style.top = '';
    window.scrollTo(0, lockedAt);
  }

  function openOverlay(node, focusNode) {
    if (!node || overlays.indexOf(node) !== -1) return;
    if (overlays.length === 0) lockScroll();
    overlays.push(node);
    node.hidden = false;
    requestAnimationFrame(() => node.classList.add('show'));
    if (focusNode) setTimeout(() => focusNode.focus({ preventScroll: true }), 80);
  }

  function closeOverlay(node) {
    const i = overlays.indexOf(node);
    if (i === -1) {
      node.hidden = true;
      return;
    }
    overlays.splice(i, 1);
    node.classList.remove('show');
    setTimeout(() => {
      if (overlays.indexOf(node) === -1) node.hidden = true;
    }, 220);
    if (overlays.length === 0) unlockScroll();
  }

  function closeTopOverlay() {
    const top = overlays[overlays.length - 1];
    if (!top) return;
    if (top === el.confirmWrap) {
      el.confirmCancel.click();
    } else {
      closeOverlay(top);
    }
  }

  /* ── 토스트 ───────────────────────── */
  let toastTimer = null;
  let toastToken = 0;

  function showToast(message, opts = {}) {
    toastToken += 1;
    const token = toastToken;
    clearTimeout(toastTimer);
    el.toastText.textContent = message;

    if (opts.action && typeof opts.action.run === 'function') {
      el.toastAction.hidden = false;
      el.toastAction.textContent = opts.action.label || '되돌리기';
      el.toastAction.onclick = () => {
        hideToast();
        opts.action.run();
      };
    } else {
      el.toastAction.hidden = true;
      el.toastAction.onclick = null;
    }

    el.toast.hidden = false;
    requestAnimationFrame(() => el.toast.classList.add('show'));

    const life = opts.duration || (opts.action ? 5200 : 2600);
    toastTimer = setTimeout(() => {
      if (toastToken === token) hideToast();
    }, life);
  }

  function hideToast() {
    el.toast.classList.remove('show');
    clearTimeout(toastTimer);
    setTimeout(() => {
      if (!el.toast.classList.contains('show')) el.toast.hidden = true;
    }, 220);
  }

  /* ── 확인 창 ───────────────────────── */
  function askConfirm({ title, desc, ok, danger }) {
    return new Promise((resolve) => {
      el.confirmTitle.textContent = title;
      el.confirmDesc.textContent = desc;
      el.confirmOk.textContent = ok || '확인';
      el.confirmOk.classList.toggle('danger', Boolean(danger));

      const finish = (value) => {
        el.confirmOk.removeEventListener('click', onOk);
        el.confirmCancel.removeEventListener('click', onCancel);
        closeOverlay(el.confirmWrap);
        resolve(value);
      };
      const onOk = () => finish(true);
      const onCancel = () => finish(false);

      el.confirmOk.addEventListener('click', onOk);
      el.confirmCancel.addEventListener('click', onCancel);
      openOverlay(el.confirmWrap, el.confirmCancel);
    });
  }

  /* ── 약 채우기 ───────────────────────── */
  function readStockInput(required) {
    const raw = String(el.stockInput.value || '').trim();
    if (raw === '') return required ? null : 0;
    const n = Math.round(Number(raw));
    if (!isFinite(n)) return required ? null : 0;
    return clamp(n, 0, MAX_STOCK);
  }

  function renderStockSheet() {
    const value = readStockInput(false);
    const cur = typeof state.stock === 'number' ? state.stock : null;
    if (cur === null) {
      el.stockPreview.textContent = value > 0
        ? `저장하면 ${value}알 · 약 ${value}일치로 시작해요`
        : '먹던 약이 몇 알 남았는지 적어 주세요';
    } else if (value > cur) {
      el.stockPreview.textContent = `${cur}알 → ${value}알 · ${value - cur}알 채우기`;
    } else if (value < cur) {
      el.stockPreview.textContent = `${cur}알 → ${value}알 · 남은 약을 맞춰요`;
    } else {
      el.stockPreview.textContent = `${value}알 그대로예요`;
    }

    const recent = state.refills.slice(-3).reverse();
    if (!recent.length) {
      el.refillLog.hidden = true;
      el.refillLog.replaceChildren();
      return;
    }
    el.refillLog.hidden = false;
    const head = document.createElement('p');
    head.innerHTML = '<strong>최근 리필</strong>';
    const frag = document.createDocumentFragment();
    frag.appendChild(head);
    recent.forEach((r) => {
      const p = document.createElement('p');
      const sign = r.amount > 0 ? '+' : '';
      p.textContent = `${fmtMD(r.at)} · ${sign}${r.amount}알${r.total != null ? ` → ${r.total}알` : ''}`;
      frag.appendChild(p);
    });
    el.refillLog.replaceChildren(frag);
  }

  function openStockSheet() {
    el.stockInput.value = typeof state.stock === 'number' ? String(state.stock) : '';
    el.stockTitle.textContent = typeof state.stock === 'number' ? '약 채우기' : '남은 약 입력';
    renderStockSheet();
    openOverlay(el.stockWrap);
  }

  function saveStockSheet() {
    const next = readStockInput(true);
    if (next === null) {
      showToast('남은 알 수를 숫자로 적어 주세요');
      el.stockInput.focus();
      return;
    }
    const prev = typeof state.stock === 'number' ? state.stock : null;
    const delta = prev === null ? next : next - prev;

    state.stock = next;
    if (delta > 0) {
      state.refills.push({ at: todayISO(), amount: delta, total: next });
      if (state.refills.length > 20) state.refills = state.refills.slice(-20);
      state.cap = Math.max(next, 1);
    } else if (next > state.cap) {
      state.cap = Math.max(next, 1);
    }
    save();
    renderAll();
    closeOverlay(el.stockWrap);
    if (delta > 0) {
      showToast(`${delta}알 채웠어요 · 이제 ${next}알`);
    } else {
      showToast(`남은 약을 ${next}알로 맞췄어요`);
    }
  }

  /* ── 백업·복원 ───────────────────────── */
  function buildBackupText() {
    const payload = {
      app: 'yak-ssook',
      v: 1,
      exportedAt: new Date().toISOString(),
      data: state
    };
    return JSON.stringify(payload, null, 2);
  }

  function exportFile() {
    try {
      const blob = new Blob([buildBackupText()], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `yak-ssook-backup-${todayISO()}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1500);
      showToast('백업 파일을 내려받았어요');
    } catch (err) {
      showToast('파일 저장이 안 됐어요. JSON 복사를 이용해 주세요');
    }
  }

  function fallbackCopy(text) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-2000px';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, text.length);
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (_) { ok = false; }
    ta.remove();
    showToast(ok ? '백업 JSON을 복사했어요' : '복사가 안 됐어요. 파일로 저장해 주세요');
  }

  async function copyBackup() {
    const text = buildBackupText();
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        showToast('백업 JSON을 복사했어요');
        return;
      } catch (_) { /* fall through */ }
    }
    fallbackCopy(text);
  }

  function openBackupSheet() {
    el.importText.value = '';
    renderBackupInfo();
    openOverlay(el.backupWrap);
  }

  async function importFromText(text) {
    const trimmed = String(text || '').trim();
    if (!trimmed) {
      showToast('복원할 내용이 비어 있어요');
      return;
    }
    let parsed;
    try {
      parsed = JSON.parse(trimmed);
    } catch (err) {
      showToast('JSON 형식이 아니에요. 백업 내용을 그대로 붙여넣어 주세요');
      return;
    }
    let next;
    try {
      next = normalize(parsed);
    } catch (err) {
      showToast('약쏘옥 백업 파일이 아니에요');
      return;
    }

    const curCount = Object.keys(state.doses).length;
    const nextCount = Object.keys(next.doses).length;
    let desc = `지금 기록 ${curCount}일이 백업의 ${nextCount}일 기록으로 바뀌어요.`;
    if (next.stock !== null) desc += ` 남은 약도 ${next.stock}알로 맞춰져요.`;
    desc += ' 되돌릴 수 없으니 필요한 기록은 먼저 내보내 주세요.';

    const ok = await askConfirm({
      title: '이 백업으로 복원할까요?',
      desc,
      ok: '복원하기',
      danger: false
    });
    if (!ok) return;

    state = next;
    view = { y: new Date().getFullYear(), m: new Date().getMonth() };
    save();
    renderAll();
    closeOverlay(el.backupWrap);
    el.importText.value = '';
    showToast(`${nextCount}일 복용 기록을 되살렸어요`);
  }

  /* ── 이벤트 ───────────────────────── */
  el.takeBtn.addEventListener('click', takeToday);
  el.undoToday.addEventListener('click', undoToday);

  el.calGrid.addEventListener('click', (e) => {
    const btn = e.target.closest('.cal-day');
    if (!btn || btn.disabled) return;
    toggleDay(btn.dataset.date);
  });

  el.prevMonth.addEventListener('click', () => shiftMonth(-1));
  el.nextMonth.addEventListener('click', () => shiftMonth(1));

  function shiftMonth(delta) {
    const now = new Date();
    const minLimit = new Date(now.getFullYear(), now.getMonth() - MIN_MONTHS_BACK, 1);
    let y = view.y;
    let m = view.m + delta;
    if (m < 0) { m = 11; y -= 1; }
    if (m > 11) { m = 0; y += 1; }
    if (monthIndex(y, m) < monthIndex(minLimit.getFullYear(), minLimit.getMonth())) return;
    if (monthIndex(y, m) > monthIndex(now.getFullYear(), now.getMonth())) return;
    view = { y, m };
    renderStats();
    renderCalendar();
  }

  el.refillBtn.addEventListener('click', openStockSheet);
  el.stockClose.addEventListener('click', () => closeOverlay(el.stockWrap));
  el.stockSave.addEventListener('click', saveStockSheet);
  el.stockInput.addEventListener('input', renderStockSheet);
  el.stockInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      saveStockSheet();
    }
  });

  document.querySelectorAll('.quick-add-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const add = Number(btn.dataset.add) || 0;
      const base = readStockInput(false);
      el.stockInput.value = String(clamp(base + add, 0, MAX_STOCK));
      renderStockSheet();
    });
  });

  el.backupBtn.addEventListener('click', openBackupSheet);
  el.backupLink.addEventListener('click', () => {
    openBackupSheet();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
  el.backupClose.addEventListener('click', () => closeOverlay(el.backupWrap));
  el.exportBtn.addEventListener('click', exportFile);
  el.copyBtn.addEventListener('click', copyBackup);
  el.fileImportBtn.addEventListener('click', () => el.importInput.click());
  el.importInput.addEventListener('change', () => {
    const file = el.importInput.files && el.importInput.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      el.importInput.value = '';
      importFromText(String(reader.result || ''));
    };
    reader.onerror = () => showToast('파일을 읽지 못했어요');
    reader.readAsText(file);
  });
  el.textImportBtn.addEventListener('click', () => importFromText(el.importText.value));
  el.pasteBtn.addEventListener('click', async () => {
    if (!(navigator.clipboard && navigator.clipboard.readText && window.isSecureContext)) {
      el.importText.focus();
      showToast('입력칸을 길게 눌러 ‘붙여넣기’ 해 주세요');
      return;
    }
    try {
      const text = await navigator.clipboard.readText();
      if (!text.trim()) {
        showToast('클립보드가 비어 있어요');
        return;
      }
      el.importText.value = text;
      showToast('클립보드 내용을 붙여넣었어요');
    } catch (err) {
      el.importText.focus();
      showToast('입력칸을 길게 눌러 ‘붙여넣기’ 해 주세요');
    }
  });

  [el.stockWrap, el.backupWrap].forEach((node) => {
    node.addEventListener('click', (e) => {
      if (e.target === node) closeOverlay(node);
    });
  });
  el.confirmWrap.addEventListener('click', (e) => {
    if (e.target === el.confirmWrap) el.confirmCancel.click();
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      closeTopOverlay();
    }
  });

  let lastDay = todayISO();

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) return;
    const t = todayISO();
    if (t !== lastDay) {
      lastDay = t;
      renderAll();
    } else {
      renderToday();
    }
  });

  setInterval(() => {
    const t = todayISO();
    if (t !== lastDay) {
      lastDay = t;
      renderAll();
    }
  }, 30000);

  /* ── 시작 ───────────────────────── */
  renderAll();

  if (state.stock === null) {
    setTimeout(() => {
      if (state.stock === null && overlays.length === 0) {
        showToast('‘약 채우기’에서 남은 알 수를 먼저 넣어 두세요');
      }
    }, 1200);
  }

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js').catch(() => { /* offline cache 없이도 동작 */ });
    });
  }
})();
