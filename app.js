/* 약쏘옥 v2.8 · 나 · 아내 약 복용 기록
 * - 모든 기록은 이 브라우저의 localStorage에만 저장한다. 외부 전송 없음.
 * - v2.5: 「나」·「아내」 프로필을 나눠 각자 meds·logs·dailyMedId 를 따로 가진다.
 *   「나」는 기존 키 yak-ssook.v1 그대로(이미 저장된 기록을 옮기지 않고 그대로 읽는다),
 *   「아내」는 yak-ssook.wife, 지금 고른 사람은 yak-ssook.active 에 남긴다.
 *   홈의 「남은 약」 카드는 없애고, 재고·리필 값은 예전 데이터 호환을 위해 속으로만 남긴다.
 * - 개인정보·실명 없음. 외부 전송 없음.
 * - v2.1: 용량을 적은 약은 '오늘 0시'가 아니라 먹은 시각 기준 최근 24시간 합산.
 *   첫 복용 시점에서 24시간이 지나면 그 기록은 합산에서 자동으로 빠진다(리셋).
 * - v2.2: 약마다 「용량 확인」 토글(trackDose)을 두어, 켠 약만 24시간 합산·리셋 계산에 넣는다.
 *   복용 기록 시트의 먹은 시각은 큰 표시 + 빠른 칩(지금/30분 전/1시간 전/2시간 전) + ±10분으로
 *   아이폰 사파리에서도 확실히 고를 수 있게 했다.
 * - v2.3: 「약 추가」 시트에 「첫 복용도 바로 기록」 토글을 두어, 새 약을 담으면서 먹은 시각까지
 *   한 번에 남긴다(어쩌다 약 프리셋은 기본 켜짐). 저장 시 약과 복용 기록 1건이 함께 저장되고,
 *   매일 먹는 약은 남은 약이 1회 수량만큼 줄어들며 「용량 확인」 약은 최근 24시간 카드에 바로 올라간다.
 * - v2.7: 맨 위 히어로 카드에 「정기 복용 | 어쩌다 먹는 약」 탭을 두었다. 정기 복용 약이 없고
 *   어쩌다 약만 있으면(예: 아내) 어쩌다 탭이 저절로 열려, 고른 약의 아침·점심·저녁 칸을
 *   한 번씩 눌러 챙긴다(칸을 누르면 지금 시각으로 기록, 다시 누르면 그 기록을 고치거나 지운다).
 * - v2.4: 「최근 24시간」 카드의 요약줄 바로 아래에 합계 바를 두어 24시간 총량을 먼저 보여 주고,
 *   이름이 같은 약은 medId가 달라도 한 묶음으로 합산한다. 1회 용량 빠른 칩에 0.5mg을 더하고
 *   소수점 용량(0.5mg·1.5mg)이 반올림으로 깨지지 않게 계산·표시를 손봤다.
 * - v2.8: 이름이 같은 어쩌다 약(공백·대소문자만 정리해 비교)은 칩 하나로 묶어 보여 주고,
 *   그 칩을 고르면 같은 이름의 모든 medId 기록을 아침·점심·저녁 칸과 오늘 횟수에 합쳐서 보여 준다.
 *   빈 칸을 눌러 기록할 때는 그 묶음에서 가장 최근에 쓴(없으면 마지막에 담은) 약으로 저장한다.
 *   「약 추가」에서 이미 있는 이름이면 새 약을 만들지 않고, 「첫 복용도 바로 기록」이 켜져 있으면
 *   기존 약에 복용 기록만 남긴다.
 *   「최근 24시간」은 헤더·합계 바만 남기고 개별 기록·약별 리셋 안내를 접어 두며(기본 접힘),
 *   「내 약」·「아내 약」 목록도 접어 두고 펼치면 최근에 먹은 약이 맨 위로 온다.
 */
(() => {
  'use strict';

  const KEY = 'yak-ssook.v1';
  const WIFE_KEY = 'yak-ssook.wife';
  const ACTIVE_KEY = 'yak-ssook.active';
  const WHO = { me: '나', wife: '아내' };
  const HAIR = 'hair';
  const UNITS = ['알', '정', '포', 'ml'];
  const MAX_STOCK = 9999;
  const MIN_MONTHS_BACK = 24;
  const WEEKDAYS = ['일', '월', '화', '수', '목', '금', '토'];
  const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
  const TIME_RE = /^\d{2}:\d{2}$/;

  /* v2.7 · 어쩌다 먹는 약의 아침·점심·저녁 칸 경계
   * 아침 04:00~11:29 · 점심 11:30~16:59 · 저녁 17:00~03:59 (자정 넘김 포함)
   */
  const SLOTS = [
    { key: 'morning', label: '아침', from: 4 * 60, to: 11 * 60 + 29 },
    { key: 'lunch', label: '점심', from: 11 * 60 + 30, to: 16 * 60 + 59 },
    { key: 'dinner', label: '저녁', from: 17 * 60, to: 3 * 60 + 59 }
  ];
  const SLOT_KEYS = SLOTS.map((s) => s.key);
  const SLOT_LABEL = { morning: '아침', lunch: '점심', dinner: '저녁' };
  const isSlot = (v) => SLOT_KEYS.indexOf(v) !== -1;

  const PRESETS = [
    { key: 'tylenol500', name: '타이레놀 500mg', dose: '500mg', qty: 1, unit: '알', kind: 'occasional', maxDayMg: 4000, minGapH: 4, memo: '두통·발열', trackDose: true },
    { key: 'tylenolER', name: '타이레놀 ER 650mg', dose: '650mg', qty: 1, unit: '알', kind: 'occasional', maxDayMg: 4000, minGapH: 8, memo: '서방형', trackDose: true },
    { key: 'ibu200', name: '이부프로펜 200mg', dose: '200mg', qty: 1, unit: '알', kind: 'occasional', maxDayMg: 1200, minGapH: 6, memo: '염증·통증', trackDose: true },
    { key: 'cold', name: '감기약', dose: '1회분', qty: 1, unit: '포', kind: 'occasional', memo: '하루 3번', trackDose: false },
    { key: 'custom', name: '직접 입력', custom: true, trackDose: false }
  ];

  const $ = (id) => document.getElementById(id);
  const pad = (n) => String(n).padStart(2, '0');
  const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
  const str = (v, max) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
  const obj = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
  const finite = (v) => typeof v === 'number' && isFinite(v);

  const el = {
    todayLabel: $('todayLabel'),
    doseCard: $('doseCard'),
    doseStatus: $('doseStatus'),
    doseMeta: $('doseMeta'),
    doseAction: $('doseAction'),
    takeBtn: $('takeBtn'),
    doseHint: $('doseHint'),
    doseDone: $('doseDone'),
    doneTime: $('doneTime'),
    undoToday: $('undoToday'),
    heroAddBtn: $('heroAddBtn'),
    heroMode: $('heroMode'),
    modeDaily: $('modeDaily'),
    modePrn: $('modePrn'),
    heroDaily: $('heroDaily'),
    heroPrn: $('heroPrn'),
    prnWho: $('prnWho'),
    prnTodayLabel: $('prnTodayLabel'),
    prnStatus: $('prnStatus'),
    prnMeta: $('prnMeta'),
    prnMedChips: $('prnMedChips'),
    prnHint: $('prnHint'),
    slotRow: $('slotRow'),
    doseWho: $('doseWho'),
    whoMe: $('whoMe'),
    whoWife: $('whoWife'),
    todaySum: $('todaySum'),
    todayLogList: $('todayLogList'),
    todayNote: $('todayNote'),
    todayAddBtn: $('todayAddBtn'),
    winSum: $('winSum'),
    winLogList: $('winLogList'),
    winTotals: $('winTotals'),
    winBar: $('winBar'),
    winBarTotal: $('winBarTotal'),
    winBarBody: $('winBarBody'),
    winToggle: $('winToggle'),
    winToggleText: $('winToggleText'),
    winDetail: $('winDetail'),
    winNote: $('winNote'),
    medsKicker: $('medsKicker'),
    medsSub: $('medsSub'),
    medList: $('medList'),
    medsFoot: $('medsFoot'),
    medsToggle: $('medsToggle'),
    medsToggleText: $('medsToggleText'),
    addMedBtn: $('addMedBtn'),
    rateNum: $('rateNum'),
    rateLabel: $('rateLabel'),
    streakNum: $('streakNum'),
    monthNum: $('monthNum'),
    monthLabel: $('monthLabel'),
    calTitle: $('calTitle'),
    calGrid: $('calGrid'),
    lgHero: $('lgHero'),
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
    medWrap: $('medWrap'),
    medTitle: $('medTitle'),
    medWho: $('medWho'),
    medClose: $('medClose'),
    medSave: $('medSave'),
    medPresets: $('medPresets'),
    medName: $('medName'),
    medDupNote: $('medDupNote'),
    medKind: $('medKind'),
    medDose: $('medDose'),
    medTrack: $('medTrack'),
    medTrackBar: $('medTrackBar'),
    medTrackInfo: $('medTrackInfo'),
    medDoseZone: $('medDoseZone'),
    medFirstBox: $('medFirstBox'),
    medFirstBar: $('medFirstBar'),
    medFirst: $('medFirst'),
    medFirstSub: $('medFirstSub'),
    medFirstTime: $('medFirstTime'),
    medFirstDate: $('medFirstDate'),
    medFirstInput: $('medFirstInput'),
    medFirstBig: $('medFirstBig'),
    medFirstChips: $('medFirstChips'),
    medFirstMinus10: $('medFirstMinus10'),
    medFirstPlus10: $('medFirstPlus10'),
    medFirstPreview: $('medFirstPreview'),
    medLogNote: $('medLogNote'),
    medDosePresets: $('medDosePresets'),
    medQty: $('medQty'),
    medQtyMinus: $('medQtyMinus'),
    medQtyPlus: $('medQtyPlus'),
    medUnit: $('medUnit'),
    medMemo: $('medMemo'),
    medHint: $('medHint'),
    medDelete: $('medDelete'),
    logWrap: $('logWrap'),
    logTitle: $('logTitle'),
    logClose: $('logClose'),
    logSave: $('logSave'),
    logWho: $('logWho'),
    logMedName: $('logMedName'),
    logMedSub: $('logMedSub'),
    logDate: $('logDate'),
    logTime: $('logTime'),
    logTimeBig: $('logTimeBig'),
    logTimeChips: $('logTimeChips'),
    logTimeMinus10: $('logTimeMinus10'),
    logTimePlus10: $('logTimePlus10'),
    logDose: $('logDose'),
    logDosePresets: $('logDosePresets'),
    logQty: $('logQty'),
    logQtyMinus: $('logQtyMinus'),
    logQtyPlus: $('logQtyPlus'),
    logUnit: $('logUnit'),
    logMemo: $('logMemo'),
    logTotal: $('logTotal'),
    logWarn: $('logWarn'),
    logNow: $('logNow'),
    logDelete: $('logDelete'),
    logHint: $('logHint'),
    dayWrap: $('dayWrap'),
    dayTitle: $('dayTitle'),
    dayClose: $('dayClose'),
    daySub: $('daySub'),
    dayWho: $('dayWho'),
    dayHair: $('dayHair'),
    dayLogList: $('dayLogList'),
    dayMedChips: $('dayMedChips'),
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
    const [y, m, d] = String(s).split('-').map(Number);
    return new Date(y, m - 1, d);
  }
  function todayISO() { return iso(new Date()); }
  function nowHM() {
    const d = new Date();
    return `${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }
  function fmtDateLong(value) {
    const d = typeof value === 'string' ? parseISO(value) : value;
    return `${d.getMonth() + 1}월 ${d.getDate()}일 ${WEEKDAYS[d.getDay()]}요일`;
  }
  function fmtMD(value) {
    const d = typeof value === 'string' ? parseISO(value) : value;
    return `${d.getMonth() + 1}월 ${d.getDate()}일`;
  }
  function fmtTime(at) {
    if (!at || !TIME_RE.test(at)) return '';
    const [h, mi] = at.split(':').map(Number);
    const ampm = h < 12 ? '오전' : '오후';
    const h12 = h % 12 === 0 ? 12 : h % 12;
    return `${ampm} ${h12}:${pad(mi)}`;
  }
  function monthIndex(y, m) { return y * 12 + m; }

  function recTime(d, at) {
    if (!DATE_RE.test(String(d || ''))) return null;
    const base = parseISO(d);
    if (!at || !TIME_RE.test(at)) {
      base.setHours(0, 0, 0, 0);
      return base;
    }
    const [h, mi] = at.split(':').map(Number);
    base.setHours(h, mi, 0, 0);
    return base;
  }

  function agoText(rec) {
    const t = recTime(rec.d, rec.at);
    if (!t) return '';
    const diff = Date.now() - t.getTime();
    if (!rec.at) {
      const days = Math.round((startOfDay(new Date()) - startOfDay(t)) / 86400000);
      return days <= 0 ? '오늘' : `${days}일 전`;
    }
    if (diff < 0) return '곧';
    const min = Math.floor(diff / 60000);
    if (min < 1) return '방금';
    if (min < 60) return `${min}분 전`;
    const h = Math.floor(min / 60);
    const mm = min % 60;
    if (h < 24) return mm ? `${h}시간 ${mm}분 전` : `${h}시간 전`;
    return `${Math.floor(h / 24)}일 전`;
  }

  /* ── 최근 24시간(롤링 윈도우) 도우미 ───────────────────────── */
  const DAY_MS = 24 * 60 * 60 * 1000;

  function recMsOf(rec) {
    const t = recTime(rec.d, rec.at);
    return t ? t.getTime() : null;
  }

  /* whenMs 기준 직전 24시간: (whenMs - 24h, whenMs] */
  function inWindowAt(rec, whenMs) {
    const t = recMsOf(rec);
    return t != null && t > whenMs - DAY_MS && t <= whenMs;
  }

  function clockText(d) {
    const h = d.getHours();
    const ampm = h < 12 ? '오전' : '오후';
    const h12 = h % 12 === 0 ? 12 : h % 12;
    return `${ampm} ${h12}:${pad(d.getMinutes())}`;
  }

  function dayPrefixOf(dateKey, baseKey) {
    if (dateKey === baseKey) return '';
    const base = parseISO(baseKey);
    const prev = new Date(base.getTime());
    prev.setDate(prev.getDate() - 1);
    if (dateKey === iso(prev)) return '어제';
    const next = new Date(base.getTime());
    next.setDate(next.getDate() + 1);
    if (dateKey === iso(next)) return '내일';
    return fmtMD(dateKey);
  }

  /* 기록 시각 → '오전 7:00' · '어제 오후 11:20' · '12월 5일 오전 9:00' */
  function stampOf(rec, nowMs) {
    const now = nowMs == null ? Date.now() : nowMs;
    const base = iso(new Date(now));
    if (!rec.at) return dayPrefixOf(rec.d, base) || '시각 없음';
    const t = recMsOf(rec);
    if (t == null) return '시각 없음';
    const d = new Date(t);
    const pre = dayPrefixOf(iso(d), base);
    return pre ? `${pre} ${clockText(d)}` : clockText(d);
  }

  /* 24시간이 지나 합산에서 빠지는 시각 */
  function expiryText(ms, nowMs) {
    const d = new Date(ms);
    const pre = dayPrefixOf(iso(d), iso(new Date(nowMs)));
    return pre ? `${pre} ${clockText(d)}` : clockText(d);
  }

  function leftText(ms) {
    if (ms < 60000) return '곧';
    return gapLabel(ms / 3600000);
  }

  const fmtQtyNum = (n) => {
    const v = Math.round(Number(n) * 10) / 10;
    return String(v);
  };
  const fmtQty = (qty, unit) => `${fmtQtyNum(qty == null ? 1 : qty)}${unit || '알'}`;
  /* v2.4 · 0.5mg 같은 소수 용량이 0mg·1mg으로 몽개지지 않게(부동소수점 오차는 둘째 자리에서 반올림) */
  const roundMg = (n) => Math.round((Number(n) || 0) * 100) / 100;
  const fmtMg = (n) => `${roundMg(n).toLocaleString('ko-KR', { maximumFractionDigits: 2 })}mg`;

  function mgOf(rec) {
    const m = /([\d.]+)\s*(mg|밀리그램)/i.exec(String(rec.dose || ''));
    if (!m) return 0;
    const per = Number(m[1]);
    if (!isFinite(per)) return 0;
    return per * (Number(rec.qty) || 1);
  }

  /* '500mg' 처럼 글자에 적힌 mg 값 (mg 표기가 없으면 0) */
  function doseMgOf(text) {
    const m = /([\d.]+)\s*(mg|밀리그램)/i.exec(String(text || ''));
    if (!m) return 0;
    const n = Number(m[1]);
    return isFinite(n) && n > 0 ? n : 0;
  }

  /* 「용량 확인」 값이 없던 예전 데이터에서 켤지 말지 추정
   * - 탈모약은 기본 OFF
   * - 하루 한도(maxDayMg)를 기억해 둔 약 = 용량을 확인하던 약 → ON
   * - 어쩌다 먹는 약인데 용량이 mg로 적혀 있음(진통제류) → ON, 그 외(감기약·영양제 등) → OFF
   */
  function guessTrackDose(raw, med) {
    if (med.id === HAIR) return false;
    if (finite(raw.maxDayMg) && raw.maxDayMg > 0) return true;
    return med.kind === 'occasional' && doseMgOf(med.dose) > 0;
  }

  /* 최근 24시간 용량 합산·리셋 대상인지 */
  function isTracked(medId) {
    const med = state.meds[medId];
    return Boolean(med && med.trackDose);
  }

  /* ── 저장 ───────────────────────── */
  function hairMed() {
    return { id: HAIR, name: '탈모약', kind: 'daily', dose: '1mg', qty: 1, unit: '알', memo: '', pinned: true, trackDose: false, createdAt: todayISO() };
  }

  function blankProfile(hero) {
    return {
      v: 3,
      stock: null,
      cap: 90,
      doses: {},
      refills: [],
      startedOn: todayISO(),
      meds: hero ? { [HAIR]: hairMed() } : {},
      logs: {},
      dailyMedId: hero ? HAIR : null,
      updatedAt: new Date().toISOString()
    };
  }

  /* 이 프로필의 원터치 카드에 쓸 「매일 먹는 약」 고르기 */
  function pickDailyId(meds, want, hero) {
    if (want && meds[want] && meds[want].kind === 'daily') return want;
    if (hero && meds[HAIR] && meds[HAIR].kind === 'daily') return HAIR;
    const first = Object.keys(meds).find((id) => meds[id] && meds[id].kind === 'daily');
    return first || null;
  }

  function normalizeMed(raw, fallbackId) {
    if (!raw || typeof raw !== 'object') return null;
    const id = String(raw.id || fallbackId || '').replace(/[^a-zA-Z0-9_-]/g, '').slice(0, 24);
    if (!id) return null;
    const med = {
      id,
      name: str(raw.name, 30) || '약',
      kind: id === HAIR ? 'daily' : (raw.kind === 'daily' ? 'daily' : 'occasional'),
      dose: str(raw.dose, 20),
      qty: finite(raw.qty) ? clamp(Math.round(Number(raw.qty) * 2) / 2, 0.5, 99) : 1,
      unit: UNITS.indexOf(raw.unit) !== -1 ? raw.unit : '알',
      memo: str(raw.memo, 40),
      createdAt: DATE_RE.test(raw.createdAt || '') ? raw.createdAt : todayISO()
    };
    if (finite(raw.maxDayMg) && raw.maxDayMg > 0) med.maxDayMg = clamp(Math.round(raw.maxDayMg), 1, 20000);
    if (finite(raw.minGapH) && raw.minGapH > 0) med.minGapH = clamp(Math.round(Number(raw.minGapH) * 2) / 2, 0.5, 48);
    /* v2.2 「용량 확인」 — 명시된 값이 없으면(v2 데이터) 자연스럽게 추정한다 */
    med.trackDose = typeof raw.trackDose === 'boolean' ? raw.trackDose : guessTrackDose(raw, med);
    if (id === HAIR) {
      med.pinned = true;
      med.kind = 'daily';
      return med;
    }
    if (med.kind === 'daily') {
      med.stock = finite(raw.stock) ? clamp(Math.round(raw.stock), 0, MAX_STOCK) : null;
      med.cap = finite(raw.cap) ? clamp(Math.round(raw.cap), 1, MAX_STOCK) : 90;
      med.refills = Array.isArray(raw.refills)
        ? raw.refills
          .filter((r) => r && DATE_RE.test(r.at) && finite(r.amount))
          .slice(-20)
          .map((r) => ({
            at: r.at,
            amount: clamp(Math.round(r.amount), -MAX_STOCK, MAX_STOCK),
            total: finite(r.total) ? clamp(Math.round(r.total), 0, MAX_STOCK) : null
          }))
        : [];
    }
    return med;
  }

  function normalizeLog(raw) {
    if (!raw || typeof raw !== 'object' || !DATE_RE.test(raw.d || '')) return null;
    const log = {
      id: str(raw.id, 32) || `l${Math.random().toString(36).slice(2, 8)}`,
      d: raw.d,
      name: str(raw.name, 30),
      at: TIME_RE.test(raw.at || '') ? raw.at : null,
      dose: str(raw.dose, 20),
      qty: finite(raw.qty) ? clamp(Math.round(Number(raw.qty) * 2) / 2, 0.5, 99) : 1,
      unit: UNITS.indexOf(raw.unit) !== -1 ? raw.unit : '알',
      memo: str(raw.memo, 40),
      cut: finite(raw.cut) ? clamp(Math.round(raw.cut), 0, MAX_STOCK) : 0
    };
    /* v2.7 · 아침·점심·저녁 칸에서 누른 기록은 그 칸을 함께 저장한다(시각과 다를 수 있음) */
    if (isSlot(raw.slot)) log.slot = raw.slot;
    return log;
  }

  function normalizeProfile(raw, opts = {}) {
    const src = raw && typeof raw === 'object' && raw.data && typeof raw.data === 'object' && !Array.isArray(raw.data)
      ? raw.data
      : raw;
    if (!src || typeof src !== 'object' || Array.isArray(src)) throw new Error('bad-json');
    if (!src.doses && !src.refills && !src.meds && !src.logs && typeof src.stock !== 'number') {
      throw new Error('not-yak-ssook');
    }

    /* 탈모약 하루 기록 (v1 doses 그대로 + v2 용량 필드) */
    const doses = {};
    const rawDoses = obj(src.doses);
    Object.keys(rawDoses).forEach((key) => {
      if (!DATE_RE.test(key)) return;
      const v = rawDoses[key];
      let at = null;
      let cut = 0;
      let dose = '';
      let qty = null;
      let unit = '';
      let memo = '';
      if (typeof v === 'string' && TIME_RE.test(v)) {
        at = v;
        cut = 1;
      } else if (v && typeof v === 'object') {
        if (TIME_RE.test(v.at || '')) at = v.at;
        if (v.cut === true) cut = 1;
        else if (v.cut === false || v.cut === 0 || v.cut == null) cut = 0;
        else if (finite(v.cut)) cut = clamp(Math.round(v.cut), 0, MAX_STOCK);
        dose = str(v.dose, 20);
        qty = finite(v.qty) ? clamp(Math.round(Number(v.qty) * 2) / 2, 0.5, 99) : null;
        unit = UNITS.indexOf(v.unit) !== -1 ? v.unit : '';
        memo = str(v.memo, 40);
      } else {
        return;
      }
      const rec = { at, cut };
      if (dose) rec.dose = dose;
      if (qty != null) rec.qty = qty;
      if (unit) rec.unit = unit;
      if (memo) rec.memo = memo;
      doses[key] = rec;
    });

    const stock = finite(src.stock) ? clamp(Math.round(src.stock), 0, MAX_STOCK) : null;
    const cap = finite(src.cap) ? clamp(Math.round(src.cap), 1, MAX_STOCK) : 90;

    const refills = Array.isArray(src.refills)
      ? src.refills
        .filter((r) => r && DATE_RE.test(r.at) && finite(r.amount))
        .slice(-20)
        .map((r) => ({
          at: r.at,
          amount: clamp(Math.round(r.amount), -MAX_STOCK, MAX_STOCK),
          total: finite(r.total) ? clamp(Math.round(r.total), 0, MAX_STOCK) : null
        }))
      : [];

    /* 약 목록 */
    const meds = {};
    const rawMeds = obj(src.meds);
    Object.keys(rawMeds).forEach((id) => {
      const med = normalizeMed(rawMeds[id], id);
      if (med) meds[med.id] = med;
    });
    if (opts.hero && !meds[HAIR]) meds[HAIR] = hairMed();

    /* 다른 약 복용 기록 */
    const logs = {};
    const rawLogs = obj(src.logs);
    Object.keys(rawLogs).forEach((medId) => {
      const arr = Array.isArray(rawLogs[medId]) ? rawLogs[medId] : [];
      const clean = arr.map(normalizeLog).filter(Boolean).sort(cmpRec);
      if (clean.length) logs[medId] = clean.slice(-3000);
    });

    const keys = Object.keys(doses).sort();
    let startedOn = DATE_RE.test(src.startedOn || '') ? src.startedOn : (keys[0] || todayISO());
    if (keys[0] && keys[0] < startedOn) startedOn = keys[0];
    if (startedOn > todayISO()) startedOn = keys[0] || todayISO();

    return {
      v: 3,
      stock,
      cap,
      doses,
      refills,
      startedOn,
      meds,
      logs,
      dailyMedId: pickDailyId(meds, src.dailyMedId, Boolean(opts.hero)),
      updatedAt: new Date().toISOString()
    };
  }

  /* 백업 JSON → { active, profiles: { me, wife } }
   * - v3(나·아내) 백업: 두 프로필을 그대로
   * - v1(탈모약만)·v2 백업: 「나」 프로필로 읽고 「아내」는 빈 상태로
   */
  function normalizeDoc(raw) {
    const src = raw && typeof raw === 'object' && raw.data && typeof raw.data === 'object' && !Array.isArray(raw.data)
      ? raw.data
      : raw;
    const hasProfiles = src && typeof src === 'object' && !Array.isArray(src)
      && src.profiles && typeof src.profiles === 'object';
    if (hasProfiles) {
      if (!src.profiles.me) throw new Error('not-yak-ssook');
      const doc = {
        active: src.active === 'wife' ? 'wife' : 'me',
        profiles: {
          me: normalizeProfile(src.profiles.me, { hero: true }),
          wife: src.profiles.wife ? normalizeProfile(src.profiles.wife, { hero: false }) : blankProfile(false)
        }
      };
      /* v2.9 · 백업에 같은 이름 약이 여러 개 있어도 복원하면서 하나로 합진다 */
      mergeDuplicateMeds(doc.profiles.me);
      mergeDuplicateMeds(doc.profiles.wife);
      return doc;
    }
    const solo = normalizeProfile(src, { hero: true });
    mergeDuplicateMeds(solo);
    return {
      active: 'me',
      profiles: { me: solo, wife: blankProfile(false) }
    };
  }

  /* ── v2.9 · 같은 이름 약 하나로 (이미 쌓인 중복 약 정의 병합) ─────────
   * v2.8 전에는 '타이레놀 500mg'을 여러 번 담으면 medId가 여러 개 생겨
   * 하루 상세의 「기록 추가」·「내 약」 목록에 같은 약이 여러 줄로 보였다.
   * 데이터를 읽는 순간 이름(앞뒤·연속 공백, 대소문자만 정리)과 종류(정기/어쩌다)가
   * 같은 약을 하나로 합치고, 각 약에 붙어 있던 복용 기록(logs)은 한 건도 잃지 않고
   * 대표 약의 기록으로 옮긴다(시각·용량·수량·메모·칸 그대로).
   * 기본 약(탈모약)은 하루 기록을 doses에 따로 두므로 합치지 않는다.
   * 돌려주는 값 = 합쳐서 없앤 약 개수.
   */
  function medMergeKey(med) {
    return `${normName(med && med.name)}|${med && med.kind === 'daily' ? 'daily' : 'occasional'}`;
  }

  function mergeDuplicateMeds(profile) {
    if (!profile || !profile.meds) return 0;
    const logs = profile.logs && typeof profile.logs === 'object' ? profile.logs : (profile.logs = {});
    const groups = new Map();
    Object.keys(profile.meds).forEach((id) => {
      const med = profile.meds[id];
      if (!med || id === HAIR) return;
      const key = medMergeKey(med);
      const list = groups.get(key) || [];
      list.push(id);
      groups.set(key, list);
    });

    let removed = 0;
    groups.forEach((ids) => {
      if (ids.length < 2) return;
      const count = (id) => (Array.isArray(logs[id]) ? logs[id].length : 0);
      /* 남길 약: 복용 기록이 가장 많은 약 → 같으면 먼저 담은 약 */
      const keepId = ids.slice().sort((a, b) => {
        if (count(b) !== count(a)) return count(b) - count(a);
        const ca = String((profile.meds[a] || {}).createdAt || '');
        const cb = String((profile.meds[b] || {}).createdAt || '');
        if (ca !== cb) return ca < cb ? -1 : 1;
        return ids.indexOf(a) - ids.indexOf(b);
      })[0];
      const keep = profile.meds[keepId];
      if (!keep) return;

      const mergedLogs = [];
      ids.forEach((id) => {
        const arr = Array.isArray(logs[id]) ? logs[id] : [];
        arr.forEach((r) => mergedLogs.push(Object.assign({}, r)));
        if (id !== keepId) delete logs[id];
      });

      ids.forEach((id) => {
        if (id === keepId) return;
        const gone = profile.meds[id];
        if (gone) {
          /* 빈 칸만 채운다 — 이미 적어 둔 설정은 그대로 둔다 */
          if (!finite(keep.maxDayMg) && finite(gone.maxDayMg)) keep.maxDayMg = gone.maxDayMg;
          if (!finite(keep.minGapH) && finite(gone.minGapH)) keep.minGapH = gone.minGapH;
          if (!keep.trackDose && gone.trackDose) keep.trackDose = true;
          if (!keep.dose && gone.dose) keep.dose = gone.dose;
          if (!keep.memo && gone.memo) keep.memo = gone.memo;
          if (!finite(keep.stock) && finite(gone.stock)) keep.stock = gone.stock;
          const refills = Array.isArray(gone.refills) ? gone.refills : [];
          if (refills.length) {
            const have = Array.isArray(keep.refills) ? keep.refills.slice() : [];
            const seen = new Set(have.map((r) => `${r.at}|${r.amount}|${r.total == null ? '' : r.total}`));
            refills.forEach((r) => {
              const sig = `${r.at}|${r.amount}|${r.total == null ? '' : r.total}`;
              if (seen.has(sig)) return;
              seen.add(sig);
              have.push(Object.assign({}, r));
            });
            keep.refills = have.slice(-20);
          }
        }
        if (profile.dailyMedId === id) profile.dailyMedId = keepId;
        delete profile.meds[id];
        removed += 1;
      });

      mergedLogs.sort(cmpRec);
      if (mergedLogs.length) logs[keepId] = mergedLogs.slice(-3000);
      else if (logs[keepId]) logs[keepId] = [];
    });
    return removed;
  }

  let profiles;
  let active;
  let state;
  /* 이번에 처음 읽으면서 하나로 합친 중복 약 개수 (시작할 때 한 번만 안내) */
  let mergedMedsOnLoad = 0;

  function readRaw(key) {
    try { return localStorage.getItem(key); } catch (_) { return null; }
  }

  function loadProfile(key, opts) {
    const raw = readRaw(key);
    if (!raw) return blankProfile(Boolean(opts.hero));
    try {
      const parsed = JSON.parse(raw);
      const next = normalizeProfile(parsed, opts);
      /* v2.9 · 예전에 여러 번 담아 쌓인 같은 이름 약은 읽는 순간 하나로 합친다 */
      const merged = mergeDuplicateMeds(next);
      mergedMedsOnLoad += merged;
      /* v1(탈모약만)·v2 데이터는 읽는 순간 지금 모양으로 한 번 저장해 둔다 */
      const inner = parsed && typeof parsed === 'object' && parsed.data && typeof parsed.data === 'object' ? parsed.data : parsed;
      const rawV = inner && typeof inner === 'object' && inner.v ? Number(inner.v) : 1;
      if (rawV !== 3 || merged) {
        try { localStorage.setItem(key, JSON.stringify(next)); } catch (_) { /* 저장 실패해도 화면은 띄운다 */ }
      }
      return next;
    } catch (err) {
      try { localStorage.setItem(`${key}.broken.${Date.now()}`, raw); } catch (_) { /* ignore */ }
      return blankProfile(Boolean(opts.hero));
    }
  }

  profiles = {
    me: loadProfile(KEY, { hero: true }),
    wife: loadProfile(WIFE_KEY, { hero: false })
  };
  active = readRaw(ACTIVE_KEY) === 'wife' ? 'wife' : 'me';
  state = profiles[active];

  function save() {
    state.updatedAt = new Date().toISOString();
    try {
      localStorage.setItem(KEY, JSON.stringify(profiles.me));
      localStorage.setItem(WIFE_KEY, JSON.stringify(profiles.wife));
      localStorage.setItem(ACTIVE_KEY, active);
    } catch (err) {
      showToast('폰 저장 공간이 부족해 기록을 저장하지 못했어요');
    }
  }

  /* ── 약·기록 도우미 ───────────────────────── */
  /* 지금 고른 사람의 원터치 카드 약 = 그 프로필의 「매일 먹는 약」(dailyMedId) */
  const heroId = () => (state.dailyMedId && state.meds[state.dailyMedId] ? state.dailyMedId : null);
  const heroMed = () => { const id = heroId(); return id ? state.meds[id] : null; };

  function getStock(med) {
    if (!med) return null;
    if (med.id === HAIR) return state.stock;
    return finite(med.stock) ? med.stock : null;
  }
  function setStockOf(med, n) {
    if (med.id === HAIR) { state.stock = n; return; }
    med.stock = n;
  }

  /* 원터치 카드 약을 바꿀 때, 앞 약의 하루 기록은 「다른 약 기록」으로 옮겨 이름·용량을 잃지 않게 한다 */
  function archiveHeroDoses() {
    const id = heroId();
    const med = heroMed();
    if (!id || !med) return;
    const dates = Object.keys(state.doses);
    if (!dates.length) return;
    if (!state.logs[id]) state.logs[id] = [];
    dates.forEach((d) => {
      const r = state.doses[d];
      if (!r) return;
      state.logs[id].push({
        id: `d:${d}`,
        d,
        name: med.name,
        at: r.at || null,
        dose: r.dose || med.dose,
        qty: r.qty != null ? r.qty : med.qty,
        unit: r.unit || med.unit,
        memo: r.memo || '',
        cut: r.cut || 0
      });
    });
    state.doses = {};
    state.logs[id].sort(cmpRec);
  }

  function setHero(id) {
    const next = id && state.meds[id] ? id : null;
    if (next === heroId()) return;
    archiveHeroDoses();
    state.dailyMedId = next;
  }

  function pillsFor(qty) {
    const n = Number(qty);
    if (!isFinite(n) || n <= 0) return 1;
    return Math.max(1, Math.round(n));
  }

  function cmpRec(a, b) {
    if (a.d !== b.d) return a.d < b.d ? -1 : 1;
    const at = (x) => (x.at || '00:00');
    if (at(a) !== at(b)) return at(a) < at(b) ? -1 : 1;
    return String(a.id) < String(b.id) ? -1 : 1;
  }

  function heroRecord(dateKey) {
    const id = heroId();
    const med = heroMed();
    const r = state.doses[dateKey];
    if (!id || !med || !r) return null;
    return {
      medId: id,
      id: `h:${dateKey}`,
      d: dateKey,
      name: med.name,
      at: r.at || null,
      dose: r.dose || med.dose,
      qty: r.qty != null ? r.qty : med.qty,
      unit: r.unit || med.unit,
      memo: r.memo || '',
      cut: r.cut || 0
    };
  }

  function medRecords(medId) {
    if (medId && medId === heroId()) {
      return Object.keys(state.doses).map(heroRecord).filter(Boolean).sort(cmpRec);
    }
    return (state.logs[medId] || []).slice().sort(cmpRec);
  }

  function dayRecords(dateKey) {
    const out = [];
    const h = heroRecord(dateKey);
    if (h) out.push(h);
    Object.keys(state.logs).forEach((medId) => {
      (state.logs[medId] || []).forEach((r) => {
        if (r.d === dateKey) out.push(Object.assign({ medId }, r));
      });
    });
    return out.sort(cmpRec);
  }

  /* 날짜 구분 없이 모든 복용 기록(오래된 순) */
  function allRecords() {
    const out = [];
    const hid = heroId();
    if (hid) medRecords(hid).forEach((r) => out.push(r));
    Object.keys(state.logs).forEach((medId) => {
      (state.logs[medId] || []).forEach((r) => out.push(Object.assign({ medId }, r)));
    });
    return out.sort(cmpRec);
  }

  /* 기준 시각에서 24시간 안에 먹은 기록만 (medId 없으면 모든 약) */
  function windowRecs(medId, whenMs) {
    const list = medId ? medRecords(medId) : allRecords();
    return list.filter((r) => inWindowAt(r, whenMs));
  }

  function recName(rec) {
    const med = state.meds[rec.medId];
    return (med && med.name) || rec.name || '지운 약';
  }


  /* ── 원터치 카드 약의 하루 기록 쓰기 ───────────────────────── */
  function writeHeroDose(dateKey, data) {
    const med = heroMed();
    if (!med) return null;
    const prev = state.doses[dateKey] || null;
    const qty = data.qty != null ? data.qty : (prev && prev.qty != null ? prev.qty : med.qty);
    const pills = pillsFor(qty);
    let cut = 0;
    const stock = getStock(med);
    if (typeof stock === 'number') {
      const avail = stock + (prev ? (prev.cut || 0) : 0);
      cut = Math.min(pills, Math.max(0, avail));
      setStockOf(med, clamp(avail - cut, 0, MAX_STOCK));
    }
    const rec = {
      at: data.at === undefined ? (prev ? prev.at : null) : data.at,
      cut,
      dose: data.dose != null ? data.dose : ((prev && prev.dose) || med.dose),
      qty,
      unit: data.unit || (prev && prev.unit) || med.unit,
      memo: data.memo != null ? data.memo : ((prev && prev.memo) || '')
    };
    state.doses[dateKey] = rec;
    if (dateKey < state.startedOn) state.startedOn = dateKey;
    save();
    return rec;
  }

  function deleteHeroDose(dateKey) {
    const prev = state.doses[dateKey];
    if (!prev) return null;
    delete state.doses[dateKey];
    const med = heroMed();
    if (med && prev.cut) {
      const stock = getStock(med);
      if (typeof stock === 'number') setStockOf(med, clamp(stock + prev.cut, 0, MAX_STOCK));
    }
    save();
    return prev;
  }

  function restoreHeroDose(dateKey, rec) {
    if (!rec || state.doses[dateKey]) return;
    state.doses[dateKey] = Object.assign({}, rec);
    const med = heroMed();
    if (med && rec.cut) {
      const stock = getStock(med);
      if (typeof stock === 'number') setStockOf(med, clamp(stock - rec.cut, 0, MAX_STOCK));
    }
    save();
  }

  /* ── 다른 약 기록 쓰기 ───────────────────────── */
  function addLog(med, data) {
    const rec = {
      id: `l${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`,
      d: data.d,
      name: med.name,
      at: data.at || null,
      dose: data.dose || '',
      qty: data.qty != null ? data.qty : 1,
      unit: data.unit || med.unit || '알',
      memo: data.memo || '',
      cut: 0
    };
    if (isSlot(data.slot)) rec.slot = data.slot;
    const stock = getStock(med);
    if (typeof stock === 'number') {
      const pills = pillsFor(rec.qty);
      rec.cut = Math.min(pills, stock);
      setStockOf(med, clamp(stock - rec.cut, 0, MAX_STOCK));
    }
    if (!state.logs[med.id]) state.logs[med.id] = [];
    state.logs[med.id].push(rec);
    save();
    return rec;
  }

  function updateLog(med, logId, data) {
    const arr = state.logs[med.id] || [];
    const i = arr.findIndex((r) => r.id === logId);
    if (i === -1) return null;
    const prev = Object.assign({}, arr[i]);
    const next = Object.assign({}, arr[i], {
      d: data.d || arr[i].d,
      at: data.at === undefined ? arr[i].at : data.at,
      dose: data.dose != null ? data.dose : arr[i].dose,
      qty: data.qty != null ? data.qty : arr[i].qty,
      unit: data.unit || arr[i].unit,
      memo: data.memo != null ? data.memo : arr[i].memo
    });
    const stock = getStock(med);
    if (typeof stock === 'number') {
      const avail = stock + (prev.cut || 0);
      const pills = pillsFor(next.qty);
      next.cut = Math.min(pills, Math.max(0, avail));
      setStockOf(med, clamp(avail - next.cut, 0, MAX_STOCK));
    }
    arr[i] = next;
    save();
    return { prev, next };
  }

  function removeLog(med, logId) {
    const arr = state.logs[med.id] || [];
    const i = arr.findIndex((r) => r.id === logId);
    if (i === -1) return null;
    const prev = arr[i];
    arr.splice(i, 1);
    if (typeof getStock(med) === 'number' && prev.cut) {
      setStockOf(med, clamp(getStock(med) + prev.cut, 0, MAX_STOCK));
    }
    save();
    return prev;
  }

  function putLogBack(med, rec) {
    if (!state.logs[med.id]) state.logs[med.id] = [];
    state.logs[med.id].push(Object.assign({}, rec));
    if (typeof getStock(med) === 'number' && rec.cut) {
      setStockOf(med, clamp(getStock(med) - rec.cut, 0, MAX_STOCK));
    }
    save();
  }

  /* ── 원터치 카드 오늘 ───────────────────────── */
  function takeToday() {
    const med = heroMed();
    if (!med) {
      openMedSheet(null, { kind: 'daily' });
      showToast(`${WHO[active]} · 매일 먹는 약을 먼저 담아 주세요`);
      return;
    }
    const key = todayISO();
    if (state.doses[key]) return;
    writeHeroDose(key, { at: nowHM(), dose: med.dose, qty: med.qty, unit: med.unit, memo: '' });
    renderAll();
    showToast('오늘 복용 완료로 기록했어요',
      { action: { label: '되돌리기', run: () => { deleteHeroDose(key); renderAll(); showToast('오늘 기록을 취소했어요'); } } }
    );
  }

  function undoToday() {
    const key = todayISO();
    const rec = state.doses[key] ? Object.assign({}, state.doses[key]) : null;
    if (!rec) return;
    deleteHeroDose(key);
    renderAll();
    showToast('오늘 기록을 취소했어요', {
      action: { label: '되돌리기', run: () => { restoreHeroDose(key, rec); renderAll(); showToast('다시 복용 완료로 돌렸어요'); } }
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
    renderWho();
    renderHero();
    renderToday();
    renderWin();
    renderMeds();
    renderStats();
    renderCalendar();
    renderBackupInfo();
  }

  /* 나 · 아내 세그먼트와 화면 곳곳의 대상 표시 */
  function renderWho() {
    [[el.whoMe, 'me'], [el.whoWife, 'wife']].forEach(([btn, who]) => {
      if (!btn) return;
      const on = active === who;
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    if (el.doseWho) el.doseWho.textContent = WHO[active];
    if (el.medsKicker) el.medsKicker.textContent = active === 'wife' ? '아내 약' : '내 약';
    if (el.logWho) el.logWho.textContent = WHO[active];
    if (el.dayWho) el.dayWho.textContent = WHO[active];
  }

  function setWho(who) {
    if (who !== 'me' && who !== 'wife') return;
    if (who === active) return;
    active = who;
    state = profiles[active];
    view = { y: new Date().getFullYear(), m: new Date().getMonth() };
    dayKey = todayISO();
    try { localStorage.setItem(ACTIVE_KEY, active); } catch (_) { /* ignore */ }
    renderAll();
    showToast(active === 'wife' ? '아내 약으로 바꿨어요' : '내 약으로 바꿨어요');
  }

  /* ── v2.7 · 히어로 카드 모드(정기 복용 | 어쩌다 먹는 약) ─────────
   * 기본값은 지금 고른 사람의 약을 보고 정한다.
   *   - 정기 복용(daily) 약이 있으면 「정기 복용」
   *   - 정기 복용 약이 없고 어쩌다 약만 있으면 「어쩌다 먹는 약」
   *   - 둘 다 없으면 「정기 복용」(약을 담는 안내를 보여 준다)
   * 사용자가 탭을 눌러 고른 모드는 그 사람을 보는 동안 기억해 둔다(폰에는 남기지 않음).
   */
  const modePref = { me: null, wife: null };
  const prnPref = { me: null, wife: null };
  const PRN_KEY = 'yak-ssook.prn';

  /* 마지막에 보던 어쩌다 약만 폰에 기억해 둔다(새로고침해도 같은 약으로 열린다) */
  function readPrnPref() {
    try {
      const raw = JSON.parse(localStorage.getItem(PRN_KEY) || 'null');
      if (raw && typeof raw === 'object') {
        prnPref.me = typeof raw.me === 'string' ? raw.me : null;
        prnPref.wife = typeof raw.wife === 'string' ? raw.wife : null;
      }
    } catch (_) { /* ignore */ }
  }

  function savePrnPref() {
    try { localStorage.setItem(PRN_KEY, JSON.stringify({ me: prnPref.me, wife: prnPref.wife })); } catch (_) { /* ignore */ }
  }

  const prnIds = () => Object.keys(state.meds).filter((id) => state.meds[id] && state.meds[id].kind === 'occasional');
  const dailyIds = () => Object.keys(state.meds).filter((id) => state.meds[id] && state.meds[id].kind === 'daily');

  /* ── v2.8 · 접기/펼치기 상태 (기본 접힘, 이 화면을 보는 동안만 기억) ──
   * 「최근 24시간」 상세(개별 기록·약별 리셋 안내)와 「내 약」 목록을 접어 두어
   * 카드가 길어지지 않게 한다. 새로고침하면 다시 접힌 상태로 열린다.
   */
  let winOpen = false;
  let medsOpen = false;

  function setWinOpen(on) {
    winOpen = Boolean(on);
    renderWin();
  }

  function setMedsOpen(on) {
    medsOpen = Boolean(on);
    renderMeds();
  }

  /* ── v2.8 · 같은 이름 약 묶음 ─────────────────────────
   * '타이레놀 500mg'을 여러 번 담아 medId가 다섯 개여도 이름이 같으면(공백·대소문자만 정리)
   * 어쩌다 약 칩·아침·점심·저녁 칸에서는 한 약처럼 다룬다.
   */
  function prnGroupKeyOf(med) {
    return normName(med && med.name) || (med ? med.id : '');
  }

  /* 그 묶음에서 가장 최근에 쓴 약 — 기록이 없으면 마지막에 담은 약 */
  function prnRepMedOf(ids) {
    let best = null;
    ids.forEach((id) => {
      const med = state.meds[id];
      if (!med) return;
      const arr = medRecords(id);
      const last = arr.length ? arr[arr.length - 1] : null;
      const ms = last ? (recMsOf(last) || 0) : -1;
      const createdAt = String(med.createdAt || '');
      if (!best || ms > best.ms || (ms === best.ms && createdAt >= best.createdAt)) {
        best = { id, ms, createdAt };
      }
    });
    return best ? state.meds[best.id] : null;
  }

  function prnGroups() {
    const map = new Map();
    Object.keys(state.meds).forEach((id) => {
      const med = state.meds[id];
      if (!med || med.kind !== 'occasional') return;
      const key = prnGroupKeyOf(med);
      let g = map.get(key);
      if (!g) {
        g = { key, ids: [] };
        map.set(key, g);
      }
      g.ids.push(id);
    });
    return [...map.values()].map((g) => {
      const rep = prnRepMedOf(g.ids);
      const name = String((rep && rep.name) || '').trim().replace(/\s+/g, ' ');
      return { key: g.key, ids: g.ids, repId: rep ? rep.id : g.ids[0], name };
    });
  }

  function prnGroup() {
    const groups = prnGroups();
    if (!groups.length) {
      prnPref[active] = null;
      return null;
    }
    let want = prnPref[active];
    /* v2.7까지는 medId로 기억했으니, 그 약이 속한 이름 묶음으로 바꿔 준다 */
    if (want && !groups.some((g) => g.key === want)) {
      const med = state.meds[want];
      if (med) want = prnGroupKeyOf(med);
    }
    const hit = want ? groups.find((g) => g.key === want) : null;
    if (hit) {
      prnPref[active] = hit.key;
      return hit;
    }
    prnPref[active] = groups[0].key;
    return groups[0];
  }

  function setPrn(key) {
    const g = prnGroups().find((x) => x.key === key);
    if (!g) return;
    if (g.key === (prnGroup() || {}).key) return;
    prnPref[active] = g.key;
    savePrnPref();
    renderHero();
  }

  function autoHeroMode() {
    if (dailyIds().length) return 'daily';
    if (prnIds().length) return 'prn';
    return 'daily';
  }

  function heroMode() {
    const want = modePref[active];
    return want === 'daily' || want === 'prn' ? want : autoHeroMode();
  }

  function setHeroMode(mode) {
    if (mode !== 'daily' && mode !== 'prn') return;
    modePref[active] = mode;
    renderHero();
  }

  const slotMin = (at) => {
    if (!TIME_RE.test(String(at || ''))) return null;
    const [h, mi] = String(at).split(':').map(Number);
    return h * 60 + mi;
  };

  /* 기록이 어느 칸인지 — 칸을 눌러 남긴 기록은 그 칸, 아니면 먹은 시각으로 */
  function slotOfRec(rec) {
    if (rec && isSlot(rec.slot)) return rec.slot;
    const min = slotMin(rec && rec.at);
    if (min == null) return null;
    if (min >= SLOTS[0].from && min <= SLOTS[0].to) return 'morning';
    if (min >= SLOTS[1].from && min <= SLOTS[1].to) return 'lunch';
    return 'dinner';
  }

  /* 그 묶음(이름이 같은 약들)·그 날의 기록을 아침·점심·저녁 칸으로 나눈다
   * (v2.4 칸 경계) 같은 칸에 두 번이면 둘 다 */
  function slotGroups(ids, dateKey) {
    const out = { morning: [], lunch: [], dinner: [] };
    const list = Array.isArray(ids) ? ids : [ids];
    list.forEach((medId) => {
      if (!medId) return;
      medRecords(medId).forEach((r) => {
        if (r.d !== dateKey) return;
        const k = slotOfRec(r);
        if (k) out[k].push(Object.assign({ medId }, r));
      });
    });
    SLOT_KEYS.forEach((k) => out[k].sort((a, b) => (recMsOf(a) || 0) - (recMsOf(b) || 0)));
    return out;
  }

  function checkIcon() {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', '17');
    svg.setAttribute('height', '17');
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '3');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    const path = document.createElementNS(ns, 'path');
    path.setAttribute('d', 'M4.5 12.5 9.5 17.5 19.5 7');
    svg.appendChild(path);
    return svg;
  }

  function renderPrnChips(selected) {
    const frag = document.createDocumentFragment();
    const selKey = selected ? selected.key : null;
    prnGroups().forEach((g) => {
      const on = g.key === selKey;
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip' + (on ? ' on' : '');
      b.dataset.prnMed = g.repId;
      b.dataset.prnKey = g.key;
      b.textContent = g.name;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (g.ids.length > 1) b.setAttribute('aria-label', `${g.name} (같은 이름 약 ${g.ids.length}개 합쳐서 보기)`);
      frag.appendChild(b);
    });
    const add = document.createElement('button');
    add.type = 'button';
    add.className = 'chip prn-add';
    add.dataset.prnAdd = '1';
    add.textContent = '＋ 약 추가';
    add.setAttribute('aria-label', '어쩌다 먹는 약 추가');
    frag.appendChild(add);
    el.prnMedChips.replaceChildren(frag);
  }

  function renderSlots(group, key) {
    const groups = group ? slotGroups(group.ids, key) : { morning: [], lunch: [], dinner: [] };
    const frag = document.createDocumentFragment();
    SLOTS.forEach((slot) => {
      const recs = groups[slot.key];
      const last = recs.length ? recs[recs.length - 1] : null;
      const done = recs.length > 0;
      const time = last && last.at ? fmtTime(last.at) : '';

      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'slot' + (done ? ' is-done' : '');
      b.dataset.slot = slot.key;
      b.setAttribute('aria-pressed', done ? 'true' : 'false');
      b.setAttribute('aria-label', done
        ? `${slot.label} ${recs.length}회${time ? ` ${time}` : ''} 기록됨 · 눌러서 고치기`
        : `${slot.label} 미복용 · 누르면 지금 시각으로 기록`);

      const mark = document.createElement('span');
      mark.className = 'slot-mark';
      mark.setAttribute('aria-hidden', 'true');
      if (done) mark.appendChild(checkIcon());

      const name = document.createElement('span');
      name.className = 'slot-name';
      name.textContent = slot.label;

      const sub = document.createElement('span');
      sub.className = 'slot-sub';
      if (done) {
        const bits = [];
        if (recs.length > 1) bits.push(`${recs.length}회`);
        bits.push(time || '기록');
        sub.textContent = bits.join(' · ');
      } else {
        sub.textContent = '누르면 기록';
      }

      b.appendChild(mark);
      b.appendChild(name);
      b.appendChild(sub);
      frag.appendChild(b);
    });
    el.slotRow.replaceChildren(frag);
    return groups;
  }

  function renderHero() {
    const mode = heroMode();
    const key = todayISO();
    el.todayLabel.textContent = fmtDateLong(new Date());
    el.prnTodayLabel.textContent = fmtDateLong(new Date());

    [[el.modeDaily, 'daily'], [el.modePrn, 'prn']].forEach(([btn, m]) => {
      if (!btn) return;
      const on = mode === m;
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    el.heroDaily.hidden = mode !== 'daily';
    el.heroPrn.hidden = mode !== 'prn';

    const med = heroMed();
    const rec = heroRecord(key);
    el.doseCard.classList.remove('is-none', 'is-done', 'is-prn');

    if (mode === 'daily') {
      if (!med) {
        el.doseCard.classList.add('is-none');
        el.doseAction.hidden = false;
        el.doseDone.hidden = true;
        el.takeBtn.hidden = true;
        el.heroAddBtn.hidden = false;
        el.doseStatus.textContent = '등록된 매일 약이 없어요';
        el.doseMeta.textContent = `${WHO[active]} · 약을 담으면 여기서 한 번에 기록해요`;
        el.doseHint.textContent = '「정기 복용 약」으로 담으면 원터치 버튼이 생겨요';
        return;
      }

      el.takeBtn.hidden = false;
      el.heroAddBtn.hidden = true;
      el.takeBtn.querySelector('.take-label').textContent = `오늘 ${med.name} 먹었어요`;

      if (rec) {
        el.doseCard.classList.add('is-done');
        el.doseAction.hidden = true;
        el.doseDone.hidden = false;
        el.doseStatus.textContent = '오늘 몫 챙겼어요';
        el.doseMeta.textContent = `${rec.dose || '용량 미입력'} · ${fmtQty(rec.qty, rec.unit)}`;
        el.doneTime.textContent = rec.at ? `${fmtTime(rec.at)}에 기록했어요` : '오늘 기록했어요';
      } else {
        el.doseAction.hidden = false;
        el.doseDone.hidden = true;
        el.doseStatus.textContent = '아직 안 먹었어요';
        el.doseMeta.textContent = `${med.dose || '용량 미입력'} · ${fmtQty(med.qty, med.unit)}`;
        el.doseHint.textContent = '누르면 오늘 복용이 기록돼요';
      }
      return;
    }

    /* ── 어쩌다 먹는 약 ── */
    el.doseCard.classList.add('is-prn');
    el.prnWho.textContent = WHO[active];
    const group = prnGroup();
    const prnMed = group ? (state.meds[group.repId] || null) : null;
    renderPrnChips(group);
    const groups = renderSlots(group, key);

    if (!prnMed) {
      el.prnStatus.textContent = '어쩌다 먹는 약이 없어요';
      el.prnMeta.textContent = `${WHO[active]} · 아플 때 먹는 약을 담아 두세요`;
      el.prnHint.textContent = '＋ 약 추가로 아플 때 먹는 약을 담으면 아침·점심·저녁으로 챙겨요';
      return;
    }

    const doneCount = SLOT_KEYS.filter((k) => groups[k].length).length;
    const todayCount = SLOT_KEYS.reduce((n, k) => n + groups[k].length, 0);
    el.prnStatus.textContent = doneCount === 0
      ? '아직 안 챙겼어요'
      : (doneCount >= 3 ? '오늘 세 번 다 챙겼어요' : `${doneCount}번 챙겼어요`);
    el.prnMeta.textContent = `${prnMed.dose || '용량 미입력'} · ${fmtQty(prnMed.qty, prnMed.unit)}${todayCount ? ` · 오늘 ${todayCount}회` : ''}`;
    el.prnHint.textContent = '칸을 누르면 지금 시각으로 기록해요 · 다시 누르면 시각을 고치거나 지울 수 있어요';
    if (doneCount >= 3) el.doseCard.classList.add('is-done');
  }

  /* 어쩌다 약 칸을 눌렀을 때 — 비었으면 지금 시각으로 바로 기록, 차 있으면 그 기록을 연다 */
  function tapPrnSlot(slotKey) {
    if (!isSlot(slotKey)) return;
    const group = prnGroup();
    const med = group ? (state.meds[group.repId] || null) : null;
    if (!med) {
      openMedSheet(null, { kind: 'occasional' });
      showToast(`${WHO[active]} · 아플 때 먹는 약을 먼저 담아 주세요`);
      return;
    }
    const key = todayISO();
    const recs = slotGroups(group.ids, key)[slotKey];
    if (recs.length) {
      const last = recs[recs.length - 1];
      openLogSheet(last.medId, { date: key, logId: last.id });
      return;
    }
    /* 같은 이름 약이 여럿이면 그중 가장 최근에 쓴(없으면 마지막에 담은) 약으로 저장한다 */
    const rec = addLog(med, {
      d: key,
      at: nowHM(),
      dose: med.dose,
      qty: med.qty,
      unit: med.unit,
      memo: '',
      slot: slotKey
    });
    renderAll();
    /* 지금이 그 칸 시간대가 아니면(아침을 오후에 누른 경우) 시각을 고칠 수 있다고 알려 준다 */
    const offSlot = slotOfRec({ at: nowHM() }) !== slotKey;
    showToast(offSlot
      ? `${SLOT_LABEL[slotKey]} ${med.name} 기록했어요 · 시각은 눌러서 고쳐요`
      : `${SLOT_LABEL[slotKey]} ${med.name} 기록했어요`, {
      action: {
        label: '되돌리기',
        run: () => {
          removeLog(med, rec.id);
          renderAll();
          showToast('기록을 지웠어요');
        }
      }
    });
  }

  function todayStatsLine() {
    const recs = dayRecords(todayISO());
    if (!recs.length) return '아직 기록이 없어요';
    const last = recs[recs.length - 1];
    const when = last.at ? `${stampOf(last)} (${agoText(last)})` : fmtMD(last.d);
    const names = [...new Set(recs.map((r) => recName(r)))];
    const who = names.length > 2 ? `${names.slice(0, 2).join(', ')} 외 ${names.length - 2}` : names.join(', ');
    return `오늘 ${recs.length}번 · ${who} · 마지막 ${when}`;
  }

  function renderToday() {
    const key = todayISO();
    const recs = dayRecords(key);
    el.todaySum.textContent = todayStatsLine();

    const frag = document.createDocumentFragment();
    if (el.todayNote) el.todayNote.hidden = recs.length === 0;
    if (!recs.length) {
      const p = document.createElement('p');
      p.className = 'empty-note';
      p.textContent = '‘＋ 기록’을 누르면 오늘 먹은 약을 남길 수 있어요.';
      frag.appendChild(p);
    } else {
      recs.slice().reverse().forEach((rec) => {
        frag.appendChild(logRow(rec, { showDate: false }));
      });
    }
    el.todayLogList.replaceChildren(frag);
  }

  /* 최근 24시간 안에 먹은 약 — 어제·오늘 기록을 한 줄로, 24시간이 지나면 자동으로 빠진다
   * 「용량 확인」을 켠 약만 이 카드에 올린다(끈 약은 오늘 먹은 약·달력에만 남는다) */
  function trackedWinRecs(whenMs) {
    return windowRecs(null, whenMs).filter((r) => isTracked(r.medId));
  }

  function anyTracked() {
    return Object.keys(state.meds).some((id) => isTracked(id));
  }

  /* ── v2.4 · 같은 이름 약은 medId가 달라도 한 묶음으로 합산 ─────────
   * '타이레놀 500mg'을 두 번 등록해 medId가 둘이어도 최근 24시간 합계에서는
   * 하나의 약처럼 세어 2번 1,000mg으로 보여 준다(공백·대소문자만 정리해 비교).
   */
  function normName(name) {
    return String(name == null ? '' : name).trim().replace(/\s+/g, ' ').toLowerCase();
  }

  function winGroups(recs) {
    const map = new Map();
    recs.forEach((r) => {
      const key = normName(recName(r)) || '이름 없음';
      let g = map.get(key);
      if (!g) {
        g = { key, name: recName(r), recs: [], ids: [] };
        map.set(key, g);
      }
      g.recs.push(r);
      if (g.ids.indexOf(r.medId) === -1) g.ids.push(r.medId);
    });

    return [...map.values()].map((g) => {
      const arr = g.recs.slice().sort((a, b) => (recMsOf(a) || 0) - (recMsOf(b) || 0));
      const mg = roundMg(arr.reduce((s, r) => s + mgOf(r), 0));
      const max = g.ids.reduce((m, id) => {
        const med = state.meds[id];
        return Math.max(m, med && finite(med.maxDayMg) ? med.maxDayMg : 0);
      }, 0);
      const firstMs = recMsOf(arr[0]);
      return {
        key: g.key,
        ids: g.ids,
        name: g.name,
        count: arr.length,
        mg,
        max,
        first: arr[0],
        expires: firstMs == null ? null : firstMs + DAY_MS,
        over: max > 0 && mg > max
      };
    }).sort((a, b) => (recMsOf(a.first) || 0) - (recMsOf(b.first) || 0));
  }

  /* 요약줄 바로 아래 합계 바 — 한눈에 들어오는 24시간 총합 + 약별 한 줄 */
  function renderWinBar(groups) {
    if (!groups.length) {
      el.winBar.hidden = true;
      el.winBar.classList.remove('is-over');
      el.winBarTotal.textContent = '';
      el.winBarTotal.classList.remove('is-count');
      el.winBarBody.replaceChildren();
      return;
    }

    const everyMg = groups.every((g) => g.mg > 0);
    const totalMg = roundMg(groups.reduce((s, g) => s + g.mg, 0));
    el.winBarTotal.textContent = everyMg
      ? fmtMg(totalMg)
      : (groups.length === 1 ? `${groups[0].count}번` : `${groups.length}종`);
    el.winBarTotal.classList.toggle('is-count', !everyMg);
    el.winBar.classList.toggle('is-over', groups.some((g) => g.over));

    const frag = document.createDocumentFragment();
    groups.forEach((g) => {
      const row = document.createElement('div');
      row.className = 'win-bar-row' + (g.over ? ' over' : '');

      const main = document.createElement('p');
      main.className = 'win-bar-main';
      const name = document.createElement('span');
      name.className = 'win-bar-name';
      name.textContent = g.name;
      main.appendChild(name);
      /* 여러 종류일 때만 줄마다 그 약의 합계를 오른쪽에 (한 종류면 위 큰 숫자와 같음) */
      if (groups.length > 1) {
        const amt = document.createElement('span');
        amt.className = 'win-bar-amt';
        amt.textContent = g.mg > 0 ? fmtMg(g.mg) : `${g.count}번`;
        main.appendChild(amt);
      }
      row.appendChild(main);

      const bits = [`${g.count}번`];
      if (g.max > 0) bits.push(g.over ? `하루 ${fmtMg(g.max)} 넘었어요` : `하루 ${fmtMg(g.max)} 이내`);
      const sub = document.createElement('p');
      sub.className = 'win-bar-sub';
      sub.textContent = bits.join(' · ');
      row.appendChild(sub);
      frag.appendChild(row);
    });
    el.winBarBody.replaceChildren(frag);
    el.winBar.hidden = false;
  }

  function renderWin() {
    const now = Date.now();
    const recs = trackedWinRecs(now);

    /* v2.8 · 헤더와 합계 바는 늘 보이고, 개별 기록·약별 리셋 안내는 접어 둔다 */
    const hasRecs = recs.length > 0;
    if (el.winToggle) {
      el.winToggle.hidden = !hasRecs;
      el.winToggle.setAttribute('aria-expanded', hasRecs && winOpen ? 'true' : 'false');
      if (el.winToggleText) {
        el.winToggleText.textContent = hasRecs && winOpen ? '상세 내역 접기' : `상세 내역 ${recs.length}건 보기`;
      }
    }
    if (el.winDetail) el.winDetail.hidden = hasRecs ? !winOpen : false;

    const frag = document.createDocumentFragment();
    if (!recs.length) {
      const p = document.createElement('p');
      p.className = 'empty-note';
      p.textContent = anyTracked()
        ? '24시간 안에 먹은 기록이 없어요. 새로 먹으면 여기에 쌓여요.'
        : '「용량 확인」을 켠 약이 없어요. 내 약에서 켜면 이 카드에 24시간 합산돼요.';
      frag.appendChild(p);
      el.winSum.textContent = anyTracked() ? '아직 없어요' : '용량 확인 켠 약만 보여요';
    } else {
      recs.slice().reverse().forEach((rec) => {
        frag.appendChild(logRow(rec, { showDate: true, nowMs: now }));
      });
      const last = recs[recs.length - 1];
      el.winSum.textContent = `${recs.length}건 · 마지막 ${stampOf(last, now)} (${agoText(last)})`;
    }
    el.winLogList.replaceChildren(frag);
    const groups = winGroups(recs);
    renderWinBar(groups);
    renderWinTotals(groups, now);
  }

  /* 약별 최근 24시간 합계 + 언제 리셋되는지 (이름이 같으면 한 줄로 합쳐서) */
  function renderWinTotals(rows, nowMs) {

    if (!rows.length) {
      el.winTotals.hidden = true;
      el.winTotals.replaceChildren();
      return;
    }

    const frag = document.createDocumentFragment();
    rows.forEach((x) => {
      const over = x.max > 0 && x.mg > x.max;
      const wrap = document.createElement('div');
      wrap.className = 'total-row' + (over ? ' over' : '');

      const main = document.createElement('p');
      main.className = 'total-main';
      main.textContent = `${x.name} · 최근 24시간 ${x.count}번${x.mg ? ` ${fmtMg(x.mg)}` : ''}`;
      wrap.appendChild(main);

      const bits = [];
      if (x.max > 0) bits.push(over ? `하루 ${fmtMg(x.max)} 넘었어요` : `하루 ${fmtMg(x.max)} 이내`);
      const firstMs = recMsOf(x.first);
      const resetBits = [];
      if (firstMs != null) {
        const expires = firstMs + DAY_MS;
        if (expires > nowMs) {
          const mg = mgOf(x.first);
          resetBits.push(`${leftText(expires - nowMs)} 뒤(${expiryText(expires, nowMs)})${mg ? ` ${fmtMg(mg)}` : ''} 리셋`);
        }
      }
      /* 한도를 한 줄, 리셋 안내를 또 한 줄로 나눠 단어가 줄 끝에서 쪼개지지 않게 한다 */
      [bits.join(' · '), resetBits.join(' · ')].filter(Boolean).forEach((line) => {
        const sub = document.createElement('p');
        sub.className = 'total-sub';
        sub.textContent = line;
        wrap.appendChild(sub);
      });
      frag.appendChild(wrap);
    });
    el.winTotals.hidden = false;
    el.winTotals.replaceChildren(frag);
  }

  function logRow(rec, opts = {}) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'log-row';
    btn.dataset.med = rec.medId;
    btn.dataset.log = rec.id;
    btn.dataset.date = rec.d;

    const dot = document.createElement('span');
    dot.className = 'log-dot' + (rec.medId === HAIR ? ' hair' : '');
    dot.setAttribute('aria-hidden', 'true');

    const main = document.createElement('span');
    main.className = 'log-main';
    const name = document.createElement('span');
    name.className = 'log-name';
    name.textContent = recName(rec);
    const dose = document.createElement('span');
    dose.className = 'log-dose';
    dose.textContent = `${rec.dose || '용량 미입력'} · ${fmtQty(rec.qty, rec.unit)}`;
    main.appendChild(name);
    main.appendChild(dose);
    if (rec.memo) {
      const memo = document.createElement('span');
      memo.className = 'log-memo';
      memo.textContent = rec.memo;
      main.appendChild(memo);
    }

    const nowMs = opts.nowMs == null ? Date.now() : opts.nowMs;
    const time = document.createElement('span');
    time.className = 'log-time';
    time.textContent = opts.showDate
      ? stampOf(rec, nowMs)
      : (rec.at && recTime(rec.d, rec.at) ? clockText(recTime(rec.d, rec.at)) : '시각 없음');
    const ago = document.createElement('small');
    ago.textContent = rec.at ? agoText(rec) : '';
    if (ago.textContent) time.appendChild(ago);

    btn.appendChild(dot);
    btn.appendChild(main);
    btn.appendChild(time);
    btn.setAttribute('aria-label', `${recName(rec)} ${rec.dose} ${fmtQty(rec.qty, rec.unit)} ${stampOf(rec, nowMs)} 수정`);
    return btn;
  }

  function medStatText(med) {
    const now = Date.now();
    const all = medRecords(med.id);
    const last = all[all.length - 1];

    /* 원터치 카드에 올라간 약은 날짜(오늘) 기준 그대로 */
    if (med.id === heroId()) {
      const today = heroRecord(todayISO());
      if (today) {
        return today.at
          ? `오늘 복용 · ${stampOf(today, now)} (${agoText(today)})`
          : '오늘 복용 완료';
      }
      return last ? `오늘 아직 · 마지막 ${stampOf(last, now)}` : '오늘 아직';
    }

    /* 「용량 확인」을 끈 약은 마지막 복용만 */
    if (!med.trackDose) {
      return last ? `마지막 ${stampOf(last, now)} (${agoText(last)})` : '기록 없음';
    }

    /* 용량을 확인하는 약은 최근 24시간 합산 */
    const recs = windowRecs(med.id, now);
    if (!recs.length) {
      return last ? `최근 24시간 기록 없음 · 마지막 ${stampOf(last, now)}` : '기록 없음';
    }
    const mg = recs.reduce((s, r) => s + mgOf(r), 0);
    const parts = [`최근 24시간 ${recs.length}번${mg ? ` ${fmtMg(mg)}` : ''}`];
    parts.push(`마지막 ${agoText(recs[recs.length - 1])}`);
    return parts.join(' · ');
  }

  function medLastMs(medId) {
    const arr = medRecords(medId);
    const last = arr.length ? arr[arr.length - 1] : null;
    return last ? (recMsOf(last) || 0) : null;
  }

  /* v2.8 · 최근에 먹은 약이 맨 위 — 기록이 없는 약은 담은 순서대로 아래에 */
  function medListIds() {
    return Object.keys(state.meds)
      .filter((id) => state.meds[id])
      .map((id, i) => ({ id, i, ms: medLastMs(id) }))
      .sort((a, b) => {
        if (a.ms == null && b.ms == null) return a.i - b.i;
        if (a.ms == null) return 1;
        if (b.ms == null) return -1;
        if (a.ms !== b.ms) return b.ms - a.ms;
        return a.i - b.i;
      })
      .map((x) => x.id);
  }

  /* v2.9 · 같은 이름·같은 종류의 약은 목록에서도 한 줄만 (데이터가 이미 합쳐져 있지만
   * 백업·예전 데이터로 다시 생겨도 두 줄로 보이지 않게 한 번 더 막아 둔다)
   */
  function medRowIds() {
    const seen = new Map();
    const rows = [];
    medListIds().forEach((id) => {
      const med = state.meds[id];
      if (!med) return;
      const key = medMergeKey(med);
      if (seen.has(key)) {
        seen.get(key).ids.push(id);
        return;
      }
      const row = { id, ids: [id] };
      seen.set(key, row);
      rows.push(row);
    });
    return rows.map((row) => {
      if (row.ids.length < 2) return row.id;
      const rep = prnRepMedOf(row.ids) || state.meds[row.ids[0]];
      return rep ? rep.id : row.id;
    });
  }

  function renderMeds() {
    const hid = heroId();
    const ids = medRowIds();
    const total = ids.length;

    /* v2.8 · 목록은 접어 두고(기본 접힘), 헤더의 버튼으로 펼친다 */
    if (el.medsToggle) {
      el.medsToggle.hidden = total === 0;
      el.medsToggle.setAttribute('aria-expanded', total > 0 && medsOpen ? 'true' : 'false');
      if (el.medsToggleText) {
        const label = active === 'wife' ? '아내 약' : '내 약';
        el.medsToggleText.textContent = medsOpen ? '목록 접기' : `${label} ${total}종 보기`;
      }
    }
    el.medList.hidden = total > 0 ? !medsOpen : false;
    if (el.medsFoot) el.medsFoot.hidden = total > 0 ? !medsOpen : false;

    const frag = document.createDocumentFragment();

    ids.forEach((id) => {
      const med = state.meds[id];
      if (!med) return;
      const wrap = document.createElement('div');
      wrap.className = 'med-row' + (id === hid ? ' is-hero' : '');

      const main = document.createElement('button');
      main.type = 'button';
      main.className = 'med-main';
      main.dataset.med = id;

      const line1 = document.createElement('span');
      line1.className = 'med-line1';
      const name = document.createElement('span');
      name.className = 'med-name';
      name.textContent = med.name;
      line1.appendChild(name);
      const tag = document.createElement('span');
      tag.className = 'tag' + (med.kind === 'daily' ? ' daily' : '');
      tag.textContent = med.kind === 'daily' ? '매일' : '어쩌다';
      line1.appendChild(tag);
      if (id === hid) {
        const base = document.createElement('span');
        base.className = 'tag basic';
        base.textContent = med.kind === 'daily' ? '원터치' : '기본';
        line1.appendChild(base);
      }
      if (med.trackDose) {
        const tr = document.createElement('span');
        tr.className = 'tag track';
        tr.textContent = '용량';
        line1.appendChild(tr);
      }

      const line2 = document.createElement('span');
      line2.className = 'med-line2';
      line2.textContent = `${med.dose || '용량 미입력'} · ${fmtQty(med.qty, med.unit)}`;

      const line3 = document.createElement('span');
      line3.className = 'med-line3';
      line3.textContent = medStatText(med);

      main.appendChild(line1);
      main.appendChild(line2);
      main.appendChild(line3);

      const recBtn = document.createElement('button');
      recBtn.type = 'button';
      recBtn.className = 'med-rec';
      recBtn.dataset.rec = id;
      recBtn.textContent = '＋ 기록';
      recBtn.setAttribute('aria-label', `${med.name} 복용 기록 추가 (먹은 시각 적기)`);

      wrap.appendChild(main);
      wrap.appendChild(recBtn);
      frag.appendChild(wrap);
    });

    if (!ids.length) {
      const p = document.createElement('p');
      p.className = 'empty-note';
      p.textContent = '아직 담은 약이 없어요 · ＋ 약 추가로 담아 주세요.';
      frag.appendChild(p);
    }
    el.medList.replaceChildren(frag);
    el.medsSub.textContent = total === 0
      ? '＋ 약 추가로 먹는 약을 담아 주세요'
      : (total > 1 ? `${total}종 · 먹는 약마다 용량을 적어 두세요` : '먹는 약마다 용량을 적어 두세요');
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
    const heroName = heroMed() ? heroMed().name : null;
    if (el.lgHero) {
      el.lgHero.textContent = heroName || '매일 약';
      el.lgHero.classList.toggle('off', !heroName);
    }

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
      const others = Object.keys(state.logs).some((medId) => (state.logs[medId] || []).some((r) => r.d === key));
      const isToday = date.getTime() === today.getTime();
      const future = date.getTime() > today.getTime();
      const dow = date.getDay();

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'cal-day'
        + (taken ? ' taken' : '')
        + (others ? ' has-other' : '')
        + (isToday ? ' today' : '')
        + (future ? ' future' : '')
        + (dow === 0 ? ' sun' : '')
        + (dow === 6 ? ' sat' : '');
      if (future) btn.disabled = true;
      btn.dataset.date = key;
      btn.setAttribute('aria-pressed', taken ? 'true' : 'false');
      btn.setAttribute('aria-label', `${m + 1}월 ${d}일${isToday ? ' 오늘' : ''}${taken && heroName ? ` · ${heroName} 복용` : ''}${others ? ' · 다른 약 기록' : ''}${future ? ' · 아직 오지 않음' : ''}`);

      const inner = document.createElement('span');
      inner.className = 'cal-d';
      inner.textContent = String(d);
      btn.appendChild(inner);
      if (others) {
        const dot = document.createElement('span');
        dot.className = 'cal-dot';
        dot.setAttribute('aria-hidden', 'true');
        btn.appendChild(dot);
      }
      frag.appendChild(btn);
    }
    el.calGrid.replaceChildren(frag);
  }

  function renderBackupInfo() {
    if (!el.backupInfo) return;
    const line = (p, label) => {
      const days = Object.keys(p.doses).length;
      const others = Object.keys(p.logs).reduce((n, id) => n + (p.logs[id] || []).length, 0);
      const meds = Object.keys(p.meds).length;
      if (!days && !others && !meds) return `${label} : 기록 없음`;
      const hid = p.dailyMedId && p.meds[p.dailyMedId] ? p.dailyMedId : null;
      const heroName = hid ? p.meds[hid].name : '매일 약';
      return `${label} : ${heroName} ${days}일 · 다른 약 ${others}건 · 약 ${meds}종`;
    };
    el.backupInfo.textContent = `${line(profiles.me, '나')}\n${line(profiles.wife, '아내')}`;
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
    node.style.zIndex = String(100 + overlays.length * 2);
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
      if (overlays.indexOf(node) === -1) {
        node.hidden = true;
        node.style.zIndex = '';
      }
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

  /* ── 약 추가·수정 ───────────────────────── */
  let medForm = { id: null, maxDayMg: null, minGapH: null, trackDose: false, first: false };

  function renderPresetChips() {
    const frag = document.createDocumentFragment();
    PRESETS.forEach((preset) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.dataset.preset = preset.key;
      b.textContent = preset.name;
      frag.appendChild(b);
    });
    el.medPresets.replaceChildren(frag);

    const dfrag = document.createDocumentFragment();
    ['500mg', '650mg', '200mg', '1mg', '0.5mg'].forEach((d) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.dataset.dose = d;
      b.textContent = d;
      dfrag.appendChild(b);
    });
    el.medDosePresets.replaceChildren(dfrag);
  }

  function setMedKind(kind) {
    el.medKind.querySelectorAll('.seg-btn').forEach((b) => {
      const on = b.dataset.kind === kind;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    renderFirstPreview();
  }

  function currentMedKind() {
    const on = el.medKind.querySelector('.seg-btn.on');
    return on ? on.dataset.kind : 'occasional';
  }

  /* ── 「용량 확인」 토글 바 ───────────────────────── */
  function setTrack(on) {
    medForm.trackDose = Boolean(on);
    el.medTrack.classList.toggle('on', medForm.trackDose);
    el.medTrack.setAttribute('aria-checked', medForm.trackDose ? 'true' : 'false');
    el.medTrackBar.classList.toggle('on', medForm.trackDose);
    el.medDoseZone.classList.toggle('is-track', medForm.trackDose);
    renderTrackInfo();
  }

  function renderTrackInfo() {
    if (!medForm.trackDose) {
      el.medTrackInfo.hidden = true;
      el.medTrackInfo.textContent = '';
      return;
    }
    const bits = [];
    if (medForm.maxDayMg) bits.push(`하루 ${fmtMg(medForm.maxDayMg)} 이내`);
    if (medForm.minGapH) bits.push(`${medForm.minGapH}시간 간격`);
    el.medTrackInfo.hidden = false;
    el.medTrackInfo.textContent = bits.length
      ? `최근 24시간을 세어 ${bits.join(' · ')}인지 알려 드려요`
      : '최근 24시간 합계를 세고, 마지막 복용에서 24시간이 지나면 저절로 빼 드려요';
  }

  /* ── 「첫 복용도 바로 기록」 (약 추가 시트) ─────────────────
   * 새 약을 담으면서 먹은 시각까지 한 번에 남긴다. 약만 미리 담고 싶으면 토글을 끄면 된다.
   */
  function firstDateValue() {
    return DATE_RE.test(el.medFirstDate.value) ? el.medFirstDate.value : todayISO();
  }

  function renderFirstPreview() {
    if (!medForm.first) {
      el.medFirstPreview.textContent = '';
      return;
    }
    const date = firstDateValue();
    const at = TIME_RE.test(el.medFirstInput.value) ? el.medFirstInput.value : '';
    const dose = str(el.medDose.value, 20);
    const qty = readQtyInput(el.medQty);
    const unit = UNITS.indexOf(el.medUnit.value) !== -1 ? el.medUnit.value : '알';
    const bits = [`저장하면 ${fmtMD(date)}${at ? ` ${fmtTime(at)}` : ''} · ${dose || '용량 미입력'} ${fmtQty(qty, unit)} 기록`];
    el.medFirstPreview.textContent = bits.join(' · ');
  }

  function syncFirstTime() {
    const at = el.medFirstInput.value;
    el.medFirstBig.textContent = TIME_RE.test(at) ? fmtTime(at) : '시각 없음';
    const date = firstDateValue();
    const hm = TIME_RE.test(at) ? at.split(':').map(Number) : null;
    const now = new Date();
    const nowMin = now.getHours() * 60 + now.getMinutes();
    el.medFirstChips.querySelectorAll('.chip').forEach((b) => {
      const back = Number(b.dataset.min) || 0;
      const on = Boolean(hm) && date === todayISO() && nowMin - (hm[0] * 60 + hm[1]) === back;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    renderFirstPreview();
  }

  function setFirstTime(dateKey, at) {
    el.medFirstDate.value = DATE_RE.test(dateKey || '') ? dateKey : todayISO();
    el.medFirstInput.value = TIME_RE.test(at || '') ? at : '';
    syncFirstTime();
  }

  function setFirst(on) {
    medForm.first = Boolean(on);
    el.medFirst.classList.toggle('on', medForm.first);
    el.medFirst.setAttribute('aria-checked', medForm.first ? 'true' : 'false');
    el.medFirstBar.classList.toggle('on', medForm.first);
    el.medFirstTime.hidden = !medForm.first;
    renderDupNote();
    el.medFirstSub.textContent = medForm.first
      ? '저장할 때 먹은 시각까지 함께 기록해요 · 약만 담으려면 꺼 두세요'
      : '지금 먹었으면 켜서 먹은 시각까지 함께 저장해요';
    if (medForm.first) {
      syncFirstTime();
      /* 펼친 시각 칸이 화면 밖이면 시트 안에서만 부드럽게 보이게 (본문 스크롤은 잠겨 있음) */
      requestAnimationFrame(() => {
        try { el.medFirstTime.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (_) { /* ignore */ }
      });
    } else {
      el.medFirstPreview.textContent = '';
    }
  }

  /* '지금'·'30분 전' — 시각과 날짜를 함께 맞춘다(자정을 넘기면 어제) */
  function firstQuickTime(min) {
    const d = new Date(Date.now() - min * 60000);
    setFirstTime(iso(d), `${pad(d.getHours())}:${pad(d.getMinutes())}`);
  }

  function nudgeFirstTime(deltaMin) {
    const date = firstDateValue();
    const at = TIME_RE.test(el.medFirstInput.value) ? el.medFirstInput.value : nowHM();
    const base = recTime(date, at) || new Date();
    const d = new Date(base.getTime() + deltaMin * 60000);
    if (iso(d) > todayISO()) {
      showToast('지금보다 뒤 시각으로는 적을 수 없어요');
      return;
    }
    setFirstTime(iso(d), `${pad(d.getHours())}:${pad(d.getMinutes())}`);
  }

  /* v2.8 · 같은 이름 약이 이미 있으면 새로 담지 않는다
   * — 저장하면 새 약을 만들지 않고, 「첫 복용도 바로 기록」을 켰을 때만 기존 약에 복용을 더한다.
   */
  function findMedByName(name, exceptId) {
    const key = normName(name);
    if (!key) return null;
    const id = Object.keys(state.meds).find((x) => x !== exceptId && normName(state.meds[x].name) === key);
    return id ? state.meds[id] : null;
  }

  function renderDupNote() {
    const hit = findMedByName(el.medName.value, medForm.id);
    if (!hit) {
      el.medDupNote.hidden = true;
      el.medDupNote.textContent = '';
      return;
    }
    el.medDupNote.hidden = false;
    el.medDupNote.textContent = medForm.first
      ? `이미 「${hit.name}」이(가) ${active === 'wife' ? '아내 약' : '내 약'}에 있어요 · 새로 담지 않고 기존 약에 이번 복용만 기록해요`
      : `이미 「${hit.name}」이(가) ${active === 'wife' ? '아내 약' : '내 약'}에 있어요 · 저장해도 새로 담지 않아요`;
  }

  function openMedSheet(medId, opts = {}) {
    const existing = medId ? state.meds[medId] : null;
    const isHair = medId === HAIR;
    medForm = {
      id: medId || null,
      maxDayMg: existing && existing.maxDayMg != null ? existing.maxDayMg : null,
      minGapH: existing && existing.minGapH != null ? existing.minGapH : null,
      trackDose: Boolean(existing && existing.trackDose),
      first: false
    };
    el.medWho.textContent = existing
      ? (active === 'wife' ? '아내 약 고치기' : '내 약 고치기')
      : (active === 'wife' ? '아내 약에 추가' : '내 약에 추가');

    if (existing) {
      el.medTitle.textContent = isHair ? '기본 약 설정' : '약 수정';
      el.medFirstBox.hidden = true;
      el.medName.value = existing.name;
      el.medDose.value = existing.dose || '';
      el.medQty.value = fmtQtyNum(existing.qty);
      el.medUnit.value = existing.unit || '알';
      el.medMemo.value = existing.memo || '';
      setMedKind(existing.kind || 'daily');
      setTrack(medForm.trackDose);
      /* 기본 약(탈모약)은 매일 먹는 약 자리를 지킨다 — 종류는 바꾸지 않는다 */
      el.medKind.querySelectorAll('.seg-btn').forEach((b) => { b.disabled = isHair; });
      el.medKind.classList.toggle('is-locked', isHair);
      el.medDelete.hidden = isHair;
      el.medLogNote.hidden = isHair;
      el.medHint.textContent = isHair
        ? '기본 약은 첫 화면 맨 위 원터치 버튼과 연결돼요. 지우지는 못하고 설정만 바꿀 수 있어요.'
        : '용량을 적어 두면 오늘 얼마나 먹었는지 자동으로 세어 드려요.';
    } else {
      el.medTitle.textContent = '약 추가';
      el.medFirstBox.hidden = false;
      el.medKind.querySelectorAll('.seg-btn').forEach((b) => { b.disabled = false; });
      el.medKind.classList.remove('is-locked');
      el.medName.value = '';
      el.medDose.value = '';
      el.medQty.value = '1';
      el.medUnit.value = '알';
      el.medMemo.value = '';
      setMedKind(opts.kind === 'daily' ? 'daily' : 'occasional');
      setTrack(false);
      setFirst(false);
      setFirstTime(todayISO(), nowHM());
      el.medDelete.hidden = true;
      el.medLogNote.hidden = true;
      el.medHint.textContent = '지금 먹는 약이면 「첫 복용도 바로 기록」을 켜 두세요. 저장할 때 먹은 시각까지 한 번에 남겨요.';
    }
    renderPresetChips();
    renderDupNote();
    el.medFirstDate.max = todayISO();
    openOverlay(el.medWrap, existing ? null : el.medName);
  }

  function applyPreset(preset) {
    if (preset.custom) {
      el.medName.value = '';
      medForm.maxDayMg = null;
      medForm.minGapH = null;
      setTrack(false);
      if (!medForm.id) setFirst(false);
      renderDupNote();
      el.medName.focus();
      return;
    }
    el.medName.value = preset.name;
    el.medDose.value = preset.dose || '';
    el.medQty.value = String(preset.qty || 1);
    el.medUnit.value = preset.unit || '알';
    el.medMemo.value = preset.memo || '';
    medForm.maxDayMg = preset.maxDayMg || null;
    medForm.minGapH = preset.minGapH || null;
    setMedKind(preset.kind || 'occasional');
    setTrack(preset.trackDose !== false);
    renderDupNote();
    /* 지금 먹을 때 자주 찾는 프리셋은 첫 복용 기록까지 바로 열어 둔다 */
    if (!medForm.id) setFirst(true);
  }

  function saveMedSheet() {
    const name = str(el.medName.value, 30);
    if (!name) {
      showToast('약 이름을 적어 주세요');
      el.medName.focus();
      return;
    }
    const qty = clamp(Math.round((Number(el.medQty.value) || 1) * 2) / 2, 0.5, 99);
    const kind = medForm.id === HAIR ? 'daily' : currentMedKind();
    const data = {
      name,
      kind,
      dose: str(el.medDose.value, 20),
      qty,
      unit: UNITS.indexOf(el.medUnit.value) !== -1 ? el.medUnit.value : '알',
      memo: str(el.medMemo.value, 40),
      trackDose: Boolean(medForm.trackDose)
    };
    if (medForm.maxDayMg) data.maxDayMg = medForm.maxDayMg;
    if (medForm.minGapH) data.minGapH = medForm.minGapH;

    /* 새 약 + 「첫 복용도 바로 기록」 → 약과 복용 기록 1건을 함께 저장 */
    let firstWhen = null;
    if (!medForm.id && medForm.first) {
      const date = firstDateValue();
      if (date > todayISO()) {
        showToast('아직 오지 않은 날이에요');
        el.medFirstDate.focus();
        return;
      }
      firstWhen = { d: date, at: TIME_RE.test(el.medFirstInput.value) ? el.medFirstInput.value : null };
    }
    const editing = Boolean(medForm.id);
    let firstSaved = null;

    /* v2.8 · 이미 같은 이름의 약이 있으면 새로 만들지 않는다 */
    const dupFound = editing ? null : findMedByName(name, null);
    /* 같은 이름 약이 여럿이면 칩에서 보여 준 것과 같은 대표 약에 기록한다 */
    const dupMed = dupFound && dupFound.kind === 'occasional'
      ? (prnRepMedOf(Object.keys(state.meds).filter((id) => normName(state.meds[id].name) === normName(name))) || dupFound)
      : dupFound;
    if (dupMed) {
      if (medForm.first && firstWhen) {
        /* 「첫 복용도 바로 기록」을 켰으면 기존 약에 이번 복용만 더한다 */
        let rec = null;
        let heroRec = false;
        if (state.dailyMedId === dupMed.id) {
          rec = writeHeroDose(firstWhen.d, {
            at: firstWhen.at,
            dose: data.dose || dupMed.dose,
            qty: data.qty,
            unit: data.unit,
            memo: ''
          });
          heroRec = true;
        } else {
          rec = addLog(dupMed, {
            d: firstWhen.d,
            at: firstWhen.at,
            dose: data.dose || dupMed.dose,
            qty: data.qty,
            unit: data.unit,
            memo: ''
          });
        }
        save();
        renderAll();
        closeOverlay(el.medWrap);
        const when = `${fmtMD(firstWhen.d)}${firstWhen.at ? ` ${fmtTime(firstWhen.at)}` : ''}`;
        showToast(`이미 「${dupMed.name}」이(가) 있어 새로 담지 않고 ${when} 복용만 기록했어요`, {
          action: {
            label: '기록 취소',
            run: () => {
              if (!rec) return;
              if (heroRec) deleteHeroDose(firstWhen.d);
              else removeLog(dupMed, rec.id);
              renderAll();
              showToast('기록을 지웠어요');
            }
          }
        });
        return;
      }
      closeOverlay(el.medWrap);
      showToast(`이미 「${dupMed.name}」이(가) ${active === 'wife' ? '아내 약' : '내 약'}에 있어요 · 새로 담지 않았어요`);
      return;
    }

    if (medForm.id) {
      const med = state.meds[medForm.id];
      if (!med) return;
      Object.assign(med, data);
      if (med.id !== HAIR && kind === 'daily') {
        if (!finite(med.stock)) med.stock = null;
        if (!finite(med.cap)) med.cap = 90;
      }
      /* 원터치 카드 약이 「어쩌다 먹는 약」으로 바뀌면 다른 매일 약으로 넘긴다 */
      if (state.dailyMedId === med.id && kind !== 'daily') {
        setHero(pickDailyId(state.meds, null, false));
      }
    } else {
      const id = `m${Date.now().toString(36)}`;
      const med = Object.assign({
        id,
        createdAt: todayISO(),
        stock: null,
        cap: 90,
        refills: []
      }, data);
      if (kind !== 'daily') {
        delete med.stock;
        delete med.cap;
        delete med.refills;
      }
      state.meds[id] = med;
      /* 새로 담은 약이 보이도록 목록을 펼쳐 둔다 */
      medsOpen = true;
      /* 그 프로필에 아직 원터치 카드 약이 없으면 이 매일 약이 그 자리에 올라간다 */
      if (!state.dailyMedId && kind === 'daily') setHero(id);
      if (firstWhen) {
        if (state.dailyMedId === id) {
          const rec = writeHeroDose(firstWhen.d, { at: firstWhen.at, dose: data.dose, qty: data.qty, unit: data.unit, memo: '' });
          firstSaved = { medId: id, logId: rec ? `h:${firstWhen.d}` : null, hero: true };
        } else {
          const rec = addLog(med, { d: firstWhen.d, at: firstWhen.at, dose: data.dose, qty: data.qty, unit: data.unit, memo: '' });
          firstSaved = { medId: id, logId: rec.id, hero: false };
        }
      }
    }

    save();
    renderAll();
    closeOverlay(el.medWrap);
    if (firstSaved && firstWhen) {
      const when = `${fmtMD(firstWhen.d)}${firstWhen.at ? ` ${fmtTime(firstWhen.at)}` : ''}`;
      showToast(`${name} 추가 · ${when} 복용도 기록했어요`, {
        action: {
          label: '기록 취소',
          run: () => {
            const m = state.meds[firstSaved.medId];
            if (!m) return;
            if (firstSaved.hero) deleteHeroDose(firstWhen.d);
            else removeLog(m, firstSaved.logId);
            renderAll();
            showToast('첫 복용 기록을 지웠어요');
          }
        }
      });
      return;
    }
    showToast(editing ? `${name} 설정을 저장했어요` : `${name}을(를) ${active === 'wife' ? '아내 약' : '내 약'}에 담았어요`);
  }

  async function deleteMed() {
    if (!medForm.id || medForm.id === HAIR) return;
    const med = state.meds[medForm.id];
    if (!med) return;
    const count = (state.logs[med.id] || []).length;
    const heroDoses = state.dailyMedId === med.id ? Object.keys(state.doses).length : 0;
    const total = count + heroDoses;
    const ok = await askConfirm({
      title: `${med.name}을(를) 지울까요?`,
      desc: total
        ? `${WHO[active]} 약 목록에서 사라져요. 지난 복용 기록 ${total}건은 달력과 ‘오늘 먹은 약’에 그대로 남고, 그 기록을 누르면 시각·용량을 고치거나 지울 수 있어요.`
        : `${WHO[active]} 약 목록에서 사라져요. 되돌릴 수 없어요.`,
      ok: '지우기',
      danger: true
    });
    if (!ok) return;
    if (state.dailyMedId === med.id) setHero(null);
    delete state.meds[med.id];
    save();
    renderAll();
    closeOverlay(el.medWrap);
    showToast(`${med.name}을(를) 목록에서 지웠어요${total ? ' · 남은 기록은 눌러서 지울 수 있어요' : ''}`);
  }

  /* ── 복용 기록 시트 ───────────────────────── */
  let logTarget = { medId: null, date: null, logId: null };
  /* v2.6 · 「내 약」에서 지운 약의 기록을 고칠 때만 쓰는 임시 약 정보(저장되지 않음) */
  let logGhost = null;

  function logMed() {
    const med = state.meds[logTarget.medId];
    if (med) return med;
    return logGhost && logGhost.id === logTarget.medId ? logGhost : null;
  }

  /* 지운 약의 기록 하나에서 시트에 보여 줄 약 정보를 만든다
   * — 기록에 남아 있는 이름·용량·단위를 그대로 쓰고, 24시간 합산·간격 경고는 켜지 않는다 */
  function ghostMedOf(medId, rec) {
    return {
      id: medId,
      name: rec.name || '지운 약',
      kind: 'occasional',
      dose: rec.dose || '',
      qty: rec.qty != null ? rec.qty : 1,
      unit: rec.unit || '알',
      memo: '',
      trackDose: false,
      deleted: true
    };
  }

  function renderLogPresets(med) {
    const values = [];
    if (med && med.dose) values.push(med.dose);
    ['500mg', '650mg', '200mg', '1mg', '0.5mg'].forEach((v) => {
      if (values.indexOf(v) === -1) values.push(v);
    });
    const frag = document.createDocumentFragment();
    values.slice(0, 6).forEach((v) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.dataset.dose = v;
      b.textContent = v;
      frag.appendChild(b);
    });
    el.logDosePresets.replaceChildren(frag);
  }

  function readQtyInput(input) {
    const n = Number(input.value);
    if (!isFinite(n) || n <= 0) return 1;
    return clamp(Math.round(n * 2) / 2, 0.5, 99);
  }

  /* 입력한 복용 시각 기준 직전 24시간에 먹은 같은 약 기록 */
  function logWindow(med, when, excludeId) {
    const whenMs = when ? when.getTime() : Date.now();
    return medRecords(med.id)
      .filter((r) => r.id !== excludeId)
      .filter((r) => inWindowAt(r, whenMs))
      .sort((a, b) => (recMsOf(a) || 0) - (recMsOf(b) || 0));
  }

  function renderLogWarn() {
    const med = logMed();
    if (!med) {
      el.logWarn.hidden = true;
      el.logTotal.hidden = true;
      return;
    }
    const track = Boolean(med.trackDose);
    const date = DATE_RE.test(el.logDate.value) ? el.logDate.value : todayISO();
    const when = recTime(date, el.logTime.value);
    const mine = { dose: str(el.logDose.value, 20), qty: readQtyInput(el.logQty) };
    const others = logWindow(med, when, logTarget.logId);

    const totalMg = roundMg(others.reduce((s, r) => s + mgOf(r), 0) + mgOf(mine));
    const count = others.length + 1;
    const lines = [];
    let over = false;

    /* 하루 한도 초과 경고는 「용량 확인」을 켠 약만 */
    if (track && med.maxDayMg && totalMg > med.maxDayMg) {
      over = true;
      lines.push(`⚠️ 최근 24시간 총 ${fmtMg(totalMg)} — 하루 ${fmtMg(med.maxDayMg)}을 넘어요`);
    }
    if (med.minGapH && when && others.length) {
      const prev = others[others.length - 1];
      const prevMs = recMsOf(prev);
      if (prevMs != null) {
        const gapH = (when.getTime() - prevMs) / 3600000;
        if (gapH >= 0 && gapH < med.minGapH) {
          lines.push(`⏱ 마지막 ${stampOf(prev)} — ${gapLabel(gapH)} 전 · ${med.minGapH}시간 간격을 두세요`);
        }
      }
    }
    el.logWarn.hidden = lines.length === 0;
    el.logWarn.textContent = lines.join(' · ');
    el.logWarn.classList.toggle('over', over);

    /* 실시간 합계 — 「용량 확인」을 끈 약은 세지 않는다 */
    if (!track) {
      el.logTotal.hidden = true;
      el.logTotal.replaceChildren();
      el.logTotal.classList.remove('over');
      return;
    }

    /* 실시간 합계 — 입력한 시각 기준 최근 24시간 */
    const bits = [];
    if (med.maxDayMg) bits.push(`최근 24시간 ${fmtMg(totalMg)} / 하루 ${fmtMg(med.maxDayMg)}`);
    else if (totalMg > 0) bits.push(`최근 24시간 ${count}번 ${fmtMg(totalMg)}`);
    else bits.push(`최근 24시간 ${count}번`);
    const oldest = others[0];
    if (oldest && when && iso(new Date(recMsOf(oldest))) !== iso(when)) {
      bits.push(`${stampOf(oldest)} 복용 포함`);
    }
    el.logTotal.hidden = false;
    el.logTotal.textContent = bits.join(' · ');
    el.logTotal.classList.toggle('over', over);
  }

  function gapLabel(h) {
    const min = Math.max(0, Math.round(h * 60));
    if (min < 1) return '방금';
    if (min < 60) return `${min}분`;
    const hh = Math.floor(min / 60);
    const mm = min % 60;
    return mm ? `${hh}시간 ${mm}분` : `${hh}시간`;
  }

  /* ── 먹은 시각 고르기 (아이폰에서도 확실한 시간 설정) ───────────────────────── */
  function syncTimeBig() {
    const at = el.logTime.value;
    el.logTimeBig.textContent = TIME_RE.test(at) ? fmtTime(at) : '시각 없음';
    const date = DATE_RE.test(el.logDate.value) ? el.logDate.value : todayISO();
    const hm = TIME_RE.test(at) ? at.split(':').map(Number) : null;
    const now = new Date();
    const nowMin = now.getHours() * 60 + now.getMinutes();
    el.logTimeChips.querySelectorAll('.chip').forEach((b) => {
      const back = Number(b.dataset.min) || 0;
      const on = Boolean(hm) && date === todayISO() && nowMin - (hm[0] * 60 + hm[1]) === back;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  function setLogTime(at) {
    el.logTime.value = TIME_RE.test(at || '') ? at : '';
    syncTimeBig();
  }

  /* '지금'·'30분 전' 같은 빠른 선택 — 시각과 날짜를 함께 맞춘다(자정을 넘기면 어제) */
  function quickLogTime(min) {
    const d = new Date(Date.now() - min * 60000);
    el.logDate.value = iso(d);
    setLogTime(`${pad(d.getHours())}:${pad(d.getMinutes())}`);
    renderLogWarn();
  }

  /* −10분 / ＋10분 — 네이티브 시계를 안 열어도 버튼만으로 고를 수 있게 */
  function nudgeLogTime(deltaMin) {
    const date = DATE_RE.test(el.logDate.value) ? el.logDate.value : todayISO();
    const at = TIME_RE.test(el.logTime.value) ? el.logTime.value : nowHM();
    const base = recTime(date, at) || new Date();
    const d = new Date(base.getTime() + deltaMin * 60000);
    if (iso(d) > todayISO()) {
      showToast('지금보다 뒤 시각으로는 적을 수 없어요');
      return;
    }
    el.logDate.value = iso(d);
    setLogTime(`${pad(d.getHours())}:${pad(d.getMinutes())}`);
    renderLogWarn();
  }

  function openLogSheet(medId, opts = {}) {
    const date = opts.date || todayISO();
    const logId = opts.logId || null;

    let rec = null;
    if (logId) {
      rec = medRecords(medId).find((r) => r.id === logId) || null;
    }

    /* v2.6 · 「내 약」에서 지운 약이라도 그 복용 기록은 눌러서 고치고 지울 수 있다 */
    let med = state.meds[medId] || null;
    if (!med) {
      if (!rec) return;
      med = ghostMedOf(medId, rec);
      logGhost = med;
    } else {
      logGhost = null;
    }
    logTarget = { medId, date, logId };

    el.logTitle.textContent = logId ? '복용 기록 수정' : '복용 기록';
    el.logWho.textContent = `${WHO[active]}의 약`;
    el.logMedName.textContent = med.name;
    const sub = [];
    if (med.deleted) {
      sub.push('내 약에서 지운 약의 기록');
    } else {
      sub.push(med.kind === 'daily' ? '매일 먹는 약' : '어쩌다 먹는 약');
      if (med.id === heroId()) sub.push('원터치');
      if (med.maxDayMg) sub.push(`하루 ${fmtMg(med.maxDayMg)} 넘지 않게`);
      if (med.minGapH) sub.push(`${med.minGapH}시간 간격`);
      if (med.trackDose) sub.push('용량 확인 중');
      if (med.memo) sub.push(med.memo);
    }
    el.logMedSub.textContent = sub.join(' · ');

    el.logDate.value = rec ? rec.d : date;
    el.logDate.max = todayISO();
    setLogTime(rec ? (rec.at || '') : (date === todayISO() ? nowHM() : ''));
    el.logDose.value = rec ? rec.dose : (med.dose || '');
    el.logQty.value = fmtQtyNum(rec ? rec.qty : med.qty);
    el.logUnit.textContent = rec ? (rec.unit || med.unit) : (med.unit || '알');
    el.logMemo.value = rec ? rec.memo : '';
    el.logDelete.hidden = !rec;
    el.logHint.textContent = med.deleted
      ? '내 약 목록에서 지운 약이에요 · 이 복용 기록은 그대로 남아 있어요. 시각·용량을 고치거나 「이 기록 지우기」로 지울 수 있어요.'
      : (!med.trackDose
        ? '이 약은 「용량 확인」을 꺼 두어서 24시간 합산에 넣지 않아요. 먹은 시각·용량 기록은 그대로 남아요.'
        : (med.maxDayMg
          ? '먹은 양을 적어 두면 하루 총량을 넘지 않는지 바로 보여 드려요.'
          : '먹은 양을 적어 두면 다음에 먹기 전에 확인할 수 있어요.'));
    renderLogPresets(med);
    renderLogWarn();
    openOverlay(el.logWrap);
  }

  async function saveLogSheet() {
    const med = logMed();
    if (!med) {
      closeOverlay(el.logWrap);
      return;
    }
    const date = DATE_RE.test(el.logDate.value) ? el.logDate.value : todayISO();
    if (date > todayISO()) {
      showToast('아직 오지 않은 날이에요');
      return;
    }
    const at = TIME_RE.test(el.logTime.value) ? el.logTime.value : null;
    const dose = str(el.logDose.value, 20);
    const qty = readQtyInput(el.logQty);
    const memo = str(el.logMemo.value, 40);

    /* 간격이 짧으면 한 번 더 확인 (입력한 시각 기준 최근 24시간 안의 같은 약) */
    if (med.minGapH && at) {
      const when = recTime(date, at);
      const prev = logWindow(med, when, logTarget.logId).slice(-1)[0];
      const prevMs = prev ? recMsOf(prev) : null;
      if (prev && when && prevMs != null) {
        const gapH = (when.getTime() - prevMs) / 3600000;
        if (gapH >= 0 && gapH < med.minGapH) {
          const ok = await askConfirm({
            title: '한 번 더 기록할까요?',
            desc: `마지막 복용(${stampOf(prev)})에서 ${gapLabel(gapH)} 뒤예요. ${med.name}은(는) ${med.minGapH}시간 간격을 두는 게 좋아요.`,
            ok: '그래도 기록',
            danger: false
          });
          if (!ok) return;
        }
      }
    }

    if (med.id === heroId()) {
      const prevDate = logTarget.logId ? (medRecords(med.id).find((r) => r.id === logTarget.logId) || {}).d : null;
      const prevRec = prevDate && state.doses[prevDate] ? Object.assign({}, state.doses[prevDate]) : null;
      const editing = Boolean(logTarget.logId);
      if (editing && prevDate && prevDate !== date) {
        deleteHeroDose(prevDate);
      }
      writeHeroDose(date, { at, dose, qty, unit: med.unit, memo });
      renderAll();
      renderDaySheet();
      closeOverlay(el.logWrap);
      showToast(editing ? '복용 기록을 고쳤어요' : `${fmtMD(date)} ${med.name} 기록을 남겼어요`, {
        action: {
          label: '되돌리기',
          run: () => {
            if (editing && prevRec && prevDate) {
              deleteHeroDose(date);
              restoreHeroDose(prevDate, prevRec);
            } else {
              deleteHeroDose(date);
            }
            renderAll();
            renderDaySheet();
            showToast('기록을 되돌렸어요');
          }
        }
      });
      return;
    }

    if (logTarget.logId) {
      const res = updateLog(med, logTarget.logId, { d: date, at, dose, qty, unit: med.unit, memo });
      if (!res) {
        closeOverlay(el.logWrap);
        return;
      }
      renderAll();
      renderDaySheet();
      closeOverlay(el.logWrap);
      showToast('복용 기록을 고쳤어요', {
        action: {
          label: '되돌리기',
          run: () => {
            const arr = state.logs[med.id] || [];
            const i = arr.findIndex((r) => r.id === logTarget.logId);
            if (i !== -1) {
              if (typeof getStock(med) === 'number') {
                setStockOf(med, clamp(getStock(med) + (arr[i].cut || 0) - (res.prev.cut || 0), 0, MAX_STOCK));
              }
              arr[i] = res.prev;
              save();
              renderAll();
              renderDaySheet();
              showToast('기록을 되돌렸어요');
            }
          }
        }
      });
      return;
    }

    addLog(med, { d: date, at, dose, qty, unit: med.unit, memo });
    renderAll();
    renderDaySheet();
    closeOverlay(el.logWrap);
    const totalMg = roundMg(windowRecs(med.id, Date.now()).reduce((s, r) => s + mgOf(r), 0));
    const extra = med.trackDose && med.maxDayMg && totalMg > med.maxDayMg
      ? ` · ⚠️ 최근 24시간 총 ${fmtMg(totalMg)}`
      : '';
    showToast(`${med.name} 기록했어요${dose ? ` · ${dose}` : ''}${extra}`, {
      action: {
        label: '되돌리기',
        run: () => {
          const arr = state.logs[med.id] || [];
          const last = arr[arr.length - 1];
          if (last) removeLog(med, last.id);
          renderAll();
          renderDaySheet();
          showToast('기록을 지웠어요');
        }
      }
    });
  }

  function deleteLogFromSheet() {
    const med = logMed();
    if (!med || !logTarget.logId) return;
    if (med.id === HAIR) {
      const rec = state.doses[logTarget.date] ? Object.assign({}, state.doses[logTarget.date]) : null;
      deleteHeroDose(logTarget.date);
      renderAll();
      renderDaySheet();
      closeOverlay(el.logWrap);
      showToast(`${fmtMD(logTarget.date)} ${med.name} 기록을 지웠어요`, {
        action: { label: '되돌리기', run: () => { restoreHeroDose(logTarget.date, rec); renderAll(); renderDaySheet(); showToast('기록을 되살렸어요'); } }
      });
      return;
    }
    const prev = removeLog(med, logTarget.logId);
    if (!prev) {
      closeOverlay(el.logWrap);
      return;
    }
    renderAll();
    renderDaySheet();
    closeOverlay(el.logWrap);
    showToast('복용 기록을 지웠어요', {
      action: { label: '되돌리기', run: () => { putLogBack(med, prev); renderAll(); renderDaySheet(); showToast('기록을 되살렸어요'); } }
    });
  }

  /* ── 하루 상세 ───────────────────────── */
  let dayKey = todayISO();

  function renderDaySheet() {
    if (!dayKey) return;
    el.dayTitle.textContent = fmtDateLong(dayKey);
    el.dayWho.textContent = `${WHO[active]}의 약`;
    const hid = heroId();
    const med = heroMed();
    const recs = dayRecords(dayKey);
    const heroRec = hid ? (recs.find((r) => r.medId === hid) || null) : null;
    const others = recs.filter((r) => r.medId !== hid);

    el.daySub.textContent = `${med ? (heroRec ? `${med.name} 복용` : `${med.name} 기록 없음`) : '매일 먹는 약 없음'} · 다른 약 ${others.length}건`;

    /* 원터치 카드 약 줄 (그 프로필에 매일 먹는 약이 있을 때만) */
    const frag = document.createDocumentFragment();
    if (!med) {
      const p = document.createElement('p');
      p.className = 'empty-note';
      p.textContent = '아직 매일 먹는 약이 없어요 · ＋ 약 추가로 담으면 여기서도 기록할 수 있어요.';
      frag.appendChild(p);
      el.dayHair.replaceChildren(frag);
    } else {
      const row = document.createElement('div');
      row.className = 'day-hair-row';
      const info = document.createElement('button');
      info.type = 'button';
      info.className = 'day-hair-main';
      info.dataset.hairEdit = '1';
      const t = document.createElement('span');
      t.className = 'day-hair-title';
      t.textContent = `${med.name} · ${heroRec ? `${heroRec.dose || '용량 미입력'} ${fmtQty(heroRec.qty, heroRec.unit)}` : `${med.dose || '용량 미입력'} ${fmtQty(med.qty, med.unit)}`}`;
      const s = document.createElement('span');
      s.className = 'day-hair-sub';
      s.textContent = heroRec
        ? `${fmtTime(heroRec.at) || '시각 없음'}${heroRec.memo ? ` · ${heroRec.memo}` : ''}`
        : `이 날 ${med.name}을 안 먹었어요 · 눌러서 기록`;
      info.appendChild(t);
      info.appendChild(s);

      if (heroRec) {
        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'day-hair-del';
        del.dataset.hairDel = '1';
        del.textContent = '지우기';
        wrapRow(row, info, del);
      } else {
        wrapRow(row, info, null);
      }
      frag.appendChild(row);
      el.dayHair.replaceChildren(frag);
    }

    /* 이 날 기록 */
    const lfrag = document.createDocumentFragment();
    if (!others.length) {
      const p = document.createElement('p');
      p.className = 'empty-note';
      p.textContent = '이 날 기록한 다른 약이 없어요.';
      lfrag.appendChild(p);
    } else {
      others.forEach((rec) => lfrag.appendChild(logRow(rec, { showDate: false })));
    }
    el.dayLogList.replaceChildren(lfrag);

    /* 기록 추가 칩 — 같은 이름 약은 종류가 달라도 칩 하나로 (v2.9)
     * 칩을 누르면 그 이름의 대표 약(그 날 먹은 기록이 있으면 그 약 → 가장 최근에 쓴 약)에 기록한다.
     */
    const cfrag = document.createDocumentFragment();
    const heroKey = hid && state.meds[hid] ? normName(state.meds[hid].name) : null;
    const addGroups = [];
    const byName = new Map();
    Object.keys(state.meds).forEach((id) => {
      const med2 = state.meds[id];
      if (!med2) return;
      const key = normName(med2.name) || id;
      if (byName.has(key)) {
        byName.get(key).ids.push(id);
        return;
      }
      const g = { key, ids: [id] };
      byName.set(key, g);
      addGroups.push(g);
    });
    addGroups.forEach((g) => {
      /* 원터치 카드 약(매일 먹는 약)은 위 카드에서 기록하니 칩에서는 뺀다 */
      if (g.key === heroKey) return;
      const rep = (g.ids.length > 1 ? (prnRepMedOf(g.ids) || state.meds[g.ids[0]]) : state.meds[g.ids[0]]);
      if (!rep) return;
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.dataset.addMed = rep.id;
      b.textContent = `${rep.name} ＋`;
      cfrag.appendChild(b);
    });
    if (!cfrag.childNodes.length) {
      const note = document.createElement('p');
      note.className = 'empty-note';
      note.textContent = '먼저 ‘＋ 약 추가’로 먹는 약을 담아 주세요.';
      cfrag.appendChild(note);
    }
    el.dayMedChips.replaceChildren(cfrag);
  }

  function wrapRow(container, main, extra) {
    container.appendChild(main);
    if (extra) container.appendChild(extra);
  }

  function openDaySheet(dateKey) {
    dayKey = dateKey;
    renderDaySheet();
    openOverlay(el.dayWrap);
  }

  /* ── 백업·복원 ───────────────────────── */
  function buildBackupText() {
    const payload = {
      app: 'yak-ssook',
      v: 3,
      exportedAt: new Date().toISOString(),
      data: { v: 3, active, profiles: { me: profiles.me, wife: profiles.wife } }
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
      next = normalizeDoc(parsed);
    } catch (err) {
      showToast('약쏘옥 백업 파일이 아니에요');
      return;
    }

    const nextMe = next.profiles.me;
    const nextWife = next.profiles.wife;
    const sum = (p) => {
      const days = Object.keys(p.doses).length;
      const others = Object.keys(p.logs).reduce((n, id) => n + p.logs[id].length, 0);
      return { days, others, meds: Object.keys(p.meds).length };
    };
    const cur = `나 ${sum(profiles.me).days}일·${sum(profiles.me).others}건 / 아내 ${sum(profiles.wife).days}일·${sum(profiles.wife).others}건`;
    const nme = sum(nextMe);
    const nwife = sum(nextWife);
    let desc = `지금(${cur})이 백업(나 ${nme.days}일·${nme.others}건 / 아내 ${nwife.days}일·${nwife.others}건 · 약 ${nme.meds + nwife.meds}종)으로 바뀌어요.`;
    desc += ' 되돌릴 수 없으니 필요한 기록은 먼저 내보내 주세요.';

    const ok = await askConfirm({
      title: '이 백업으로 복원할까요?',
      desc,
      ok: '복원하기',
      danger: false
    });
    if (!ok) return;

    profiles = next.profiles;
    active = next.active;
    state = profiles[active];
    view = { y: new Date().getFullYear(), m: new Date().getMonth() };
    dayKey = todayISO();
    save();
    renderAll();
    renderDaySheet();
    closeOverlay(el.backupWrap);
    el.importText.value = '';
    showToast(`나 ${nme.days}일·${nme.others}건, 아내 ${nwife.days}일·${nwife.others}건 기록을 되살렸어요`);
  }

  /* ── 이벤트 ───────────────────────── */
  el.takeBtn.addEventListener('click', takeToday);
  el.heroAddBtn.addEventListener('click', () => openMedSheet(null, { kind: 'daily' }));
  el.undoToday.addEventListener('click', undoToday);

  el.whoMe.addEventListener('click', () => setWho('me'));
  el.whoWife.addEventListener('click', () => setWho('wife'));

  /* v2.7 · 정기 복용 | 어쩌다 먹는 약 */
  el.heroMode.addEventListener('click', (e) => {
    const b = e.target.closest('.seg-btn');
    if (!b) return;
    setHeroMode(b.dataset.mode);
  });
  el.prnMedChips.addEventListener('click', (e) => {
    if (e.target.closest('[data-prn-add]')) {
      openMedSheet(null, { kind: 'occasional' });
      return;
    }
    const chip = e.target.closest('[data-prn-med]');
    if (chip) setPrn(chip.dataset.prnKey || chip.dataset.prnMed);
  });
  el.slotRow.addEventListener('click', (e) => {
    const slot = e.target.closest('.slot');
    if (!slot) return;
    tapPrnSlot(slot.dataset.slot);
  });

  el.calGrid.addEventListener('click', (e) => {
    const btn = e.target.closest('.cal-day');
    if (!btn || btn.disabled) return;
    openDaySheet(btn.dataset.date);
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

  /* 오늘 먹은 약 · 최근 24시간 · 하루 상세 → 수정
   * 「내 약」에서 지운 약의 기록도 눌러서 고치거나 지울 수 있다 (v2.6) */
  function openRecordFromRow(row) {
    const medId = row.dataset.med;
    if (!medId) return;
    openLogSheet(medId, { date: row.dataset.date, logId: row.dataset.log });
  }

  el.todayLogList.addEventListener('click', (e) => {
    const row = e.target.closest('.log-row');
    if (!row) return;
    openRecordFromRow(row);
  });
  el.todayAddBtn.addEventListener('click', () => openDaySheet(todayISO()));

  /* v2.8 · 접기/펼치기 */
  if (el.winToggle) el.winToggle.addEventListener('click', () => setWinOpen(!winOpen));
  if (el.medsToggle) el.medsToggle.addEventListener('click', () => setMedsOpen(!medsOpen));

  /* 최근 24시간 목록도 눌러서 그 기록을 고칠 수 있게 (v2.6) */
  el.winLogList.addEventListener('click', (e) => {
    const row = e.target.closest('.log-row');
    if (!row) return;
    openRecordFromRow(row);
  });

  /* 내 약 → 수정 / 빠른 기록 */
  el.medList.addEventListener('click', (e) => {
    const recBtn = e.target.closest('.med-rec');
    if (recBtn) {
      const id = recBtn.dataset.rec;
      const today = todayISO();
      const logId = id === heroId() && state.doses[today] ? `h:${today}` : null;
      openLogSheet(id, { date: today, logId });
      return;
    }
    const main = e.target.closest('.med-main');
    if (main) openMedSheet(main.dataset.med);
  });
  el.addMedBtn.addEventListener('click', () => openMedSheet(null));

  /* 하루 상세 */
  el.dayLogList.addEventListener('click', (e) => {
    const row = e.target.closest('.log-row');
    if (!row) return;
    openRecordFromRow(row);
  });
  el.dayHair.addEventListener('click', (e) => {
    if (e.target.closest('[data-hair-del]')) {
      const rec = state.doses[dayKey] ? Object.assign({}, state.doses[dayKey]) : null;
      if (!rec) return;
      deleteHeroDose(dayKey);
      renderAll();
      renderDaySheet();
      const hm = heroMed();
      showToast(`${fmtMD(dayKey)} ${hm ? hm.name : '매일 약'} 기록을 지웠어요`, {
        action: { label: '되돌리기', run: () => { restoreHeroDose(dayKey, rec); renderAll(); renderDaySheet(); showToast('기록을 되살렸어요'); } }
      });
      return;
    }
    if (e.target.closest('[data-hair-edit]')) {
      const hid = heroId();
      if (hid) {
        const exist = heroRecord(dayKey);
        openLogSheet(hid, { date: dayKey, logId: exist ? existingHeroLogId(dayKey) : null });
      } else {
        openMedSheet(null, { kind: 'daily' });
      }
    }
  });
  function existingHeroLogId(dateKey) {
    return state.doses[dateKey] ? `h:${dateKey}` : null;
  }
  el.dayMedChips.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-add-med]');
    if (!chip) return;
    openLogSheet(chip.dataset.addMed, { date: dayKey });
  });
  el.dayClose.addEventListener('click', () => closeOverlay(el.dayWrap));

  /* 약 추가·수정 */
  el.medClose.addEventListener('click', () => closeOverlay(el.medWrap));
  el.medSave.addEventListener('click', saveMedSheet);
  el.medDelete.addEventListener('click', deleteMed);
  el.medPresets.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-preset]');
    if (!chip) return;
    const preset = PRESETS.find((p) => p.key === chip.dataset.preset);
    if (preset) applyPreset(preset);
  });
  el.medDosePresets.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-dose]');
    if (!chip) return;
    el.medDose.value = chip.dataset.dose;
  });
  el.medName.addEventListener('input', renderDupNote);
  el.medKind.addEventListener('click', (e) => {
    const b = e.target.closest('.seg-btn');
    if (!b) return;
    setMedKind(b.dataset.kind);
  });
  el.medUnit.addEventListener('change', () => {
    renderFirstPreview();
  });
  el.medTrack.addEventListener('click', () => setTrack(!medForm.trackDose));
  el.medTrackBar.addEventListener('click', (e) => {
    if (e.target.closest('#medTrack')) return;
    setTrack(!medForm.trackDose);
  });

  /* 「첫 복용도 바로 기록」 */
  el.medFirst.addEventListener('click', () => setFirst(!medForm.first));
  el.medFirstBar.addEventListener('click', (e) => {
    if (e.target.closest('#medFirst')) return;
    setFirst(!medForm.first);
  });
  el.medFirstChips.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-min]');
    if (!chip) return;
    firstQuickTime(Number(chip.dataset.min) || 0);
  });
  el.medFirstMinus10.addEventListener('click', () => nudgeFirstTime(-10));
  el.medFirstPlus10.addEventListener('click', () => nudgeFirstTime(10));
  ['input', 'change'].forEach((evt) => {
    el.medFirstInput.addEventListener(evt, syncFirstTime);
    el.medFirstDate.addEventListener(evt, syncFirstTime);
    el.medDose.addEventListener(evt, renderFirstPreview);
    el.medQty.addEventListener(evt, renderFirstPreview);
  });
  el.medQtyMinus.addEventListener('click', () => {
    el.medQty.value = fmtQtyNum(clamp(readQtyInput(el.medQty) - 0.5, 0.5, 99));
  });
  el.medQtyPlus.addEventListener('click', () => {
    el.medQty.value = fmtQtyNum(clamp(readQtyInput(el.medQty) + 0.5, 0.5, 99));
  });

  /* 복용 기록 */
  el.logClose.addEventListener('click', () => closeOverlay(el.logWrap));
  el.logSave.addEventListener('click', saveLogSheet);
  el.logDelete.addEventListener('click', deleteLogFromSheet);
  el.logNow.addEventListener('click', () => quickLogTime(0));
  el.logTimeChips.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-min]');
    if (!chip) return;
    quickLogTime(Number(chip.dataset.min) || 0);
  });
  el.logTimeMinus10.addEventListener('click', () => nudgeLogTime(-10));
  el.logTimePlus10.addEventListener('click', () => nudgeLogTime(10));
  el.logDosePresets.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-dose]');
    if (!chip) return;
    el.logDose.value = chip.dataset.dose;
    renderLogWarn();
  });
  el.logQtyMinus.addEventListener('click', () => {
    el.logQty.value = fmtQtyNum(clamp(readQtyInput(el.logQty) - 0.5, 0.5, 99));
    renderLogWarn();
  });
  el.logQtyPlus.addEventListener('click', () => {
    el.logQty.value = fmtQtyNum(clamp(readQtyInput(el.logQty) + 0.5, 0.5, 99));
    renderLogWarn();
  });
  ['input', 'change'].forEach((evt) => {
    el.logDose.addEventListener(evt, renderLogWarn);
    el.logQty.addEventListener(evt, renderLogWarn);
    el.logTime.addEventListener(evt, () => { syncTimeBig(); renderLogWarn(); });
    el.logDate.addEventListener(evt, () => { syncTimeBig(); renderLogWarn(); });
  });

  /* 백업·복원 */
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

  [el.backupWrap, el.medWrap, el.logWrap, el.dayWrap].forEach((node) => {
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
    lastDay = t;
    renderAll();
  });

  setInterval(() => {
    const t = todayISO();
    if (t !== lastDay) {
      lastDay = t;
      renderAll();
      return;
    }
    if (overlays.length === 0) {
      renderToday();
      renderWin();
      renderMeds();
    } else if (overlays.indexOf(el.logWrap) !== -1) {
      syncTimeBig();
      renderLogWarn();
    }
  }, 30000);

  /* ── 시작 ───────────────────────── */
  readPrnPref();
  renderAll();

  /* v2.9 · 예전에 여러 번 담아 중복이던 약을 이번에 처음 하나로 정리했다면 한 번만 알려 준다 */
  if (mergedMedsOnLoad > 0) {
    showToast(`같은 이름 약 ${mergedMedsOnLoad}개를 하나로 정리했어요 · 복용 기록은 그대로예요`);
  }

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js').catch(() => { /* offline cache 없이도 동작 */ });
    });
  }
})();
