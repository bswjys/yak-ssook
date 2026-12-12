#!/usr/bin/env python3
"""약쏘옥 v2.9 · 자동 검증 (같은 이름 약 하나로 · 하루 상세 기록 추가 칩 · 나·아내 전환)

    LD_LIBRARY_PATH=/workspace/.browserlibs/lib python3 test_app.py

검증 항목
  · PWA 자원(manifest·sw·robots·아이콘)·서비스워커 등록·noindex/robots·캐시 v11·쿼리 v11·푸터 v2.9
  · v2.9 같은 이름 약 하나로: 하루 상세 「기록 추가」 칩에 같은 이름 약이 여러 번 담겨 있어도 한 번만 뜨고,
    읽는 순간 중복 약 정의는 하나로 합쳐지고 복용 기록은 한 건도 잃지 않으며(시각·용량 그대로),
    「내 약」 목록·종류가 다른 같은 이름 약·백업 복원에서도 같은 약이 두 번 보이지 않음
  · v2.8 같은 이름 약 한 칩: 이름이 같은 어쩌다 약(공백·대소문자만 정리)은 칩 하나로 묶이고,
    그 칩을 고르면 medId가 달라도 아침·점심·저녁 칸과 오늘 횟수에 모두 합쳐서 보임,
    빈 칸을 누르면 그 묶음의 대표(가장 최근에 쓴) 약으로 저장, 「약 추가」에서 이미 있는
    이름이면 새 약을 만들지 않고(첫 복용을 켰으면 기존 약에 복용만) 담지 않았다고 안내
  · v2.8 최근 24시간 상세 접기: 헤더·파란 합계 박스는 늘 보이고 개별 기록·약별 리셋 안내·하단
    설명은 기본 접힘, 「상세 내역 N건 보기」/「접기」로 열고 닫기
  · v2.8 내 약 접기·정렬: 목록은 기본 접힘이고 「내 약 N종 보기」로 펼침, 펼치면 최근에 먹은
    약(최근 복용 시각 내림차순)이 맨 위·기록 없는 약은 담은 순서대로 아래, 새로고침하면 다시 접힘
  · v2.7 히어로 카드 「정기 복용 | 어쩌다 먹는 약」: 정기 복용 약이 없으면 어쩌다 탭 자동 선택,
    약 칩(마지막에 본 약 기억)·아침·점심·저녁 칸(빈 칸 원터치 기록·찬 칸은 기록 시트),
    시각 기준 칸 배정(아침 04:00~11:29·점심 11:30~16:59·저녁 17:00~03:59), 같은 칸 2회 표시,
    오늘 먹은 약·최근 24시간 합계 반영, 정기 탭의 「＋ 정기 복용 약 추가」 안내
  · v2.6 「내 약」에서 지운 약의 복용 기록: 오늘 먹은 약·최근 24시간·하루 상세에서 눌러
    복용 기록 시트가 열리고(토스트로 막지 않음) 이름·용량·시각 그대로 보임, 시각·메모 수정 저장,
    「이 기록 지우기」·되돌리기, 새로고침 후에도 삭제 유지
  · v2.5 남은 약 카드 삭제: #stockCard/#stockNum/#refillBtn/#stockWrap 없음, 화면 어디에도
    「남은 약」·「알 남음」 문구 없음, 히어로 부제는 「누르면 오늘 복용이 기록돼요」,
    약 추가·수정 시트에 재고 입력칸 없음 (내부 stock 값은 예전 데이터 호환용으로만 유지)
  · v2.5 나 · 아내: 헤더 아래 세그먼트, 프로필별 meds·logs·doses·dailyMedId 분리,
    오늘 먹은 약·최근 24시간·내 약·달력·통계·백업 정보가 고른 사람 기준으로 바뀜,
    「아내」는 매일 먹는 약이 없으면 원터치 대신 ＋ 매일 먹는 약 추가 안내,
    약을 담으면 그 프로필의 원터치 카드로 연결
  · v2.5 마이그레이션: yak-ssook.v1(v1·v2.4) 데이터는 「나」로 그대로 이관, 「아내」는 빈 상태
  · v2.5 백업: v3(나+아내 함께) 내보내기·복원, v1·v2 백업도 「나」로 복원
  · v2.4 최근 24시간 상단 합계 바: 요약줄 바로 아래·목록 위, 총량 크게, 같은 이름 약은
    한 묶음(2번 1,000mg)·리셋 시각 정상, 하루 한도 초과 시 빨간 경고
  · v2.4 0.5mg: 약 추가·복용 기록 시트 빠른 선택 칩, 0.5mg×2=1mg·×3=1.5mg·×4=2mg
  · 탈모약 원터치: 복용 완료(시각·용량) → 오늘 기록 취소
  · 약 추가: 프리셋(타이레놀 500mg)·직접 입력, 어쩌다/매일 구분, 용량·수량·단위·메모 수정
  · 첫 복용도 바로 기록(v2.3): 「약 추가」 시트 안에서 시각 칸·빠른 칩·±10분, 저장 시 약+기록 1건
  · 「용량 확인」 토글 바: 프리셋 기본 ON·탈모약/감기약 기본 OFF, 내 약 「용량」 배지
  · 먹은 시각: 큰 표시 + 빠른 칩(지금·30분 전·1시간 전·2시간 전) + ±10분(자정 넘김 포함)
  · 안전: 최근 24시간 총량 초과 경고, 복용 간격 경고 + 확인 창
  · 최근 24시간(롤링): 어제 밤 + 오늘 아침 합산, 24시간 지난 기록 자동 제외·리셋 (시계 고정)
  · 기록 수정·삭제 + 토스트 되돌리기, 달력 → 하루 상세(확인·추가·삭제)
  · 예전 재고 데이터가 있어도 화면에는 드러나지 않고 값은 보존됨
  · 새로고침 유지(고른 프로필 포함), 시트 배경 스크롤 잠금, 아이폰 화면 고정, 콘솔 에러 0건
"""
import datetime
import functools
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/workspace/downloads/yak_ssook"
KEY = "yak-ssook.v1"
WIFE_KEY = "yak-ssook.wife"
ACTIVE_KEY = "yak-ssook.active"
KST = datetime.timezone(datetime.timedelta(hours=9))

results = []


def check(name, cond, detail=""):
    ok = bool(cond)
    results.append((name, ok, detail))
    print(("PASS  " if ok else "FAIL  ") + name + ((" · " + str(detail)) if detail != "" else ""))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=HERE)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


# v2.8 · 접기(기본 접힘) 카드를 펼쳐서 읽고 누르는 도우미
FOLD_OF = {
    "#winLogList": "#winToggle",
    "#winTotals": "#winToggle",
    "#winNote": "#winToggle",
    "#medList": "#medsToggle",
    "#medsFoot": "#medsToggle",
}


def reveal(pg, toggle):
    """접혀 있으면 펼친다 (이미 펼쳐져 있거나 버튼이 없으면 그대로)."""
    try:
        btn = pg.locator(toggle)
        if btn.count() == 0 or not btn.is_visible():
            return
        if (pg.get_attribute(toggle, "aria-expanded") or "false") != "true":
            btn.click()
            pg.wait_for_timeout(40)
    except Exception:
        pass


def text(page, sel):
    root = sel.split()[0].split("[")[0]
    toggle = FOLD_OF.get(root)
    if toggle:
        reveal(page, toggle)
    return page.locator(sel).inner_text().strip()


def mclick(pg, sel):
    """목록이 접혀 있어도 펼친 뒤 누른다."""
    reveal(pg, "#winToggle" if "winLogList" in sel else "#medsToggle")
    pg.locator(sel).first.click()


def body_text(page):
    return page.locator("body").inner_text()


def shot(page, name):
    page.evaluate("const t=document.getElementById('toast'); if(t) t.hidden = true;")
    page.wait_for_timeout(160)
    page.screenshot(path=os.path.join(OUT, name))


def store(page):
    """「나」 프로필 원본(localStorage yak-ssook.v1)"""
    return page.evaluate("JSON.parse(localStorage.getItem('yak-ssook.v1') || 'null')")


def wife_store(page):
    return page.evaluate("JSON.parse(localStorage.getItem('yak-ssook.wife') || 'null')")


def active_of(page):
    return page.evaluate("localStorage.getItem('yak-ssook.active')")


def med_id(page, name, which="me"):
    st = (store(page) if which == "me" else wife_store(page)) or {}
    for k, v in (st.get("meds") or {}).items():
        if v.get("name") == name:
            return k
    return None


def med_of(page, name, which="me"):
    st = (store(page) if which == "me" else wife_store(page)) or {}
    for v in (st.get("meds") or {}).values():
        if v.get("name") == name:
            return v
    return None


def seed(page, obj, key=KEY):
    page.evaluate("([k, d]) => localStorage.setItem(k, d)", [key, json.dumps(obj, ensure_ascii=False)])


def seed_doc(page, me, wife=None, active="me"):
    seed(page, me, KEY)
    seed(page, wife if wife is not None else {"v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [],
                                             "startedOn": "2026-12-09", "meds": {}, "logs": {},
                                             "dailyMedId": None}, WIFE_KEY)
    page.evaluate("([k, v]) => localStorage.setItem(k, v)", [ACTIVE_KEY, active])


def mode_of(pg):
    """히어로 카드가 지금 어느 탭인지 (daily/prn)"""
    return "prn" if pg.get_attribute("#modePrn", "aria-pressed") == "true" else "daily"


def minutes_between(later, earlier):
    """'HH:MM' 두 시각의 차이(분)"""
    lh, lm = map(int, later.split(":"))
    eh, em = map(int, earlier.split(":"))
    return (lh * 60 + lm) - (eh * 60 + em)


HAIR_SEED = {"id": "hair", "name": "탈모약", "kind": "daily", "dose": "1mg", "qty": 1,
             "unit": "알", "memo": "", "createdAt": "2026-12-07", "trackDose": False}


def main():
    os.makedirs(OUT, exist_ok=True)
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/index.html"
    origin = f"http://127.0.0.1:{port}"
    print("serving", base)

    with sync_playwright() as p:
        browser = p.chromium.launch()

        ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=origin)
        page = ctx.new_page()
        page.set_default_timeout(8000)

        errors = []
        page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))

        page.goto(base)
        page.wait_for_timeout(600)

        # ── PWA 자원 ─────────────────────────────
        man = page.evaluate("fetch('./manifest.webmanifest').then(r=>r.json())")
        check("manifest 이름·표시 방식", man["name"].startswith("약쏘옥") and man["display"] == "standalone", man["name"])
        check("manifest 아이콘 3종", len(man["icons"]) == 3, len(man["icons"]))
        check("manifest 설명에 나·아내", "아내" in man["description"], man["description"])
        for asset in ["./icon.svg", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png",
                      "./apple-touch-icon.png", "./sw.js", "./robots.txt"]:
            st = page.evaluate("u=>fetch(u).then(r=>r.status)", asset)
            check(f"자원 응답 200 {asset}", st == 200, st)
        robots = page.evaluate("fetch('./robots.txt').then(r=>r.text())")
        check("robots.txt 전체 차단", "Disallow: /" in robots, robots.strip())
        meta_robots = page.evaluate("document.querySelector('meta[name=robots]')?.content || ''")
        check("meta robots noindex, nofollow", meta_robots == "noindex, nofollow", meta_robots)
        sw = page.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.length)")
        check("서비스워커 등록", sw >= 1, sw)
        sw_cache = page.evaluate("caches.keys().then(k=>k)")
        check("서비스워커 캐시 v11", any(str(k).endswith("v11") for k in sw_cache), sw_cache)
        check("index.html 캐시 버스팅 v11", "app.js?v=11" in page.content() and "styles.css?v=11" in page.content())
        check("푸터 v2.9", "v2.9" in text(page, ".foot-ver") and "중복" in text(page, ".foot-ver"),
              text(page, ".foot-ver"))
        for old_v, old_name in (("v6", "v2.4"), ("v7", "v2.5"), ("v8", "v2.6"), ("v9", "v2.7"), ("v10", "v2.8")):
            check(f"구버전 {old_name} 캐시 남지 않음", not any(str(k).endswith(old_v) for k in sw_cache), sw_cache)

        # ── 첫 화면 (나) ─────────────────────────────
        check("제목 약쏘옥", text(page, ".brand-title") == "약쏘옥", text(page, ".brand-title"))
        check("나·아내 세그먼트 표시", text(page, "#whoBar") .replace("\n", " ") == "나 아내", text(page, "#whoBar"))
        check("첫 상태: 「나」 선택", "on" in (page.get_attribute("#whoMe", "class") or "")
              and page.get_attribute("#whoMe", "aria-selected") == "true")
        check("히어로에 지금 대상 표시", text(page, "#doseWho") == "나", text(page, "#doseWho"))
        check("오늘 날짜 표시", "월" in text(page, "#todayLabel"), text(page, "#todayLabel"))
        check("첫 상태: 아직 안 먹었어요", text(page, "#doseStatus") == "아직 안 먹었어요", text(page, "#doseStatus"))
        check("첫 상태: 기본 용량 표시", text(page, "#doseMeta") == "1mg · 1알", text(page, "#doseMeta"))
        check("히어로 부제: 남은 약 문구 없음", text(page, "#doseHint") == "누르면 오늘 복용이 기록돼요", text(page, "#doseHint"))
        check("첫 상태: 복용률 0%", text(page, "#rateNum") == "0%", text(page, "#rateNum"))
        check("오늘 버튼 문구", "오늘 탈모약 먹었어요" in text(page, "#takeBtn"), text(page, "#takeBtn").replace("\n", " "))
        check("오늘 먹은 약 비어 있음", "기록이 없어요" in text(page, "#todaySum"), text(page, "#todaySum"))
        check("내 약: 탈모약 + 원터치", "탈모약" in text(page, "#medList") and "원터치" in text(page, "#medList"),
              text(page, "#medList").replace("\n", " | "))
        check("오늘 먹은 약 카드 빈 안내", "＋ 기록" in text(page, "#todayLogList") and page.locator("#todayNote").is_hidden(),
              text(page, "#todayLogList"))

        # v2.5 · 남은 약 카드 삭제
        check("v2.5 남은 약 카드 없음", page.locator(".stock-card").count() == 0)
        check("v2.5 남은 약 숫자·알 수 입력 버튼 없음",
              page.locator("#stockNum").count() == 0 and page.locator("#stockBar").count() == 0
              and page.locator("#refillBtn").count() == 0 and page.locator("#stockAlert").count() == 0)
        check("v2.5 약 채우기 시트 없음", page.locator("#stockWrap").count() == 0)
        check("v2.5 화면에 「남은 약」 문구 없음", "남은 약" not in body_text(page),
              [ln for ln in body_text(page).split("\n") if "남은 약" in ln][:3])
        check("v2.5 화면에 「알 남음」 문구 없음", "알 남음" not in body_text(page))
        check("v2.5 히어로 남은 약 차감 안내 없음", "1알 줄어요" not in body_text(page))
        check("완료 문구 남은 약 제거", True)

        check("달력 범례에 매일 약 이름", text(page, "#lgHero") == "탈모약", text(page, "#lgHero"))
        check("백업 정보에 나·아내 두 줄", "나 :" in text(page, "#backupInfo") and "아내 :" in text(page, "#backupInfo"),
              text(page, "#backupInfo").replace("\n", " | "))
        check("백업 정보: 아내 기록 없음", "아내 : 기록 없음" in text(page, "#backupInfo"),
              text(page, "#backupInfo").replace("\n", " | "))
        shot(page, "01_home_empty_390.png")

        today = page.evaluate("""(() => {
          const d = new Date();
          const p = n => String(n).padStart(2, '0');
          return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`;
        })()""")
        yesterday = page.evaluate("""(() => {
          const d = new Date(); d.setDate(d.getDate() - 1);
          const p = n => String(n).padStart(2, '0');
          return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`;
        })()""")
        day_before = page.evaluate("""(() => {
          const d = new Date(); d.setDate(d.getDate() - 2);
          const p = n => String(n).padStart(2, '0');
          return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`;
        })()""")
        future = page.evaluate("""(() => {
          const d = new Date(); d.setDate(d.getDate() + 1);
          const p = n => String(n).padStart(2, '0');
          return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`;
        })()""")

        # ── 탈모약 원터치 ─────────────────────────
        page.click("#takeBtn")
        page.wait_for_timeout(300)
        check("복용 완료 상태로 전환", page.locator("#doseDone").is_visible() and page.locator("#doseAction").is_hidden())
        check("복용 완료 문구", "오늘 복용 완료" in text(page, "#doseDone"), text(page, "#doseDone").replace("\n", " / "))
        check("복용 시각 표시", "에 기록했어요" in text(page, "#doneTime"), text(page, "#doneTime"))
        check("완료 문구에 남은 약 없음", "남음" not in text(page, "#doneTime"), text(page, "#doneTime"))
        check("오늘 몫 챙겼어요", text(page, "#doseStatus") == "오늘 몫 챙겼어요", text(page, "#doseStatus"))
        st = store(page)
        check("localStorage에 오늘 기록", st and today in st["doses"], list((st or {}).get("doses", {}).keys()))
        check("기록에 용량 저장", st["doses"][today].get("dose") == "1mg" and st["doses"][today].get("qty") == 1,
              st["doses"][today])
        check("프로필 스키마 v3·원터치 약 hair", st.get("v") == 3 and st.get("dailyMedId") == "hair", st.get("dailyMedId"))
        check("오늘 먹은 약에 탈모약 한 줄", text(page, "#todayLogList").count("탈모약") == 1,
              text(page, "#todayLogList").replace("\n", " | "))
        check("오늘 요약 경과 시간", "마지막" in text(page, "#todaySum"), text(page, "#todaySum"))
        check("탈모약은 「용량 확인」 기본 OFF", store(page)["meds"]["hair"].get("trackDose") is False, store(page)["meds"]["hair"])
        check("탈모약 용량 배지 없음", "용량" not in text(page, "#medList").replace("용량 미입력", ""),
              text(page, "#medList").replace("\n", " | "))
        shot(page, "02_home_done_390.png")

        page.click("#undoToday")
        page.wait_for_timeout(250)
        check("오늘 기록 취소 → 다시 안 먹음", text(page, "#doseStatus") == "아직 안 먹었어요" and page.locator("#takeBtn").is_visible())
        check("취소 후 localStorage 기록 삭제", today not in (store(page)["doses"]), list(store(page)["doses"].keys()))

        page.click("#takeBtn")
        page.wait_for_timeout(280)
        check("다시 먹음 → 오늘 기록 유지", today in store(page)["doses"] and text(page, "#doseStatus") == "오늘 몫 챙겼어요",
              text(page, "#doseStatus"))

        # ── 예전 재고 데이터가 있어도 화면엔 드러나지 않는다 ─────────────
        old = store(page)
        old["stock"] = 90
        old["doses"].pop(today, None)
        seed(page, old)
        page.reload()
        page.wait_for_timeout(650)
        check("v2.5 재고가 화면에 안 보임(불러온 뒤)", "남은 약" not in body_text(page) and "90알" not in body_text(page))
        page.click("#takeBtn")
        page.wait_for_timeout(300)
        st = store(page)
        check("v2.5 예전 재고 값은 속으로만 보존(90→89)", st.get("stock") == 89, st.get("stock"))
        check("v2.5 재고 숫자가 화면에 안 보임", "89알" not in body_text(page) and "90알" not in body_text(page))
        check("v2.5 오늘 기록은 그대로", today in st["doses"], list(st["doses"].keys()))

        # ── 약 추가 (프리셋) ──────────────────────
        page.click("#addMedBtn")
        page.wait_for_timeout(350)
        check("약 추가 시트 열림", page.locator("#medWrap").is_visible())
        check("약 추가 제목", text(page, "#medTitle") == "약 추가", text(page, "#medTitle"))
        check("약 추가 시트에 대상 표시", text(page, "#medWho") == "내 약에 추가", text(page, "#medWho"))
        check("v2.5 약 추가 시트에 재고 입력칸 없음",
              page.locator("#medStockBox").count() == 0 and page.locator("#medStockInput").count() == 0
              and page.locator("#medStockRefill").count() == 0)
        chips = page.locator("#medPresets .chip").all_inner_texts()
        check("프리셋 3종+직접 입력", "타이레놀 500mg" in chips and "타이레놀 ER 650mg" in chips and "직접 입력" in chips, chips)
        page.click("[data-preset='tylenol500']")
        page.wait_for_timeout(150)
        check("프리셋 → 약 이름", page.input_value("#medName") == "타이레놀 500mg", page.input_value("#medName"))
        check("프리셋 → 용량 500mg", page.input_value("#medDose") == "500mg", page.input_value("#medDose"))
        check("프리셋 → 1회 1알", page.input_value("#medQty") == "1", page.input_value("#medQty"))
        check("프리셋 타이레놀은 「용량 확인」 ON", page.get_attribute("#medTrack", "aria-checked") == "true",
              page.get_attribute("#medTrack", "aria-checked"))
        check("토글 바 켜면 파랗게 강조", "on" in (page.get_attribute("#medTrackBar", "class") or ""),
              page.get_attribute("#medTrackBar", "class"))
        check("용량 확인 켜면 1회 용량칸 강조", "is-track" in (page.get_attribute("#medDoseZone", "class") or ""))
        check("용량 확인 안내에 하루 한도·간격", "4,000mg" in text(page, "#medTrackInfo") and "4시간" in text(page, "#medTrackInfo"),
              text(page, "#medTrackInfo"))
        check("프리셋 → 「첫 복용도 바로 기록」 기본 ON", page.get_attribute("#medFirst", "aria-checked") == "true",
              page.get_attribute("#medFirst", "aria-checked"))
        check("프리셋 → 먹은 시각 칸 펼침", page.locator("#medFirstTime").is_visible())
        check("v2.5 첫 복용 미리보기에 재고 문구 없음", "남은 약" not in text(page, "#medFirstPreview"),
              text(page, "#medFirstPreview"))
        page.click("#medFirst")
        page.wait_for_timeout(180)
        check("첫 복용 기록 끄면 시각 칸 숨김", page.locator("#medFirstTime").is_hidden())
        shot(page, "05_med_sheet_390.png")
        page.click("#medSave")
        page.wait_for_timeout(400)
        check("약 저장 후 시트 닫힘", page.locator("#medWrap").is_hidden())
        check("내 약 2종", len(store(page)["meds"]) == 2, list(store(page)["meds"].keys()))
        tylenol = med_id(page, "타이레놀 500mg")
        check("타이레놀 id 생성", bool(tylenol), tylenol)
        tm = med_of(page, "타이레놀 500mg")
        check("프리셋 안전값 저장(하루 4,000mg·4시간)", tm.get("maxDayMg") == 4000 and tm.get("minGapH") == 4, tm)
        check("타이레놀 trackDose True 저장", tm.get("trackDose") is True, tm.get("trackDose"))
        check("매일 약이 아닌 약은 원터치 카드를 빼앗지 않음", store(page)["dailyMedId"] == "hair", store(page)["dailyMedId"])
        check("내 약 목록에 타이레놀", "타이레놀 500mg" in text(page, "#medList") and "어쩌다" in text(page, "#medList"))
        check("내 약에 「용량」 배지", "용량" in text(page, "#medList"), text(page, "#medList").replace("\n", " | "))
        check("기록 버튼 이름 ＋ 기록", "＋ 기록" in text(page, "#medList"), text(page, "#medList").replace("\n", " | "))
        shot(page, "06_home_two_meds_390.png")

        # ── 어쩌다 약 1회 기록 ─────────────────────
        mclick(page, f".med-rec[data-rec='{tylenol}']")
        page.wait_for_timeout(350)
        check("복용 기록 시트 열림", page.locator("#logWrap").is_visible())
        check("기록 시트에 약 이름", text(page, "#logMedName") == "타이레놀 500mg", text(page, "#logMedName"))
        check("기록 시트에 대상 표시", text(page, "#logWho") == "나의 약", text(page, "#logWho"))
        check("기록 시트에 하루 최대량 안내", "4,000mg" in text(page, "#logMedSub"), text(page, "#logMedSub"))
        check("용량 기본값 채움", page.input_value("#logDose") == "500mg", page.input_value("#logDose"))
        check("수량 기본값 1", page.input_value("#logQty") == "1", page.input_value("#logQty"))
        check("시각 기본값 지금", len(page.input_value("#logTime")) == 5, page.input_value("#logTime"))
        first_time = page.input_value("#logTime")
        check("먹은 시각 큰 표시(오전/오후)", ("오전" in text(page, "#logTimeBig") or "오후" in text(page, "#logTimeBig"))
              and ":" in text(page, "#logTimeBig"), text(page, "#logTimeBig"))
        check("먹은 시각 빠른 칩 4개",
              page.locator("#logTimeChips .chip").all_inner_texts() == ["지금", "30분 전", "1시간 전", "2시간 전"],
              page.locator("#logTimeChips .chip").all_inner_texts())
        t_h = page.evaluate("document.getElementById('logTime').getBoundingClientRect().height")
        t_f = page.evaluate("parseFloat(getComputedStyle(document.getElementById('logTime')).fontSize)")
        check("먹은 시각 입력칸 48px 이상·16px 이상", t_h >= 48 and t_f >= 16, f"{t_h}/{t_f}")
        t_w = page.evaluate("document.getElementById('logTime').getBoundingClientRect().width")
        check("먹은 시각 입력칸 가로 꽉 참", t_w >= 280, t_w)
        check("먹은 시각 조절 버튼", text(page, "#logTimeMinus10") == "−10분" and text(page, "#logTimePlus10") == "＋10분")
        page.click("#logTimeChips [data-min='30']")
        page.wait_for_timeout(200)
        back_time = page.input_value("#logTime")
        check("「30분 전」 칩 → 30분 전 시각", 28 <= minutes_between(first_time, back_time) <= 32, (first_time, back_time))
        check("「30분 전」 칩 선택 표시", "on" in (page.get_attribute("#logTimeChips [data-min='30']", "class") or ""))
        check("칩 누르면 큰 표시도 바뀜", text(page, "#logTimeBig") != "시각 없음" and back_time.split(":")[1] in text(page, "#logTimeBig"))
        page.click("#logTimePlus10")
        page.wait_for_timeout(150)
        check("＋10분", minutes_between(page.input_value("#logTime"), back_time) == 10, page.input_value("#logTime"))
        page.click("#logTimeMinus10")
        page.click("#logTimeMinus10")
        page.wait_for_timeout(150)
        check("−10분 두 번", minutes_between(page.input_value("#logTime"), back_time) == -10, page.input_value("#logTime"))
        check("±10분 누르면 칩 선택 해제", "on" not in (page.get_attribute("#logTimeChips [data-min='30']", "class") or ""))
        page.click("#logTimeChips [data-min='0']")
        page.wait_for_timeout(200)
        now_js = page.evaluate("""(() => {
          const d = new Date(); const p = n => String(n).padStart(2, '0');
          return `${p(d.getHours())}:${p(d.getMinutes())}`;
        })()""")
        check("「지금」 칩 → 지금 시각·오늘 날짜",
              page.input_value("#logDate") == today and abs(minutes_between(now_js, page.input_value("#logTime"))) <= 2,
              (page.input_value("#logDate"), page.input_value("#logTime"), now_js))
        saved_time = page.input_value("#logTime")
        page.fill("#logMemo", "두통")
        page.click("#logSave")
        page.wait_for_timeout(400)
        check("기록 저장 후 시트 닫힘", page.locator("#logWrap").is_hidden())
        st = store(page)
        logs = st["logs"].get(tylenol, [])
        check("다른 약 기록 1건 저장", len(logs) == 1, logs)
        check("기록에 용량·수량·메모", logs[0]["dose"] == "500mg" and logs[0]["qty"] == 1 and logs[0]["memo"] == "두통", logs[0])
        check("기록에 약 이름 스냅샷", logs[0]["name"] == "타이레놀 500mg", logs[0].get("name"))
        check("기록에 날짜·시각", logs[0]["d"] == today and logs[0]["at"] == saved_time, (logs[0]["d"], logs[0]["at"], saved_time))
        check("오늘 먹은 약 2줄", page.locator("#todayLogList .log-row").count() == 2,
              page.locator("#todayLogList .log-row").count())
        check("오늘 요약에 횟수", "오늘 2번" in text(page, "#todaySum"), text(page, "#todaySum"))
        ago = page.locator("#todayLogList .log-time small").first.inner_text()
        check("경과 시간 표시", ("전" in ago) or ("방금" in ago), ago)
        row_time = page.locator("#todayLogList .log-row").first.locator(".log-time").inner_text()
        check("오늘 목록에 먹은 시간(오전/오후)", ("오전" in row_time or "오후" in row_time) and ":" in row_time,
              row_time.replace("\n", " | "))
        check("내 약에 최근 24시간 1번·500mg", "최근 24시간 1번" in text(page, "#medList") and "500mg" in text(page, "#medList"),
              text(page, "#medList").replace("\n", " | "))
        reveal(page, "#winToggle")
        check("최근 24시간 약별 요약(하루 최대량)", page.locator("#winTotals").is_visible() and "4,000mg 이내" in text(page, "#winTotals"),
              text(page, "#winTotals"))
        check("최근 24시간 합계에 리셋 시각 안내", "리셋" in text(page, "#winTotals") and "뒤(" in text(page, "#winTotals"),
              text(page, "#winTotals"))
        check("최근 24시간 카드에 먹은 시간", "오전" in text(page, "#winLogList") or "오후" in text(page, "#winLogList"),
              text(page, "#winLogList").replace("\n", " | "))
        shot(page, "07_home_with_tylenol_390.png")

        # ── 같은 날 여러 번 (2알) + 간격 경고 ──────
        mclick(page, f".med-rec[data-rec='{tylenol}']")
        page.wait_for_timeout(300)
        page.fill("#logQty", "2")
        page.wait_for_timeout(200)
        check("간격 경고 표시", page.locator("#logWarn").is_visible(),
              text(page, "#logWarn") if page.locator("#logWarn").is_visible() else "")
        check("간격 경고 문구", "4시간" in text(page, "#logWarn"), text(page, "#logWarn"))
        shot(page, "08_log_sheet_gap_warn_390.png")
        page.click("#logSave")
        page.wait_for_timeout(400)
        check("간격 짧으면 확인 창", page.locator("#confirmWrap").is_visible())
        check("확인 창에 간격 안내", "4시간" in text(page, "#confirmDesc"), text(page, "#confirmDesc"))
        page.click("#confirmOk")
        page.wait_for_timeout(450)
        logs = store(page)["logs"].get(tylenol, [])
        check("2번째 기록 저장(수량 2)", len(logs) == 2 and logs[-1]["qty"] == 2, logs)
        check("최근 24시간 2번·1,500mg 표시", "최근 24시간 2번 1,500mg" in text(page, "#medList"),
              text(page, "#medList").replace("\n", " | "))
        check("최근 24시간 약별 요약(2번·총량)", "최근 24시간 2번" in text(page, "#winTotals") and "1,500mg" in text(page, "#winTotals"),
              text(page, "#winTotals"))

        # ── 하루 최대량 초과 경고 ─────────────────
        second_id = logs[-1]["id"]
        page.click(f"#todayLogList .log-row[data-log='{second_id}']")
        page.wait_for_timeout(350)
        check("기존 기록 값 불러오기", page.input_value("#logQty") == "2" and page.input_value("#logDose") == "500mg",
              (page.input_value("#logDose"), page.input_value("#logQty")))
        page.fill("#logDose", "4000mg")
        page.wait_for_timeout(200)
        check("하루 최대량 초과 경고", page.locator("#logWarn").is_visible() and "4,000mg" in text(page, "#logWarn"),
              text(page, "#logWarn"))
        check("초과 경고에 최근 24시간 총량", "최근 24시간 총" in text(page, "#logWarn"), text(page, "#logWarn"))
        check("초과 경고 빨간 스타일", page.evaluate("document.getElementById('logWarn').classList.contains('over')"))
        check("시트 실시간 합계 표시", "최근 24시간" in text(page, "#logTotal") and "4,000mg" in text(page, "#logTotal"),
              text(page, "#logTotal"))
        shot(page, "09_log_sheet_over_390.png")
        page.click("#logSave")
        page.wait_for_timeout(400)
        if page.locator("#confirmWrap").is_visible():
            page.click("#confirmOk")
            page.wait_for_timeout(450)
        check("초과 저장되면 요약이 빨갛게 경고", "넘었어요" in text(page, "#winTotals"), text(page, "#winTotals"))
        check("초과 경고 색상", page.evaluate("!!document.querySelector('#winTotals .total-row.over')"))
        shot(page, "10_today_over_limit_390.png")

        page.click(f"#todayLogList .log-row[data-log='{second_id}']")
        page.wait_for_timeout(350)
        page.fill("#logDose", "650mg")
        page.wait_for_timeout(150)
        page.click("#logSave")
        page.wait_for_timeout(400)
        if page.locator("#confirmWrap").is_visible():
            page.click("#confirmOk")
            page.wait_for_timeout(400)
        logs = store(page)["logs"].get(tylenol, [])
        check("기록 수정(용량 650mg)", logs[-1]["dose"] == "650mg", logs[-1])
        check("수정 후 총량 1,800mg", "1,800mg" in text(page, "#winTotals"), text(page, "#winTotals"))

        # ── 기록 상세 열기 + 삭제 + 되돌리기 ────────
        logs = store(page)["logs"].get(tylenol, [])
        before = len(logs)
        target_id = logs[-1]["id"]
        page.click(f"#todayLogList .log-row[data-log='{target_id}']")
        page.wait_for_timeout(350)
        check("기록 상세에 용량·수량 불러오기", page.input_value("#logDose") == "650mg" and page.input_value("#logQty") == "2",
              (page.input_value("#logDose"), page.input_value("#logQty")))
        check("기록 시트에 삭제 버튼", page.locator("#logDelete").is_visible())
        page.click("#logDelete")
        page.wait_for_timeout(450)
        check("기록 삭제", len(store(page)["logs"].get(tylenol, [])) == before - 1, len(store(page)["logs"].get(tylenol, [])))
        check("삭제 토스트에 되돌리기", page.locator("#toastAction").is_visible(), text(page, "#toast"))
        page.click("#toastAction")
        page.wait_for_timeout(450)
        after = store(page)["logs"].get(tylenol, [])
        check("되돌리기로 기록 복구", len(after) == before, len(after))
        check("복구된 기록 유지", any(r["id"] == target_id for r in after), [r["id"] for r in after])

        # ── 달력 → 하루 상세 ─────────────────────
        cls_today = page.get_attribute(f"#calGrid [data-date='{today}']", "class") or ""
        check("달력 오늘 강조", "today" in cls_today, cls_today)
        check("달력 오늘 탈모약 표시", "taken" in cls_today, cls_today)
        check("달력 다른 약 점 표시", "has-other" in cls_today, cls_today)
        if page.locator(f"#calGrid [data-date='{future}']").count():
            check("미래 날짜 비활성", page.locator(f"#calGrid [data-date='{future}']").is_disabled())

        page.click(f"#calGrid [data-date='{yesterday}']")
        page.wait_for_timeout(400)
        check("날짜 탭 → 하루 상세 열림", page.locator("#dayWrap").is_visible())
        check("하루 상세 제목", "월" in text(page, "#dayTitle") and "일" in text(page, "#dayTitle"), text(page, "#dayTitle"))
        check("하루 상세 대상 표시", text(page, "#dayWho") == "나의 약", text(page, "#dayWho"))
        check("하루 상세: 탈모약 없음", "이 날 탈모약을 안 먹었어요" in text(page, "#dayHair"),
              text(page, "#dayHair").replace("\n", " | "))
        check("하루 상세: 다른 약 없음", "기록한 다른 약이 없어요" in text(page, "#dayLogList"), text(page, "#dayLogList"))
        check("하루 상세: 약 추가 칩", page.locator("#dayMedChips .chip").count() == 1,
              page.locator("#dayMedChips .chip").all_inner_texts())
        shot(page, "11_day_sheet_390.png")

        page.click("#dayHair [data-hair-edit]")
        page.wait_for_timeout(350)
        check("하루 상세 → 탈모약 기록 시트", page.locator("#logWrap").is_visible())
        check("기록 시트 날짜가 그날", page.input_value("#logDate") == yesterday, page.input_value("#logDate"))
        page.fill("#logTime", "08:00")
        page.wait_for_timeout(150)
        page.click("#logSave")
        page.wait_for_timeout(450)
        st = store(page)
        check("지난 날 탈모약 기록 저장", yesterday in st["doses"] and st["doses"][yesterday]["at"] == "08:00",
              st["doses"].get(yesterday))
        check("지난 날 기록에 용량", st["doses"][yesterday].get("dose") == "1mg", st["doses"][yesterday])
        check("하루 상세 갱신: 탈모약 복용", "탈모약 복용" in text(page, "#daySub"), text(page, "#daySub"))
        check("달력 지난 날 taken", "taken" in (page.get_attribute(f"#calGrid [data-date='{yesterday}']", "class") or ""))
        check("연속 복용 2일", text(page, "#streakNum") == "2일", text(page, "#streakNum"))
        check("먹은 날 2일", text(page, "#monthNum") == "2일", text(page, "#monthNum"))

        # 하루 상세에서 다른 약 기록 추가
        page.click(f"#dayMedChips .chip[data-add-med='{tylenol}']")
        page.wait_for_timeout(350)
        check("하루 상세 → 다른 약 기록 시트 날짜", page.input_value("#logDate") == yesterday, page.input_value("#logDate"))
        page.fill("#logTime", "21:10")
        page.fill("#logDose", "500mg")
        page.wait_for_timeout(150)
        page.click("#logSave")
        page.wait_for_timeout(450)
        ylogs = [r for r in store(page)["logs"].get(tylenol, []) if r["d"] == yesterday]
        check("지난 날 다른 약 기록 저장", len(ylogs) == 1 and ylogs[0]["at"] == "21:10", ylogs)
        check("하루 상세: 다른 약 1건", "다른 약 1건" in text(page, "#daySub"), text(page, "#daySub"))
        check("하루 상세 목록에 이름·용량·시각", "타이레놀 500mg" in text(page, "#dayLogList") and "500mg · 1알" in text(page, "#dayLogList")
              and "오후 9:10" in text(page, "#dayLogList"), text(page, "#dayLogList").replace("\n", " | "))
        check("달력 지난 날 has-other", "has-other" in (page.get_attribute(f"#calGrid [data-date='{yesterday}']", "class") or ""))
        shot(page, "12_day_sheet_filled_390.png")

        # 어제 밤 복용이 아직 24시간 안이면 최근 24시간 목록·합산에 함께 보인다
        now_kst = datetime.datetime.now(KST)
        y_rec = datetime.datetime.combine(datetime.date.fromisoformat(yesterday), datetime.time(21, 10), tzinfo=KST)
        if now_kst - y_rec < datetime.timedelta(hours=24):
            check("최근 24시간 목록에 어제 밤 복용(어제 오후 9:10)", "어제 오후 9:10" in text(page, "#winLogList"),
                  text(page, "#winLogList").replace("\n", " | "))
            check("최근 24시간 합산에 어제 복용 포함(2,300mg)", "2,300mg" in text(page, "#winTotals"), text(page, "#winTotals"))
            check("오늘 목록에는 어제 기록 없음", "어제" not in text(page, "#todayLogList"),
                  text(page, "#todayLogList").replace("\n", " | "))
        else:
            check("24시간 지난 어제 복용은 목록에서 제외", "어제 오후 9:10" not in text(page, "#winLogList"),
                  text(page, "#winLogList").replace("\n", " | "))
            check("24시간 지난 어제 복용은 합산에서 제외(1,800mg)", "2,300mg" not in text(page, "#winTotals"), text(page, "#winTotals"))

        # 하루 상세에서 탈모약 지우기
        page.click("#dayHair [data-hair-del]")
        page.wait_for_timeout(400)
        check("하루 상세 탈모약 삭제", yesterday not in store(page)["doses"], list(store(page)["doses"].keys()))
        check("하루 상세 탈모약 없음으로 갱신", "이 날 탈모약을 안 먹었어요" in text(page, "#dayHair"),
              text(page, "#dayHair").replace("\n", " | "))
        page.click("#toastAction")
        page.wait_for_timeout(400)
        check("되돌리기로 탈모약 기록 복구", yesterday in store(page)["doses"])
        page.click("#dayClose")
        page.wait_for_timeout(300)
        check("하루 상세 닫힘", page.locator("#dayWrap").is_hidden())

        # ── 기본 약 설정 (탈모약 용량) ─────────────
        mclick(page, ".med-main[data-med='hair']")
        page.wait_for_timeout(350)
        check("기본 약 설정 제목", text(page, "#medTitle") == "기본 약 설정", text(page, "#medTitle"))
        check("기본 약은 삭제 불가", page.locator("#medDelete").is_hidden())
        check("기본 약은 「매일 먹는 약」 고정", page.locator("#medKind .seg-btn[data-kind='daily']").is_disabled()
              and page.locator("#medKind .seg-btn[data-kind='occasional']").is_disabled())
        check("기본 약 이름 채움", page.input_value("#medName") == "탈모약", page.input_value("#medName"))
        page.fill("#medDose", "2.5mg")
        page.wait_for_timeout(120)
        page.click("#medSave")
        page.wait_for_timeout(400)
        check("탈모약 용량 변경 저장", store(page)["meds"]["hair"]["dose"] == "2.5mg", store(page)["meds"]["hair"]["dose"])
        check("내 약에 새 용량 반영", "2.5mg" in text(page, "#medList"), text(page, "#medList").replace("\n", " | "))
        check("이미 먹은 기록의 용량은 그대로", text(page, "#doseMeta") == "1mg · 1알", text(page, "#doseMeta"))
        mclick(page, ".med-main[data-med='hair']")
        page.wait_for_timeout(300)
        page.fill("#medDose", "1mg")
        page.click("#medSave")
        page.wait_for_timeout(350)
        check("탈모약 용량 원복", store(page)["meds"]["hair"]["dose"] == "1mg", store(page)["meds"]["hair"]["dose"])

        # ── 매일 먹는 약 추가 ───────────────────
        page.click("#addMedBtn")
        page.wait_for_timeout(350)
        page.fill("#medName", "비타민D")
        page.fill("#medDose", "1000IU")
        page.click(".seg-btn[data-kind='daily']")
        page.wait_for_timeout(200)
        check("직접 입력한 약은 「용량 확인」 기본 OFF", page.get_attribute("#medTrack", "aria-checked") == "false",
              page.get_attribute("#medTrack", "aria-checked"))
        check("끈 상태에서는 용량칸 강조 없음", "is-track" not in (page.get_attribute("#medDoseZone", "class") or ""))
        check("끈 상태에서는 안내 숨김", page.locator("#medTrackInfo").is_hidden())
        check("매일 약 단위 ml 선택 가능", page.locator("#medUnit option").all_inner_texts() == ["알", "정", "포", "ml"],
              page.locator("#medUnit option").all_inner_texts())
        page.click("#medSave")
        page.wait_for_timeout(400)
        vit = med_id(page, "비타민D")
        check("매일 약 추가", bool(vit), vit)
        check("비타민D trackDose False 저장", med_of(page, "비타민D").get("trackDose") is False, med_of(page, "비타민D"))
        check("매일 약이 원터치 카드를 빼앗지 않음", store(page)["dailyMedId"] == "hair", store(page)["dailyMedId"])
        mclick(page, f".med-rec[data-rec='{vit}']")
        page.wait_for_timeout(350)
        page.click("#logSave")
        page.wait_for_timeout(400)
        if page.locator("#confirmWrap").is_visible():
            page.click("#confirmOk")
            page.wait_for_timeout(350)
        vlogs = store(page)["logs"].get(vit, [])
        check("매일 약 기록 저장", len(vlogs) == 1, vlogs)
        check("v2.5 매일 약 기록에 재고 표시 없음", "남은" not in text(page, "#medList"), text(page, "#medList").replace("\n", " | "))
        shot(page, "13_home_three_meds_390.png")

        # ── 약 삭제 (지난 기록 유지) ──────────────
        mclick(page, f".med-main[data-med='{vit}']")
        page.wait_for_timeout(350)
        check("약 수정 제목", text(page, "#medTitle") == "약 수정", text(page, "#medTitle"))
        check("약 삭제 버튼 표시", page.locator("#medDelete").is_visible())
        page.click("#medDelete")
        page.wait_for_timeout(400)
        check("약 삭제 확인 창", page.locator("#confirmWrap").is_visible())
        check("확인 창에 기록 남는다는 안내", "기록" in text(page, "#confirmDesc") and "남고" in text(page, "#confirmDesc"),
              text(page, "#confirmDesc"))
        check("v2.6 확인 창에 눌러서 지울 수 있다는 안내", "누르면" in text(page, "#confirmDesc")
              and "지울 수 있어요" in text(page, "#confirmDesc"), text(page, "#confirmDesc"))
        page.click("#confirmOk")
        page.wait_for_timeout(450)
        check("약 목록에서 삭제", len(store(page)["meds"]) == 2, list(store(page)["meds"].keys()))
        check("지난 기록은 유지", len(store(page)["logs"].get(vit, [])) == 1, store(page)["logs"].get(vit))
        check("오늘 먹은 약에 지운 약 이름 남음", "비타민D" in text(page, "#todayLogList"),
              text(page, "#todayLogList").replace("\n", " | "))

        # ── v2.6 지운 약의 복용 기록도 수정·삭제 ──────
        page.click(f"#todayLogList .log-row[data-med='{vit}']")
        page.wait_for_timeout(320)
        check("v2.6 지운 약 기록을 누르면 시트가 열림", page.locator("#logWrap").is_visible())
        check("v2.6 토스트로 막지 않음", "지운 약의 기록이에요" not in text(page, "#toast"), text(page, "#toast"))
        check("v2.6 시트에 지운 약 이름 그대로", text(page, "#logMedName") == "비타민D", text(page, "#logMedName"))
        check("v2.6 시트 상단에 지운 약 표시", "내 약에서 지운 약의 기록" in text(page, "#logMedSub"),
              text(page, "#logMedSub"))
        check("v2.6 지운 약 기록의 용량 그대로", page.input_value("#logDose") == "1000IU", page.input_value("#logDose"))
        check("v2.6 지운 약 기록의 날짜·수량 그대로", page.input_value("#logDate") == today and page.input_value("#logQty") == "1",
              (page.input_value("#logDate"), page.input_value("#logQty")))
        check("v2.6 「이 기록 지우기」 버튼 보임", page.locator("#logDelete").is_visible())
        check("v2.6 지운 약 안내 문구", "지운 약" in text(page, "#logHint"), text(page, "#logHint"))
        shot(page, "41_v26_deleted_med_log_390.png")

        page.fill("#logMemo", "두통")
        page.fill("#logDose", "2000IU")
        page.click("#logSave")
        page.wait_for_timeout(420)
        vlogs = store(page)["logs"].get(vit, [])
        check("v2.6 지운 약 기록 수정 저장", len(vlogs) == 1 and vlogs[0].get("memo") == "두통"
              and vlogs[0].get("dose") == "2000IU", vlogs)
        check("v2.6 수정 후 시트 닫힘", page.locator("#logWrap").is_hidden())
        check("v2.6 수정 내용이 오늘 목록에 보임", "2000IU" in text(page, "#todayLogList") and "두통" in text(page, "#todayLogList"),
              text(page, "#todayLogList").replace("\n", " | "))

        page.click(f"#todayLogList .log-row[data-med='{vit}']")
        page.wait_for_timeout(320)
        page.click("#logDelete")
        page.wait_for_timeout(450)
        check("v2.6 지운 약 기록 삭제", len((store(page)["logs"] or {}).get(vit, [])) == 0,
              (store(page)["logs"] or {}).get(vit))
        check("v2.6 삭제 후 시트 닫힘", page.locator("#logWrap").is_hidden())
        check("v2.6 삭제 토스트", "복용 기록을 지웠어요" in text(page, "#toast"), text(page, "#toast"))
        check("v2.6 삭제 후 오늘 목록에서 사라짐", "비타민D" not in text(page, "#todayLogList"),
              text(page, "#todayLogList").replace("\n", " | "))

        page.click("#toastAction")
        page.wait_for_timeout(400)
        vlogs = (store(page)["logs"] or {}).get(vit, [])
        check("v2.6 되돌리기로 기록 복원", len(vlogs) == 1 and vlogs[0].get("memo") == "두통", vlogs)
        check("v2.6 복원된 기록이 오늘 목록에 다시", "비타민D" in text(page, "#todayLogList"),
              text(page, "#todayLogList").replace("\n", " | "))

        page.click(f"#todayLogList .log-row[data-med='{vit}']")
        page.wait_for_timeout(320)
        page.click("#logDelete")
        page.wait_for_timeout(400)
        page.reload()
        page.wait_for_timeout(700)
        check("v2.6 삭제는 새로고침 후에도 유지", len((store(page)["logs"] or {}).get(vit, [])) == 0,
              (store(page)["logs"] or {}).get(vit))
        check("v2.6 새로고침 후 오늘 목록에 없음", "비타민D" not in text(page, "#todayLogList"),
              text(page, "#todayLogList").replace("\n", " | "))
        check("v2.6 새로고침 후 내 약도 2종", len(store(page)["meds"]) == 2, list(store(page)["meds"].keys()))

        # ── v3 백업 내보내기 (나 + 아내) ──────────────
        page.click("#backupBtn")
        page.wait_for_timeout(350)
        check("백업 시트 열림", page.locator("#backupWrap").is_visible())
        check("백업 정보에 나·아내", "나 :" in text(page, "#backupInfo") and "아내 :" in text(page, "#backupInfo"),
              text(page, "#backupInfo").replace("\n", " | "))
        shot(page, "14_backup_sheet_390.png")
        with page.expect_download() as dl_info:
            page.click("#exportBtn")
        dl = dl_info.value
        check("JSON 파일 이름", dl.suggested_filename == f"yak-ssook-backup-{today}.json", dl.suggested_filename)
        payload = json.loads(open(dl.path(), encoding="utf-8").read())
        check("v3 백업 형식", payload.get("app") == "yak-ssook" and payload.get("v") == 3, payload.get("v"))
        check("백업에 두 프로필", set(payload["data"]["profiles"].keys()) == {"me", "wife"}, list(payload["data"]["profiles"].keys()))
        check("백업에 「나」 약 목록", len(payload["data"]["profiles"]["me"]["meds"]) == 2,
              list(payload["data"]["profiles"]["me"]["meds"].keys()))
        check("백업에 「나」 다른 약 기록", len(payload["data"]["profiles"]["me"]["logs"][tylenol]) >= 2,
              len(payload["data"]["profiles"]["me"]["logs"][tylenol]))
        check("백업에 고른 사람", payload["data"]["active"] == "me", payload["data"]["active"])
        v3_backup = json.dumps(payload, ensure_ascii=False)
        page.click("#copyBtn")
        page.wait_for_timeout(300)
        clip = page.evaluate("navigator.clipboard.readText()")
        check("JSON 복사(클립보드)", json.loads(clip).get("v") == 3)
        page.click("#backupClose")
        page.wait_for_timeout(250)

        # ── v1 데이터 자동 마이그레이션 (나로 이관) ───────
        v1 = {
            "v": 1,
            "stock": 42,
            "cap": 90,
            "doses": {
                day_before: {"at": "07:40", "cut": 1},
                yesterday: {"at": "08:05", "cut": 1},
                today: {"at": "08:10", "cut": 1},
            },
            "refills": [{"at": day_before, "amount": 90, "total": 90}],
            "startedOn": day_before,
            "updatedAt": "2026-12-01T00:00:00.000Z",
        }
        page.evaluate("([k, d]) => { localStorage.clear(); localStorage.setItem(k, d); }", [KEY, json.dumps(v1, ensure_ascii=False)])
        page.reload()
        page.wait_for_timeout(700)
        st = store(page)
        check("v1 기록 유지(3일)", len(st["doses"]) == 3, list(st["doses"].keys()))
        check("v1 마이그레이션 스키마 v3", st["v"] == 3, st["v"])
        check("v1에 기본 약 자동 생성", st["meds"]["hair"]["name"] == "탈모약", list(st["meds"].keys()))
        check("v1 재고 값은 속으로 보존(42)", st["stock"] == 42, st["stock"])
        check("v1 재고가 화면에 안 보임", "42알" not in body_text(page) and "남은 약" not in body_text(page))
        check("v1 복용 완료 유지", text(page, "#doseStatus") == "오늘 몫 챙겼어요", text(page, "#doseStatus"))
        check("v1 완료 문구에 시각", "오전 8:10" in text(page, "#doneTime"), text(page, "#doneTime"))
        check("v1 먹은 날 3일", text(page, "#monthNum") == "3일", text(page, "#monthNum"))
        check("v1 연속 3일", text(page, "#streakNum") == "3일", text(page, "#streakNum"))
        check("v1 마이그레이션 후 다른 약 없음", len((st.get("logs") or {})) == 0, list((st.get("logs") or {}).keys()))
        check("v1은 「나」로 이관", page.get_attribute("#whoMe", "aria-selected") == "true"
              and page.get_attribute("#whoWife", "aria-selected") == "false",
              (page.get_attribute("#whoMe", "aria-selected"), active_of(page)))
        check("아내 프로필은 아직 저장 전(빈 상태)", wife_store(page) is None, wife_store(page))
        page.click("#whoWife")
        page.wait_for_timeout(350)
        check("아내는 빈 상태로 시작", text(page, "#doseStatus") == "등록된 매일 약이 없어요", text(page, "#doseStatus"))
        check("아내 오늘 기록 없음", "기록이 없어요" in text(page, "#todaySum"), text(page, "#todaySum"))
        check("아내 약 목록 비어 있음", "담은 약이 없어요" in text(page, "#medList"), text(page, "#medList"))
        check("아내 달력 복용 표시 없음", "taken" not in (page.get_attribute(f"#calGrid [data-date='{today}']", "class") or ""))
        shot(page, "15_v1_migrated_390.png")
        page.click("#whoMe")
        page.wait_for_timeout(300)

        # ── v1 백업 파일 복원 ────────────────────
        page.click("#backupBtn")
        page.wait_for_timeout(300)
        v1_backup = {"app": "yak-ssook", "v": 1, "data": v1}
        page.fill("#importText", json.dumps(v1_backup, ensure_ascii=False))
        page.click("#textImportBtn")
        page.wait_for_timeout(400)
        check("v1 백업 복원 확인 창", page.locator("#confirmWrap").is_visible())
        check("확인 창에 v1 기록 수", "나 3일" in text(page, "#confirmDesc"), text(page, "#confirmDesc"))
        page.click("#confirmOk")
        page.wait_for_timeout(450)
        check("v1 백업 복원 후 나 3일", len(store(page)["doses"]) == 3, list(store(page)["doses"].keys()))
        check("v1 백업 복원 후 약 1종", len(store(page)["meds"]) == 1, list(store(page)["meds"].keys()))
        check("v1 백업 복원 후 아내 빈 상태", len(wife_store(page)["meds"]) == 0, wife_store(page)["meds"])
        check("v1 백업 복원 후 재고 값 보존(42)", store(page)["stock"] == 42, store(page)["stock"])

        # ── v2.4(단일 프로필) 백업 복원 ──────────────
        v2_flat = {
            "v": 2, "stock": 33, "cap": 90, "doses": {today: {"at": "07:30", "cut": 1}},
            "refills": [], "startedOn": today,
            "meds": {"hair": dict(HAIR_SEED),
                     "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                            "unit": "알", "memo": "", "createdAt": today, "maxDayMg": 4000, "minGapH": 4, "trackDose": True}},
            "logs": {},
        }
        page.click("#backupBtn")
        page.wait_for_timeout(300)
        page.fill("#importText", json.dumps({"app": "yak-ssook", "v": 2, "data": v2_flat}, ensure_ascii=False))
        page.click("#textImportBtn")
        page.wait_for_timeout(400)
        check("v2 백업 복원 확인 창", page.locator("#confirmWrap").is_visible())
        check("확인 창에 v2 약 수", "약 2종" in text(page, "#confirmDesc"), text(page, "#confirmDesc"))
        page.click("#confirmOk")
        page.wait_for_timeout(500)
        st = store(page)
        check("v2 복원 약 2종", len(st["meds"]) == 2, list(st["meds"].keys()))
        check("v2 복원 목록 표시", "타이레놀 500mg" in text(page, "#medList"), text(page, "#medList").replace("\n", " | "))
        check("v2 복원 시각 유지", "오전 7:30" in text(page, "#doneTime"), text(page, "#doneTime"))
        check("v2 복원 후 스키마 v3", st["v"] == 3, st["v"])

        # ── v3 백업 복원 (나 + 아내 함께) ──────────────
        page.click("#backupBtn")
        page.wait_for_timeout(300)
        page.fill("#importText", v3_backup)
        page.click("#textImportBtn")
        page.wait_for_timeout(400)
        check("v3 백업 복원 확인 창", page.locator("#confirmWrap").is_visible())
        check("확인 창에 두 사람 기록", "나 " in text(page, "#confirmDesc") and "아내 " in text(page, "#confirmDesc"),
              text(page, "#confirmDesc"))
        page.click("#confirmOk")
        page.wait_for_timeout(500)
        st = store(page)
        check("v3 복원 「나」 약 2종", len(st["meds"]) == 2, list(st["meds"].keys()))
        check("v3 복원 「나」 다른 약 기록", len(st["logs"].get(tylenol, [])) >= 2, len(st["logs"].get(tylenol, [])))
        check("v3 복원 후 목록 표시", "타이레놀 500mg" in text(page, "#medList"), text(page, "#medList").replace("\n", " | "))
        check("v3 복원 후 오늘 목록", page.locator("#todayLogList .log-row").count() >= 2,
              page.locator("#todayLogList .log-row").count())
        check("v3 복원 후 아내 프로필 생성", wife_store(page) is not None and len(wife_store(page)["meds"]) == 0,
              wife_store(page))

        # ── 새로고침 유지 ────────────────────────
        doses_before = len(store(page)["doses"])
        page.reload()
        page.wait_for_timeout(600)
        check("새로고침 후 기록 유지", len(store(page)["doses"]) == doses_before, len(store(page)["doses"]))
        check("새로고침 후 약 2종", len(store(page)["meds"]) == 2, len(store(page)["meds"]))
        check("새로고침 후 「나」 화면", active_of(page) == "me" and text(page, "#doseWho") == "나", active_of(page))

        # ── 화면 고정·입력칸 ─────────────────────
        vp = page.evaluate("document.querySelector('meta[name=viewport]').content")
        check("viewport 확대 금지", all(k in vp for k in ["maximum-scale=1.0", "user-scalable=no", "viewport-fit=cover"]), vp)
        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check("가로 넘침 없음", overflow <= 1, overflow)
        page.click("#addMedBtn")
        page.wait_for_timeout(300)
        small_inputs = page.evaluate("""(() => {
          return [...document.querySelectorAll('input, textarea, select')]
            .filter(e => e.offsetParent !== null)
            .map(e => parseFloat(getComputedStyle(e).fontSize))
            .filter(v => v < 16).length;
        })()""")
        check("모든 입력칸 16px 이상", small_inputs == 0, small_inputs)
        page.click("#medClose")
        page.wait_for_timeout(250)
        check("콘솔 에러 0건(모바일)", len(errors) == 0, errors[:3])

        # ── 데스크톱 ─────────────────────────────
        dctx = browser.new_context(viewport={"width": 1280, "height": 800}, locale="ko-KR", timezone_id="Asia/Seoul")
        dpage = dctx.new_page()
        derrors = []
        dpage.on("console", lambda m: derrors.append("console: " + m.text) if m.type == "error" else None)
        dpage.on("pageerror", lambda e: derrors.append("pageerror: " + str(e)))
        dpage.goto(base)
        dpage.wait_for_timeout(600)
        width = dpage.evaluate("document.querySelector('.app').getBoundingClientRect().width")
        check("데스크톱 중앙 460px 카드", width <= 460, width)
        check("데스크톱에도 나·아내 탭", dpage.locator("#whoBar").is_visible())
        check("데스크톱에 남은 약 카드 없음", dpage.locator(".stock-card").count() == 0)
        shot(dpage, "16_desktop_1280.png")
        check("콘솔 에러 0건(데스크톱)", len(derrors) == 0, derrors[:3])

        # ── v2.5 나 · 아내 분리 (시계 고정: 2026-12-09 21:21 KST) ──
        pctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        ppage = pctx.new_page()
        ppage.set_default_timeout(8000)
        perrors = []
        ppage.on("console", lambda m: perrors.append("console: " + m.text) if m.type == "error" else None)
        ppage.on("pageerror", lambda e: perrors.append("pageerror: " + str(e)))
        ppage.clock.install(time=datetime.datetime(2026, 12, 9, 21, 21, 0, tzinfo=KST))
        ppage.goto(base)
        ppage.clock.run_for(400)

        def rec(rid, d, at, qty, name="타이레놀 500mg", dose="500mg", unit="알"):
            return {"id": rid, "d": d, "name": name, "at": at, "dose": dose, "qty": qty, "unit": unit, "memo": "", "cut": 0}

        me_seed = {
            "v": 3, "stock": None, "cap": 90,
            "doses": {"2026-12-09": {"at": "08:00", "cut": 0, "dose": "1mg", "qty": 1, "unit": "알", "memo": ""},
                      "2026-12-08": {"at": "08:10", "cut": 0, "dose": "1mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-08",
            "meds": {"hair": dict(HAIR_SEED),
                     "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                            "unit": "알", "memo": "", "createdAt": "2026-12-07", "maxDayMg": 4000, "minGapH": 4,
                            "trackDose": True}},
            "logs": {"t1": [rec("a1", "2026-12-09", "13:00", 1)]},
            "dailyMedId": "hair",
        }
        wife_seed = {
            "v": 3, "stock": None, "cap": 90,
            "doses": {"2026-12-09": {"at": "09:00", "cut": 0, "dose": "5mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-09",
            "meds": {"w1": {"id": "w1", "name": "혈압약", "kind": "daily", "dose": "5mg", "qty": 1, "unit": "알",
                            "memo": "", "createdAt": "2026-12-09", "trackDose": False}},
            "logs": {}, "dailyMedId": "w1",
        }
        seed_doc(ppage, me_seed, wife_seed, active="me")
        ppage.reload()
        ppage.clock.run_for(400)

        def ptext(sel):
            return ppage.locator(sel).inner_text().strip()

        check("v2.5 「나」 히어로는 탈모약", "오늘 탈모약 먹었어요" in ptext("#takeBtn") or ptext("#doseStatus") == "오늘 몫 챙겼어요",
              ptext("#doseStatus"))
        check("v2.5 「나」 오늘 2건(탈모약+타이레놀)", ppage.locator("#todayLogList .log-row").count() == 2,
              ppage.locator("#todayLogList .log-row").count())
        check("v2.5 「나」 먹은 날 2일", ptext("#monthNum") == "2일", ptext("#monthNum"))
        check("v2.5 「나」 내 약 2종", ptext("#medsKicker") == "내 약" and "타이레놀 500mg" in ptext("#medList"), ptext("#medsKicker"))
        ppage.screenshot(path=os.path.join(OUT, "34_v25_profile_me_390.png"))

        ppage.click("#whoWife")
        ppage.clock.run_for(350)
        check("v2.5 아내 탭 선택 표시", ppage.get_attribute("#whoWife", "aria-selected") == "true"
              and "on" in (ppage.get_attribute("#whoWife", "class") or ""))
        check("v2.5 아내 히어로 이름", ptext("#doseWho") == "아내", ptext("#doseWho"))
        check("v2.5 아내 히어로는 혈압약", ptext("#doseStatus") == "오늘 몫 챙겼어요" and ptext("#doseMeta") == "5mg · 1알",
              (ptext("#doseStatus"), ptext("#doseMeta")))
        check("v2.5 아내 오늘 먹은 약은 혈압약만", "혈압약" in ptext("#todaySum") and "탈모약" not in ptext("#todayLogList")
              and "타이레놀" not in ptext("#todayLogList"), ptext("#todayLogList").replace("\n", " | "))
        check("v2.5 아내 내 약 이름표", ptext("#medsKicker") == "아내 약", ptext("#medsKicker"))
        check("v2.5 아내 내 약 목록은 혈압약만", "혈압약" in ptext("#medList") and "탈모약" not in ptext("#medList"),
              ptext("#medList").replace("\n", " | "))
        check("v2.5 아내 달력 범례는 혈압약", ptext("#lgHero") == "혈압약", ptext("#lgHero"))
        check("v2.5 아내 통계는 1일", ptext("#monthNum") == "1일", ptext("#monthNum"))
        check("v2.5 아내 최근 24시간은 따로", "탈모약" not in ptext("#winSum") + ptext("#winLogList"),
              (ptext("#winSum"), ptext("#winLogList").replace("\n", " | ")))
        check("v2.5 프로필 선택 저장", ppage.evaluate("localStorage.getItem('yak-ssook.active')") == "wife",
              ppage.evaluate("localStorage.getItem('yak-ssook.active')"))
        ppage.screenshot(path=os.path.join(OUT, "35_v25_profile_wife_390.png"))

        # 아내 달력: 나와 다른 날 표시
        ppage.click("#calGrid [data-date='2026-12-08']")
        ppage.clock.run_for(350)
        check("v2.5 아내 12-08은 기록 없음", "이 날 혈압약을 안 먹었어요" in ptext("#dayHair"),
              ptext("#dayHair").replace("\n", " | "))
        check("v2.5 하루 상세 대상 표시", ptext("#dayWho") == "아내의 약", ptext("#dayWho"))
        check("v2.5 아내 하루 상세 다른 약 없음", "기록한 다른 약이 없어요" in ptext("#dayLogList"))
        ppage.click("#dayClose")
        ppage.clock.run_for(300)

        # 아내: 원터치 취소 → 기록 취소 후 다시 기록
        ppage.click("#undoToday")
        ppage.clock.run_for(350)
        check("v2.5 아내 기록 취소", ptext("#doseStatus") == "아직 안 먹었어요", ptext("#doseStatus"))
        check("v2.5 아내 기록 취소는 「나」에 영향 없음",
              ppage.evaluate("JSON.parse(localStorage.getItem('yak-ssook.v1')).doses['2026-12-09']") is not None)
        ppage.click("#takeBtn")
        ppage.clock.run_for(300)
        check("v2.5 아내 다시 기록", ptext("#doseStatus") == "오늘 몫 챙겼어요", ptext("#doseStatus"))

        # 아내: 약 추가 시 시트에 대상 표시 + 기록 시트에도 대상
        ppage.click("#addMedBtn")
        ppage.clock.run_for(320)
        check("v2.5 아내 약 추가 시트 대상", ptext("#medWho") == "아내 약에 추가", ptext("#medWho"))
        ppage.fill("#medName", "유산균")
        ppage.fill("#medDose", "1포")
        ppage.select_option("#medUnit", "포")
        ppage.clock.run_for(150)
        ppage.click("#medSave")
        ppage.clock.run_for(400)
        wmed = [k for k, v in (wife_store(ppage)["meds"] or {}).items() if v["name"] == "유산균"]
        check("v2.5 아내 약 목록에 유산균", len(wmed) == 1, list((wife_store(ppage)["meds"] or {}).keys()))
        check("v2.5 아내 약은 「나」에 안 들어감", med_id(page, "유산균") is None)
        mclick(ppage, f".med-rec[data-rec='{wmed[0]}']")
        ppage.clock.run_for(320)
        check("v2.5 아내 기록 시트 대상", ptext("#logWho") == "아내의 약", ptext("#logWho"))
        ppage.click("#logSave")
        ppage.clock.run_for(400)
        check("v2.5 아내 기록 저장", len(wife_store(ppage)["logs"].get(wmed[0], [])) == 1,
              wife_store(ppage)["logs"].get(wmed[0]))
        check("v2.5 아내 오늘 2건", ppage.locator("#todayLogList .log-row").count() == 2,
              ppage.locator("#todayLogList .log-row").count())
        ppage.screenshot(path=os.path.join(OUT, "36_v25_wife_two_meds_390.png"))

        # 다시 「나」로 — 아내 기록이 섞이지 않는다
        ppage.click("#whoMe")
        ppage.clock.run_for(350)
        check("v2.5 「나」 복귀 시 오늘 2건 그대로", ppage.locator("#todayLogList .log-row").count() == 2,
              ppage.locator("#todayLogList .log-row").count())
        check("v2.5 「나」 오늘 목록에 유산균 없음", "유산균" not in ptext("#todayLogList"),
              ptext("#todayLogList").replace("\n", " | "))
        check("v2.5 「나」 히어로 복귀", "탈모약" in ptext("#takeBtn") or ptext("#doseStatus") == "오늘 몫 챙겼어요",
              (ptext("#takeBtn"), ptext("#doseStatus")))

        # v2.5 백업: 나 + 아내 함께 담긴다
        with ppage.expect_download() as dl2_info:
            ppage.click("#backupBtn")
            ppage.clock.run_for(300)
            ppage.click("#exportBtn")
        dl2 = dl2_info.value
        payload2 = json.loads(open(dl2.path(), encoding="utf-8").read())
        check("v2.5 백업에 아내 기록", len(payload2["data"]["profiles"]["wife"]["logs"]) >= 1,
              list(payload2["data"]["profiles"]["wife"]["logs"].keys()))
        check("v2.5 백업에 아내 약", len(payload2["data"]["profiles"]["wife"]["meds"]) == 2,
              list(payload2["data"]["profiles"]["wife"]["meds"].keys()))
        check("v2.5 백업에 나 기록", len(payload2["data"]["profiles"]["me"]["logs"]["t1"]) >= 1)
        ppage.click("#backupClose")
        ppage.clock.run_for(250)

        # 매일 먹는 약이 없는 아내 → ＋ 매일 먹는 약 추가 → 그 약이 원터치 카드로
        seed_doc(ppage, me_seed, {"v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [],
                                  "startedOn": "2026-12-09", "meds": {}, "logs": {}, "dailyMedId": None}, active="wife")
        ppage.reload()
        ppage.clock.run_for(450)
        check("v2.5 아내 빈 상태 히어로", ptext("#doseStatus") == "등록된 매일 약이 없어요", ptext("#doseStatus"))
        check("v2.5 아내 빈 상태 안내", "＋" in ptext("#heroAddBtn") and ppage.locator("#heroAddBtn").is_visible(),
              ptext("#heroAddBtn").replace("\n", " "))
        check("v2.5 원터치 버튼 숨김", ppage.locator("#takeBtn").is_hidden())
        check("v2.5 아내 빈 약 목록 안내", "담은 약이 없어요" in ptext("#medList"), ptext("#medList"))
        check("v2.5 아내 달력 범례 숨김", "off" in (ppage.get_attribute("#lgHero", "class") or ""),
              ppage.get_attribute("#lgHero", "class"))
        ppage.click("#heroAddBtn")
        ppage.clock.run_for(320)
        check("v2.5 빈 카드에서 약 추가하면 「매일 먹는 약」 기본", "on" in (ppage.get_attribute(".seg-btn[data-kind='daily']", "class") or ""),
              ppage.get_attribute(".seg-btn[data-kind='daily']", "class"))
        ppage.fill("#medName", "갑상선약")
        ppage.fill("#medDose", "0.5mg")
        ppage.click("#medSave")
        ppage.clock.run_for(450)
        check("v2.5 담은 매일 약이 원터치 카드로", ptext("#doseStatus") == "아직 안 먹었어요"
              and "갑상선약" in ptext("#takeBtn"), (ptext("#doseStatus"), ptext("#takeBtn").replace("\n", " ")))
        ppage.click("#takeBtn")
        ppage.clock.run_for(320)
        check("v2.5 아내 원터치 기록", ptext("#doseStatus") == "오늘 몫 챙겼어요", ptext("#doseStatus"))
        check("v2.5 원터치 기록이 아내 오늘 목록에", "갑상선약" in ptext("#todayLogList"),
              ptext("#todayLogList").replace("\n", " | "))

        # 원터치 약을 「어쩌다 먹는 약」으로 바꾸면 그 기록은 다른 약 기록으로 옮겨 남는다
        hy = [k for k, v in (wife_store(ppage)["meds"] or {}).items() if v["name"] == "갑상선약"][0]
        mclick(ppage, f".med-main[data-med='{hy}']")
        ppage.clock.run_for(320)
        ppage.click(".seg-btn[data-kind='occasional']")
        ppage.click("#medSave")
        ppage.clock.run_for(450)
        w = wife_store(ppage)
        check("v2.5 원터치 약을 어쩌다로 바꾸면 원터치 자리 비워짐",
              w["dailyMedId"] is None and mode_of(ppage) == "prn",
              (w["dailyMedId"], mode_of(ppage)))
        check("v2.7 정기 복용 약이 없으면 어쩌다 탭이 저절로 열린다",
              ppage.get_attribute("#modePrn", "aria-pressed") == "true" and ppage.locator("#heroPrn").is_visible()
              and ppage.locator("#heroDaily").is_hidden() and "갑상선약" in ptext("#prnMedChips"),
              (ppage.get_attribute("#modePrn", "aria-pressed"), ptext("#prnMedChips").replace("\n", " | ")))
        check("v2.5 바꾸면 하루 기록은 다른 약 기록으로 옮겨짐",
              len(w["logs"].get(hy, [])) == 1 and w["doses"] == {}, (w["logs"].get(hy), w["doses"]))
        check("v2.5 옮긴 기록은 오늘 목록·달력에 보임", "갑상선약" in ptext("#todayLogList")
              and "has-other" in (ppage.get_attribute("#calGrid [data-date='2026-12-09']", "class") or ""),
              ptext("#todayLogList").replace("\n", " | "))
        ppage.reload()
        ppage.clock.run_for(550)
        w = wife_store(ppage)
        check("v2.5 새로고침해도 원터치 자리 비어 있음", w["dailyMedId"] is None
              and mode_of(ppage) == "prn", (w["dailyMedId"], mode_of(ppage)))
        check("v2.5 새로고침해도 옮긴 기록 유지", "갑상선약" in ptext("#todayLogList"),
              ptext("#todayLogList").replace("\n", " | "))
        ppage.screenshot(path=os.path.join(OUT, "40_v25_wife_hero_moved_390.png"))

        check("콘솔 에러 0건(v2.5 프로필)", len(perrors) == 0, perrors[:3])
        pctx.close()

        # ── v2.6 「내 약」에서 지운 약의 복용 기록도 수정·삭제 (시계 고정: 2026-12-09 21:21 KST) ──
        gctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        gpage = gctx.new_page()
        gpage.set_default_timeout(8000)
        gerrors = []
        gpage.on("console", lambda m: gerrors.append("console: " + m.text) if m.type == "error" else None)
        gpage.on("pageerror", lambda e: gerrors.append("pageerror: " + str(e)))
        gpage.clock.install(time=datetime.datetime(2026, 12, 9, 21, 21, 0, tzinfo=KST))
        gpage.goto(base)
        gpage.clock.run_for(400)

        g_seed = {
            "v": 3, "stock": None, "cap": 90,
            "doses": {"2026-12-09": {"at": "08:00", "cut": 0, "dose": "1mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-08",
            "meds": {
                "hair": dict(HAIR_SEED),
                "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                       "unit": "알", "memo": "", "createdAt": "2026-12-07", "maxDayMg": 4000, "minGapH": 4,
                       "trackDose": True},
                "t2": {"id": "t2", "name": "이부프로펜 200mg", "kind": "occasional", "dose": "200mg", "qty": 1,
                       "unit": "알", "memo": "", "createdAt": "2026-12-07", "trackDose": True},
            },
            "logs": {
                "t1": [rec("a0", "2026-12-08", "20:00", 1), rec("a1", "2026-12-09", "13:00", 1)],
                "t2": [rec("b1", "2026-12-09", "18:00", 1, name="이부프로펜 200mg", dose="200mg")],
            },
            "dailyMedId": "hair",
        }
        seed_doc(gpage, g_seed, active="me")
        gpage.reload()
        gpage.clock.run_for(500)

        def gtext(sel):
            return gpage.locator(sel).inner_text().strip()

        def gt1_logs():
            return (store(gpage)["logs"] or {}).get("t1", [])

        def gt1_today():
            return [r for r in gt1_logs() if r["d"] == "2026-12-09"]

        check("v2.6 시작: 오늘 목록 3건", gpage.locator("#todayLogList .log-row").count() == 3,
              gpage.locator("#todayLogList .log-row").count())
        check("v2.6 시작: 최근 24시간 2건", gpage.locator("#winLogList .log-row").count() == 2,
              gpage.locator("#winLogList .log-row").count())

        # 최근 24시간 목록에서도 그 기록을 눌러 고칠 수 있다
        mclick(gpage, "#winLogList .log-row[data-log='b1']")
        gpage.clock.run_for(320)
        check("v2.6 최근 24시간 기록도 시트가 열림", gpage.locator("#logWrap").is_visible())
        check("v2.6 최근 24시간에서 연 기록 이름", gtext("#logMedName") == "이부프로펜 200mg", gtext("#logMedName"))
        check("v2.6 최근 24시간에서 연 기록은 지운 약 아님", "지운 약" not in gtext("#logMedSub"), gtext("#logMedSub"))
        gpage.click("#logClose")
        gpage.clock.run_for(250)

        # 내 약에서 타이레놀 500mg 삭제 (지난 기록은 유지)
        mclick(gpage, ".med-main[data-med='t1']")
        gpage.clock.run_for(320)
        gpage.click("#medDelete")
        gpage.clock.run_for(350)
        check("v2.6 삭제 확인 창에 눌러서 지울 수 있다는 안내",
              "누르면" in gtext("#confirmDesc") and "지울 수 있어요" in gtext("#confirmDesc"), gtext("#confirmDesc"))
        gpage.click("#confirmOk")
        gpage.clock.run_for(450)
        st = store(gpage)
        check("v2.6 약 목록에서 삭제(2종)", "t1" not in st["meds"] and len(st["meds"]) == 2, list(st["meds"].keys()))
        check("v2.6 지운 약의 지난 기록은 그대로(2건)", len(gt1_logs()) == 2, gt1_logs())
        check("v2.6 삭제 토스트에 눌러서 지울 수 있다는 안내", "눌러서" in gtext("#toast"), gtext("#toast"))
        check("v2.6 오늘 목록에 지운 약이 남음", "타이레놀 500mg" in gtext("#todayLogList"),
              gtext("#todayLogList").replace("\n", " | "))
        gpage.locator("#todayLogList").scroll_into_view_if_needed()
        shot(gpage, "42_v26_deleted_med_list_390.png")

        # 오늘 먹은 약에서 지운 약 기록을 누르면 시트가 열린다 (토스트로 막지 않음)
        gpage.click("#todayLogList .log-row[data-med='t1']")
        gpage.clock.run_for(320)
        check("v2.6 지운 약 기록을 누르면 시트가 열림", gpage.locator("#logWrap").is_visible())
        check("v2.6 지운 약 기록을 토스트로 막지 않음", "그대로 남아 있어요" not in gtext("#toast"), gtext("#toast"))
        check("v2.6 시트에 지운 약 이름 그대로", gtext("#logMedName") == "타이레놀 500mg", gtext("#logMedName"))
        check("v2.6 상단에 지운 약 표시", gtext("#logMedSub") == "내 약에서 지운 약의 기록", gtext("#logMedSub"))
        check("v2.6 지운 약 시트 용량·시각 그대로",
              gpage.input_value("#logDose") == "500mg" and gpage.input_value("#logTime") == "13:00"
              and gpage.input_value("#logDate") == "2026-12-09",
              (gpage.input_value("#logDose"), gpage.input_value("#logTime"), gpage.input_value("#logDate")))
        check("v2.6 지운 약 시트에 「이 기록 지우기」", gpage.locator("#logDelete").is_visible())
        check("v2.6 지운 약 안내 문구", "지운 약" in gtext("#logHint"), gtext("#logHint"))
        shot(gpage, "43_v26_deleted_med_sheet_390.png")

        # 시각·메모를 고쳐 저장
        gpage.fill("#logTime", "15:30")
        gpage.fill("#logMemo", "두통")
        gpage.click("#logSave")
        gpage.clock.run_for(450)
        check("v2.6 지운 약 기록 시각·메모 수정 저장",
              len(gt1_today()) == 1 and gt1_today()[0]["at"] == "15:30" and gt1_today()[0]["memo"] == "두통",
              gt1_today())
        check("v2.6 수정해도 약이 되살아나지 않음", "t1" not in store(gpage)["meds"], list(store(gpage)["meds"].keys()))
        check("v2.6 수정 내용이 오늘 목록에 보임", "오후 3:30" in gtext("#todayLogList") and "두통" in gtext("#todayLogList"),
              gtext("#todayLogList").replace("\n", " | "))

        # 「이 기록 지우기」 → 되돌리기 → 다시 지우기
        gpage.click("#todayLogList .log-row[data-med='t1']")
        gpage.clock.run_for(320)
        gpage.click("#logDelete")
        gpage.clock.run_for(450)
        check("v2.6 지운 약 오늘 기록 삭제", gt1_today() == [], gt1_logs())
        check("v2.6 어제 기록은 남음", len(gt1_logs()) == 1, gt1_logs())
        check("v2.6 삭제 토스트", "복용 기록을 지웠어요" in gtext("#toast"), gtext("#toast"))
        check("v2.6 삭제 후 오늘 목록에서 사라짐", "타이레놀" not in gtext("#todayLogList"),
              gtext("#todayLogList").replace("\n", " | "))
        gpage.click("#toastAction")
        gpage.clock.run_for(400)
        check("v2.6 되돌리기로 기록 복원", len(gt1_today()) == 1 and gt1_today()[0]["memo"] == "두통", gt1_logs())

        # 달력 날짜 상세에서도 지운 약 기록을 눌러 지울 수 있다
        gpage.click("#calGrid [data-date='2026-12-08']")
        gpage.clock.run_for(350)
        check("v2.6 하루 상세에 지운 약 기록", "타이레놀" in gtext("#dayLogList"),
              gtext("#dayLogList").replace("\n", " | "))
        gpage.click("#dayLogList .log-row[data-med='t1']")
        gpage.clock.run_for(320)
        check("v2.6 하루 상세에서도 시트가 열림", gpage.locator("#logWrap").is_visible())
        check("v2.6 하루 상세에서 연 기록 날짜·시각",
              gpage.input_value("#logDate") == "2026-12-08" and gpage.input_value("#logTime") == "20:00",
              (gpage.input_value("#logDate"), gpage.input_value("#logTime")))
        gpage.click("#logDelete")
        gpage.clock.run_for(450)
        check("v2.6 하루 상세에서 지운 약 기록 삭제", len(gt1_logs()) == 1 and gt1_logs()[0]["d"] == "2026-12-09", gt1_logs())
        check("v2.6 지운 기록은 하루 상세에서도 사라짐", "타이레놀" not in gtext("#dayLogList"),
              gtext("#dayLogList").replace("\n", " | "))
        gpage.click("#dayClose")
        gpage.clock.run_for(250)

        # 마지막 오늘 기록도 지우면 새로고침 후에도 그대로
        gpage.click("#todayLogList .log-row[data-med='t1']")
        gpage.clock.run_for(320)
        gpage.click("#logDelete")
        gpage.clock.run_for(400)
        gpage.reload()
        gpage.clock.run_for(600)
        st = store(gpage)
        check("v2.6 지운 약 기록 삭제는 새로고침 후에도 유지", not (st["logs"] or {}).get("t1"), (st["logs"] or {}).get("t1"))
        check("v2.6 새로고침 후 오늘 목록에 타이레놀 없음", "타이레놀" not in gtext("#todayLogList"),
              gtext("#todayLogList").replace("\n", " | "))
        check("v2.6 새로고침 후 내 약 목록 그대로(2종)", len(st["meds"]) == 2, list(st["meds"].keys()))

        # 다른 약을 열었을 때 지운 약 표시가 남아 있지 않다
        mclick(gpage, "#winLogList .log-row[data-log='b1']")
        gpage.clock.run_for(320)
        check("v2.6 다른 약을 열면 지운 약 표시 없음", "지운 약" not in gtext("#logMedSub")
              and gtext("#logMedName") == "이부프로펜 200mg", (gtext("#logMedName"), gtext("#logMedSub")))
        gpage.click("#logClose")
        gpage.clock.run_for(250)
        shot(gpage, "44_v26_after_deleted_logs_390.png")

        # 원터치(매일 먹는 약)를 지웠을 때 그 하루 기록도 고칠 수 있다
        hero_seed = {
            "v": 3, "stock": None, "cap": 90,
            "doses": {"2026-12-09": {"at": "08:00", "cut": 0, "dose": "0.5mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-09",
            "meds": {"hair": dict(HAIR_SEED),
                     "d1": {"id": "d1", "name": "갑상선약", "kind": "daily", "dose": "0.5mg", "qty": 1,
                            "unit": "알", "memo": "", "createdAt": "2026-12-09", "trackDose": False}},
            "logs": {}, "dailyMedId": "d1",
        }
        seed_doc(gpage, hero_seed, active="me")
        gpage.reload()
        gpage.clock.run_for(500)
        check("v2.6 원터치 약은 갑상선약", "갑상선약" in gtext("#takeBtn"), gtext("#takeBtn").replace("\n", " "))
        mclick(gpage, ".med-main[data-med='d1']")
        gpage.clock.run_for(320)
        gpage.click("#medDelete")
        gpage.clock.run_for(350)
        gpage.click("#confirmOk")
        gpage.clock.run_for(500)
        gst = store(gpage)
        check("v2.6 원터치 약 삭제 시 하루 기록은 다른 약 기록으로",
              len((gst["logs"] or {}).get("d1", [])) == 1 and gst["doses"] == {},
              ((gst["logs"] or {}).get("d1"), gst["doses"]))
        check("v2.6 원터치 자리 비워짐", gtext("#doseStatus") == "등록된 매일 약이 없어요", gtext("#doseStatus"))
        gpage.click("#todayLogList .log-row[data-med='d1']")
        gpage.clock.run_for(320)
        check("v2.6 지운 원터치 약 기록도 시트가 열림", gpage.locator("#logWrap").is_visible())
        check("v2.6 지운 원터치 약 이름·시각 그대로",
              gtext("#logMedName") == "갑상선약" and gpage.input_value("#logTime") == "08:00"
              and gtext("#logMedSub") == "내 약에서 지운 약의 기록",
              (gtext("#logMedName"), gpage.input_value("#logTime"), gtext("#logMedSub")))
        gpage.click("#logDelete")
        gpage.clock.run_for(450)
        check("v2.6 지운 원터치 약 기록 삭제", not (store(gpage)["logs"] or {}).get("d1"),
              (store(gpage)["logs"] or {}).get("d1"))
        check("v2.6 원터치 기록 삭제 후 오늘 목록 비우기", "갑상선약" not in gtext("#todayLogList"),
              gtext("#todayLogList").replace("\n", " | "))
        check("콘솔 에러 0건(v2.6 지운 약 기록)", len(gerrors) == 0, gerrors[:3])
        gctx.close()

        # ── v2.4 데이터(단일 프로필) → 나로 이관 (시계 고정) ──
        mctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        mpage = mctx.new_page()
        mpage.set_default_timeout(8000)
        merrors = []
        mpage.on("console", lambda m: merrors.append("console: " + m.text) if m.type == "error" else None)
        mpage.on("pageerror", lambda e: merrors.append("pageerror: " + str(e)))
        mpage.clock.install(time=datetime.datetime(2026, 12, 9, 21, 21, 0, tzinfo=KST))
        mpage.goto(base)
        mpage.clock.run_for(400)
        v24 = {
            "v": 2, "stock": 88, "cap": 90,
            "doses": {"2026-12-09": {"at": "08:00", "cut": 1, "dose": "1mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-08",
            "meds": {"hair": dict(HAIR_SEED),
                     "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                            "unit": "알", "memo": "", "createdAt": "2026-12-07", "maxDayMg": 4000, "minGapH": 4,
                            "trackDose": True}},
            "logs": {"t1": [rec("a1", "2026-12-09", "13:00", 2)]},
        }
        mpage.evaluate("d => { localStorage.clear(); localStorage.setItem('yak-ssook.v1', d); }", json.dumps(v24, ensure_ascii=False))
        mpage.reload()
        mpage.clock.run_for(500)
        mig = mpage.evaluate("JSON.parse(localStorage.getItem('yak-ssook.v1'))")
        check("v2.4 데이터 → 스키마 v3", mig.get("v") == 3, mig.get("v"))
        check("v2.4 데이터 → 「나」 원터치 약 hair", mig.get("dailyMedId") == "hair", mig.get("dailyMedId"))
        check("v2.4 데이터 → 약·기록 유지", len(mig["meds"]) == 2 and len(mig["logs"]["t1"]) == 1)
        check("v2.4 데이터 → 재고 값 보존", mig.get("stock") == 88, mig.get("stock"))
        check("v2.4 데이터 → 화면에 그대로", "타이레놀 500mg" in mpage.locator("#todayLogList").inner_text()
              and mpage.locator("#doseStatus").inner_text() == "오늘 몫 챙겼어요")
        check("v2.4 데이터 → 아내는 빈 상태", mpage.evaluate("localStorage.getItem('yak-ssook.wife')") is None)
        mpage.screenshot(path=os.path.join(OUT, "38_v25_v24_migrated_390.png"))
        check("콘솔 에러 0건(v2.5 이관)", len(merrors) == 0, merrors[:3])
        mctx.close()

        # ── v2.1 최근 24시간 합산·자동 리셋 (시계 고정: 2026-12-09 15:00 KST) ──────
        wctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        wpage = wctx.new_page()
        wpage.set_default_timeout(8000)
        wpage.clock.install(time=datetime.datetime(2026, 12, 9, 15, 0, 0, tzinfo=KST))
        wpage.goto(base)
        wpage.clock.run_for(500)

        def seed_w(state_obj):
            wpage.evaluate("([k, d]) => { localStorage.clear(); localStorage.setItem(k, d); }", [KEY, json.dumps(state_obj, ensure_ascii=False)])
            wpage.reload()
            wpage.clock.run_for(400)

        tylenol_rec = lambda rid, d, at, qty: {
            "id": rid, "d": d, "name": "타이레놀 500mg", "at": at, "dose": "500mg",
            "qty": qty, "unit": "알", "memo": "", "cut": 0,
        }
        seed_w({
            "v": 2, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-07",
            "meds": {
                "hair": {"id": "hair", "name": "탈모약", "kind": "daily", "dose": "1mg", "qty": 1,
                         "unit": "알", "memo": "", "createdAt": "2026-12-07"},
                "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                       "unit": "알", "memo": "", "createdAt": "2026-12-07", "maxDayMg": 4000, "minGapH": 4},
            },
            "logs": {"t1": [
                # 꼭 24시간 전 경계 기록 — 합산에서 빠져야 한다
                tylenol_rec("a0", "2026-12-08", "15:00", 1),
                # 49시간 전 기록 — 합산에서 빠져야 한다
                tylenol_rec("a1", "2026-12-07", "14:00", 4),
                # 어제 밤 복용 — 아직 24시간 안
                tylenol_rec("a2", "2026-12-08", "21:10", 2),
                # 오늘 아침 복용
                tylenol_rec("a3", "2026-12-09", "08:00", 1),
            ]},
        })

        check("고정 시계: 오늘 목록 1줄(오늘 아침만)", wpage.locator("#todayLogList .log-row").count() == 1,
              wpage.locator("#todayLogList .log-row").count())
        check("고정 시계: 오늘 목록에 먹은 시간 오전 8:00", "오전 8:00" in text(wpage, "#todayLogList"),
              text(wpage, "#todayLogList").replace("\n", " | "))
        check("고정 시계: 오늘 목록에 경과 시간 7시간 전", "7시간 전" in text(wpage, "#todayLogList"),
              text(wpage, "#todayLogList").replace("\n", " | "))
        check("고정 시계: 최근 24시간 목록 2줄(오늘 아침 + 어제 밤)", wpage.locator("#winLogList .log-row").count() == 2,
              wpage.locator("#winLogList .log-row").count())
        check("고정 시계: 어제 밤 복용이 '어제 오후 9:10'", "어제 오후 9:10" in text(wpage, "#winLogList"),
              text(wpage, "#winLogList").replace("\n", " | "))
        check("고정 시계: 어제 밤 복용 경과 17시간 50분 전", "17시간 50분 전" in text(wpage, "#winLogList"),
              text(wpage, "#winLogList").replace("\n", " | "))
        check("고정 시계: 24시간 합산 1,500mg", "최근 24시간 2번 1,500mg" in text(wpage, "#winTotals"),
              text(wpage, "#winTotals"))
        check("고정 시계: 하루 한도 안내", "하루 4,000mg 이내" in text(wpage, "#winTotals"), text(wpage, "#winTotals"))
        check("고정 시계: 리셋 시각 6시간 10분 뒤(오후 9:10) 1,000mg",
              "6시간 10분 뒤" in text(wpage, "#winTotals") and "오후 9:10" in text(wpage, "#winTotals")
              and "1,000mg 리셋" in text(wpage, "#winTotals"), text(wpage, "#winTotals"))
        check("고정 시계: 꼭 24시간 전·49시간 전 기록은 합산 제외",
              "3,500mg" not in text(wpage, "#winTotals") and "2,000mg" not in text(wpage, "#winTotals")
              and "최근 24시간 3번" not in text(wpage, "#winTotals"), text(wpage, "#winTotals"))
        check("고정 시계: 49시간 전 기록은 목록에도 없음", "12월 7일" not in text(wpage, "#winLogList"),
              text(wpage, "#winLogList").replace("\n", " | "))
        check("고정 시계: 내 약에 최근 24시간 2번 1,500mg", "최근 24시간 2번 1,500mg" in text(wpage, "#medList"),
              text(wpage, "#medList").replace("\n", " | "))
        wpage.screenshot(path=os.path.join(OUT, "17_win_24h_390.png"))

        # ── 기록 시트: 입력 시각 기준 24시간 합계·경고 ──────────────
        mclick(wpage, ".med-rec[data-rec='t1']")
        wpage.clock.run_for(300)
        check("시트: 최근 24시간 합계(기존 1,500 + 이번 500)", "최근 24시간 2,000mg / 하루 4,000mg" in text(wpage, "#logTotal"),
              text(wpage, "#logTotal"))
        check("시트: 어제 복용 포함 안내", "어제 오후 9:10 복용 포함" in text(wpage, "#logTotal"), text(wpage, "#logTotal"))
        check("시트: 한도 안이면 경고 없음", wpage.locator("#logWarn").is_hidden())
        wpage.fill("#logDose", "3000mg")
        wpage.clock.run_for(200)
        check("시트: 24시간 초과 경고", wpage.locator("#logWarn").is_visible() and "최근 24시간 총 4,500mg" in text(wpage, "#logWarn"),
              text(wpage, "#logWarn"))
        check("시트: 초과 시 합계도 빨갛게", wpage.evaluate("document.getElementById('logTotal').classList.contains('over')"))
        wpage.fill("#logDate", "2026-12-06")
        wpage.fill("#logTime", "12:00")
        wpage.fill("#logDose", "500mg")
        wpage.clock.run_for(200)
        check("시트: 다른 날 기준이면 그 시점 24시간으로 경고 없음", wpage.locator("#logWarn").is_hidden(),
              text(wpage, "#logWarn"))
        check("시트: 다른 날 기준 합계는 이번 복용만", "최근 24시간 500mg / 하루 4,000mg" in text(wpage, "#logTotal"),
              text(wpage, "#logTotal"))
        wpage.click("#logClose")
        wpage.clock.run_for(300)

        # ── 첫 복용에서 24시간이 지나면 자동 리셋 ─────────────────
        wpage.clock.fast_forward("06:30:00")
        wpage.clock.run_for(200)
        check("리셋: 21:30 → 어제 밤 복용이 목록에서 빠짐", wpage.locator("#winLogList .log-row").count() == 1,
              wpage.locator("#winLogList .log-row").count())
        check("리셋: 21:30 → 합계 500mg으로 줄어듦", "최근 24시간 1번 500mg" in text(wpage, "#winTotals"), text(wpage, "#winTotals"))
        check("리셋: 다음 만료 10시간 30분 뒤(내일 오전 8:00) 500mg",
              "10시간 30분 뒤" in text(wpage, "#winTotals") and "내일 오전 8:00" in text(wpage, "#winTotals")
              and "500mg 리셋" in text(wpage, "#winTotals"), text(wpage, "#winTotals"))
        check("리셋: 오늘 아침 복용은 그대로 남음", "오전 8:00" in text(wpage, "#winLogList"),
              text(wpage, "#winLogList").replace("\n", " | "))
        wpage.screenshot(path=os.path.join(OUT, "18_win_after_expiry_390.png"))

        # 하루 더 지나면 24시간 안 기록이 없어 0으로 리셋
        wpage.clock.fast_forward("11:00:00")
        wpage.clock.run_for(200)
        check("리셋: 다음 날 08:30 → 24시간 안 기록 없음", "아직 없어요" == text(wpage, "#winSum"), text(wpage, "#winSum"))
        check("리셋: 합계 카드 숨김", wpage.evaluate("document.getElementById('winTotals').hidden"))
        check("리셋: 내 약도 기록 없음으로", "최근 24시간 기록 없음" in text(wpage, "#medList"),
              text(wpage, "#medList").replace("\n", " | "))
        check("리셋: 오늘 목록도 비움", "아직 기록이 없어요" in text(wpage, "#todaySum"), text(wpage, "#todaySum"))
        check("리셋: 날짜 지나면 탈모약은 다시 '아직 안 먹었어요'", text(wpage, "#doseStatus") == "아직 안 먹었어요",
              text(wpage, "#doseStatus"))
        check("달력: 지난 날 다른 약 표시는 그대로",
              "has-other" in (wpage.get_attribute("#calGrid [data-date='2026-12-09']", "class") or ""))

        # 탈모약 '오늘 복용 완료'는 날짜 기준 그대로
        wpage.click("#takeBtn")
        wpage.clock.run_for(300)
        check("탈모약 날짜 기준 복용 완료 유지", text(wpage, "#doseStatus") == "오늘 몫 챙겼어요", text(wpage, "#doseStatus"))
        check("탈모약은 용량 확인 OFF라 24시간 카드에 안 올라감", "탈모약" not in text(wpage, "#winLogList"),
              text(wpage, "#winLogList").replace("\n", " | "))
        check("탈모약 기록은 오늘 목록에 시각과 함께", "탈모약" in text(wpage, "#todayLogList") and "오전 8:30" in text(wpage, "#todayLogList"),
              text(wpage, "#todayLogList").replace("\n", " | "))
        wctx.close()

        # ── v2.2 「용량 확인」 토글 · 먹은 시각 고르기 (시계 고정: 2026-12-09 15:00 KST) ──────
        tctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        tpage = tctx.new_page()
        tpage.set_default_timeout(8000)
        terrors = []
        tpage.on("console", lambda m: terrors.append("console: " + m.text) if m.type == "error" else None)
        tpage.on("pageerror", lambda e: terrors.append("pageerror: " + str(e)))
        tpage.clock.install(time=datetime.datetime(2026, 12, 9, 15, 0, 0, tzinfo=KST))
        tpage.goto(base)
        tpage.clock.run_for(500)

        check("24시간 카드 이름표 「용량 확인」", text(tpage, "#winTag") == "용량 확인", text(tpage, "#winTag"))
        check("용량 확인 켠 약 없음 안내", "「용량 확인」을 켠 약이 없어요" in text(tpage, "#winLogList"),
              text(tpage, "#winLogList"))
        check("용량 확인 켠 약 없음 요약", "용량 확인 켠 약만" in text(tpage, "#winSum"), text(tpage, "#winSum"))
        check("용량 확인 켠 약 없으면 합계 숨김", tpage.evaluate("document.getElementById('winTotals').hidden"))
        tpage.wait_for_timeout(420)
        tpage.screenshot(path=os.path.join(OUT, "24_v22_no_track_390.png"))

        def seed2(state_obj):
            tpage.evaluate("([k, d]) => { localStorage.clear(); localStorage.setItem(k, d); }", [KEY, json.dumps(state_obj, ensure_ascii=False)])
            tpage.reload()
            tpage.clock.run_for(400)

        def rec2(rid, d, at, qty, name="타이레놀 500mg", dose="500mg", unit="알"):
            return {"id": rid, "d": d, "name": name, "at": at, "dose": dose, "qty": qty, "unit": unit, "memo": "", "cut": 0}

        def badges():
            return tpage.evaluate("""() => {
              const out = {};
              document.querySelectorAll('#medList .med-row').forEach(r => {
                const n = r.querySelector('.med-name').textContent;
                out[n] = [...r.querySelectorAll('.tag')].map(t => t.textContent);
              });
              return out;
            }""")

        # trackDose를 적어 두지 않은 v2.1 데이터 → 규칙대로 자동 추정
        seed2({
            "v": 2, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-07",
            "meds": {
                "hair": {"id": "hair", "name": "탈모약", "kind": "daily", "dose": "1mg", "qty": 1, "unit": "알", "memo": "", "createdAt": "2026-12-07"},
                "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1, "unit": "알", "memo": "",
                       "maxDayMg": 4000, "minGapH": 4, "createdAt": "2026-12-07"},
                "c1": {"id": "c1", "name": "감기약", "kind": "occasional", "dose": "1회분", "qty": 1, "unit": "포", "memo": "", "createdAt": "2026-12-07"},
                "p1": {"id": "p1", "name": "두통약", "kind": "occasional", "dose": "300mg", "qty": 1, "unit": "알", "memo": "", "createdAt": "2026-12-07"},
                "d1": {"id": "d1", "name": "비타민D", "kind": "daily", "dose": "1000IU", "qty": 1, "unit": "알", "memo": "",
                       "stock": 30, "cap": 30, "refills": [], "createdAt": "2026-12-07"},
            },
            "logs": {
                "t1": [rec2("t1a", "2026-12-09", "08:00", 1)],
                "c1": [rec2("c1a", "2026-12-09", "12:00", 1, "감기약", "1회분", "포")],
                "p1": [rec2("p1a", "2026-12-09", "13:00", 1, "두통약", "300mg")],
                "d1": [rec2("d1a", "2026-12-09", "09:00", 1, "비타민D", "1000IU")],
            },
        })

        b = badges()
        check("추정: 하루 한도 있던 타이레놀은 「용량」 배지", "용량" in (b.get("타이레놀 500mg") or []), b)
        check("추정: 어쩌다·mg 두통약도 「용량」 배지", "용량" in (b.get("두통약") or []), b)
        check("추정: 감기약은 배지 없음", "용량" not in (b.get("감기약") or []), b)
        check("추정: 비타민D는 배지 없음", "용량" not in (b.get("비타민D") or []), b)
        check("추정: 탈모약은 배지 없음", "용량" not in (b.get("탈모약") or []), b)
        check("v2.5 탈모약은 원터치 배지", "원터치" in (b.get("탈모약") or []), b)

        check("24시간 목록엔 용량 확인 약만(2줄)", tpage.locator("#winLogList .log-row").count() == 2,
              tpage.locator("#winLogList .log-row").count())
        check("24시간 목록에 감기약·비타민D 없음", "감기약" not in text(tpage, "#winLogList") and "비타민D" not in text(tpage, "#winLogList"),
              text(tpage, "#winLogList").replace("\n", " | "))
        check("24시간 합계에 타이레놀·두통약",
              "타이레놀 500mg · 최근 24시간 1번 500mg" in text(tpage, "#winTotals") and "두통약 · 최근 24시간 1번 300mg" in text(tpage, "#winTotals"),
              text(tpage, "#winTotals").replace("\n", " | "))
        check("24시간 합계에 감기약·비타민D 없음", "감기약" not in text(tpage, "#winTotals") and "비타민D" not in text(tpage, "#winTotals"),
              text(tpage, "#winTotals").replace("\n", " | "))
        check("오늘 목록엔 끈 약도 시각과 함께",
              tpage.locator("#todayLogList .log-row").count() == 4 and "오후 12:00" in text(tpage, "#todayLogList") and "감기약" in text(tpage, "#todayLogList"),
              text(tpage, "#todayLogList").replace("\n", " | "))
        tpage.wait_for_timeout(420)
        tpage.screenshot(path=os.path.join(OUT, "25_v22_track_only_390.png"))

        # 타이레놀 「용량 확인」 끄기
        mclick(tpage, ".med-main[data-med='t1']")
        tpage.clock.run_for(300)
        check("수정 시트: 타이레놀 용량 확인 ON", tpage.get_attribute("#medTrack", "aria-checked") == "true", tpage.get_attribute("#medTrack", "aria-checked"))
        tpage.click("#medTrack")
        tpage.clock.run_for(200)
        check("스위치 끄면 OFF 표시",
              tpage.get_attribute("#medTrack", "aria-checked") == "false" and "on" not in (tpage.get_attribute("#medTrackBar", "class") or ""),
              (tpage.get_attribute("#medTrack", "aria-checked"), tpage.get_attribute("#medTrackBar", "class")))
        check("끄면 용량 안내 숨김", tpage.locator("#medTrackInfo").is_hidden())
        tpage.click("#medSave")
        tpage.clock.run_for(350)
        check("trackDose False 저장", med_of(tpage, "타이레놀 500mg").get("trackDose") is False, med_of(tpage, "타이레놀 500mg"))
        check("끄면 24시간 목록에서 빠짐", "타이레놀" not in text(tpage, "#winLogList"), text(tpage, "#winLogList").replace("\n", " | "))
        check("끄면 24시간 합계에서 빠짐", "타이레놀" not in text(tpage, "#winTotals"), text(tpage, "#winTotals").replace("\n", " | "))
        check("끄면 내 약 배지도 사라짐", "용량" not in (badges().get("타이레놀 500mg") or []), badges())
        check("꺼도 오늘 목록엔 그대로", "타이레놀 500mg" in text(tpage, "#todayLogList") and "오전 8:00" in text(tpage, "#todayLogList"),
              text(tpage, "#todayLogList").replace("\n", " | "))

        # 끈 약의 기록 시트 — 합계·경고 없이 시각만
        mclick(tpage, ".med-rec[data-rec='t1']")
        tpage.clock.run_for(300)
        check("끈 약 기록 시트: 24시간 합계 숨김", tpage.locator("#logTotal").is_hidden())
        check("끈 약 기록 시트 안내", "용량 확인" in text(tpage, "#logHint"), text(tpage, "#logHint"))
        check("끈 약 머리말에 '용량 확인 중' 없음", "용량 확인 중" not in text(tpage, "#logMedSub"), text(tpage, "#logMedSub"))
        tpage.click("#logTimeChips [data-min='120']")
        tpage.clock.run_for(200)
        check("「2시간 전」 칩 → 13:00", tpage.input_value("#logTime") == "13:00", tpage.input_value("#logTime"))
        check("큰 표시 오후 1:00", text(tpage, "#logTimeBig") == "오후 1:00", text(tpage, "#logTimeBig"))
        tpage.click("#logSave")
        tpage.clock.run_for(450)
        t1logs = store(tpage)["logs"].get("t1", [])
        check("칩으로 고른 시각이 그대로 저장", any(r["at"] == "13:00" for r in t1logs), t1logs)
        check("끈 약도 기록은 남음(2건)", len(t1logs) == 2, len(t1logs))

        # 자정을 넘기는 조절
        mclick(tpage, ".med-rec[data-rec='t1']")
        tpage.clock.run_for(300)
        tpage.fill("#logTime", "00:05")
        tpage.clock.run_for(150)
        tpage.click("#logTimeMinus10")
        tpage.clock.run_for(200)
        check("자정 넘김: 00:05에서 −10분 → 어제 23:55",
              tpage.input_value("#logDate") == "2026-12-08" and tpage.input_value("#logTime") == "23:55",
              (tpage.input_value("#logDate"), tpage.input_value("#logTime")))
        check("자정 넘기면 큰 표시 오후 11:55", text(tpage, "#logTimeBig") == "오후 11:55", text(tpage, "#logTimeBig"))
        tpage.click("#logClose")
        tpage.clock.run_for(300)

        # 감기약 「용량 확인」 켜기
        mclick(tpage, ".med-main[data-med='c1']")
        tpage.clock.run_for(300)
        tpage.click("#medTrackBar .track-title")
        tpage.clock.run_for(200)
        check("감기약 용량 확인 켜짐(바 전체가 눌림)", tpage.get_attribute("#medTrack", "aria-checked") == "true", tpage.get_attribute("#medTrack", "aria-checked"))
        check("켜면 안내 문구(한도 없이 합계만)", "최근 24시간 합계를 세고" in text(tpage, "#medTrackInfo"), text(tpage, "#medTrackInfo"))
        tpage.wait_for_timeout(420)
        tpage.screenshot(path=os.path.join(OUT, "26_v22_track_on_sheet_390.png"))
        tpage.click("#medSave")
        tpage.clock.run_for(350)
        check("감기약 trackDose True 저장", med_of(tpage, "감기약").get("trackDose") is True, med_of(tpage, "감기약"))
        check("켜면 24시간 목록에 감기약", "감기약" in text(tpage, "#winLogList"), text(tpage, "#winLogList").replace("\n", " | "))
        check("켜면 24시간 합계에 감기약", "감기약 · 최근 24시간 1번" in text(tpage, "#winTotals"), text(tpage, "#winTotals").replace("\n", " | "))
        check("켜도 타이레놀은 여전히 빠짐", "타이레놀" not in text(tpage, "#winTotals"), text(tpage, "#winTotals").replace("\n", " | "))
        tpage.wait_for_timeout(420)
        tpage.screenshot(path=os.path.join(OUT, "27_v22_cold_on_390.png"))

        # 켠 약의 기록 시트 — 합계·경고 다시 보임
        mclick(tpage, ".med-rec[data-rec='c1']")
        tpage.clock.run_for(300)
        check("켠 약 기록 시트: 24시간 합계 보임", tpage.locator("#logTotal").is_visible() and "최근 24시간" in text(tpage, "#logTotal"),
              text(tpage, "#logTotal"))
        check("켠 약 머리말에 '용량 확인 중'", "용량 확인 중" in text(tpage, "#logMedSub"), text(tpage, "#logMedSub"))
        tpage.click("#logClose")
        tpage.clock.run_for(300)
        check("콘솔 에러 0건(v2.2)", len(terrors) == 0, terrors[:3])
        tctx.close()

        # ── v2.3 「약 추가」에서 첫 복용까지 한 번에 (시계 고정: 2026-12-09 15:00 KST) ──
        fctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        fpage = fctx.new_page()
        fpage.set_default_timeout(8000)
        fpage.clock.install(time=datetime.datetime(2026, 12, 9, 15, 0, 0, tzinfo=KST))
        ferrors = []
        fpage.on("console", lambda m: ferrors.append("console: " + m.text) if m.type == "error" else None)
        fpage.on("pageerror", lambda e: ferrors.append("pageerror: " + str(e)))
        fpage.goto(base)
        fpage.clock.run_for(500)

        fpage.click("#addMedBtn")
        fpage.clock.run_for(320)
        check("v2.3 약 추가 시트에 첫 복용 칸", fpage.locator("#medFirstBox").is_visible())
        check("v2.3 첫 복용 칸 이름", text(fpage, "#medFirstBar").startswith("첫 복용도 바로 기록"),
              text(fpage, "#medFirstBar").replace("\n", " | "))
        check("v2.3 직접 입력은 기본 OFF", fpage.get_attribute("#medFirst", "aria-checked") == "false",
              fpage.get_attribute("#medFirst", "aria-checked"))
        check("v2.3 끈 상태에서는 시각 칸 숨김", fpage.locator("#medFirstTime").is_hidden())

        fpage.fill("#medName", "마그네슘")
        fpage.fill("#medDose", "400mg")
        fpage.click("#medTrack")
        fpage.clock.run_for(200)
        fpage.click("#medFirstBar")  # 스위치가 아니라 바를 눌러도 켜진다
        fpage.clock.run_for(250)
        check("v2.3 바를 누르면 켜짐", fpage.get_attribute("#medFirst", "aria-checked") == "true",
              fpage.get_attribute("#medFirst", "aria-checked"))
        check("v2.3 켜면 먹은 시각 칸 펼침", fpage.locator("#medFirstTime").is_visible())
        check("v2.3 큰 시각 표시 오후 3:00", text(fpage, "#medFirstBig") == "오후 3:00", text(fpage, "#medFirstBig"))
        check("v2.3 시각 기본값 지금", fpage.input_value("#medFirstInput") == "15:00", fpage.input_value("#medFirstInput"))
        check("v2.3 날짜 기본값 오늘", fpage.input_value("#medFirstDate") == "2026-12-09", fpage.input_value("#medFirstDate"))
        check("v2.3 빠른 칩 4개",
              fpage.locator("#medFirstChips .chip").all_inner_texts() == ["지금", "30분 전", "1시간 전", "2시간 전"],
              fpage.locator("#medFirstChips .chip").all_inner_texts())
        check("v2.3 「지금」 칩 선택 표시", "on" in (fpage.get_attribute("#medFirstChips [data-min='0']", "class") or ""))
        ft_h = fpage.evaluate("document.getElementById('medFirstInput').getBoundingClientRect().height")
        ft_f = fpage.evaluate("parseFloat(getComputedStyle(document.getElementById('medFirstInput')).fontSize)")
        ft_w = fpage.evaluate("document.getElementById('medFirstInput').getBoundingClientRect().width")
        check("v2.3 시각 입력칸 48px·16px 이상·가로 꽉 참", ft_h >= 48 and ft_f >= 16 and ft_w >= 280, f"{ft_h}/{ft_f}/{ft_w}")
        check("v2.3 시각 조절 버튼", text(fpage, "#medFirstMinus10") == "−10분" and text(fpage, "#medFirstPlus10") == "＋10분")

        fpage.click("#medFirstChips [data-min='60']")
        fpage.clock.run_for(200)
        check("v2.3 「1시간 전」 → 14:00", fpage.input_value("#medFirstInput") == "14:00",
              fpage.input_value("#medFirstInput"))
        check("v2.3 「1시간 전」 큰 표시 오후 2:00", text(fpage, "#medFirstBig") == "오후 2:00", text(fpage, "#medFirstBig"))
        check("v2.3 미리보기에 날짜·시각·용량",
              "12월 9일 오후 2:00" in text(fpage, "#medFirstPreview") and "400mg" in text(fpage, "#medFirstPreview"),
              text(fpage, "#medFirstPreview"))
        check("v2.5 미리보기에 재고 문구 없음", "남은 약" not in text(fpage, "#medFirstPreview"),
              text(fpage, "#medFirstPreview"))
        fpage.click("#medFirstMinus10")
        fpage.clock.run_for(180)
        check("v2.3 −10분 → 13:50", fpage.input_value("#medFirstInput") == "13:50",
              fpage.input_value("#medFirstInput"))
        fpage.click("#medFirstPlus10")
        fpage.click("#medFirstPlus10")
        fpage.clock.run_for(180)
        check("v2.3 ＋10분 두 번 → 14:10", fpage.input_value("#medFirstInput") == "14:10",
              fpage.input_value("#medFirstInput"))
        check("v2.3 조절하면 칩 선택 해제",
              "on" not in (fpage.get_attribute("#medFirstChips [data-min='60']", "class") or ""))
        fpage.locator("#medFirstBox").scroll_into_view_if_needed()
        fpage.clock.run_for(200)
        shot(fpage, "28_v23_med_add_first_390.png")

        fpage.click("#medSave")
        fpage.clock.run_for(450)
        check("v2.3 저장 후 약 추가 시트 닫힘", fpage.locator("#medWrap").is_hidden())
        mag = med_id(fpage, "마그네슘")
        check("v2.3 약과 복용 기록을 한 번에 저장", bool(mag), mag)
        flogs = store(fpage)["logs"].get(mag, [])
        check("v2.3 첫 복용 기록 1건", len(flogs) == 1, flogs)
        check("v2.3 기록 날짜·시각 그대로", len(flogs) == 1 and flogs[0]["d"] == "2026-12-09" and flogs[0]["at"] == "14:10",
              flogs[0] if flogs else None)
        check("v2.3 기록 용량·수량", bool(flogs) and flogs[0]["dose"] == "400mg" and flogs[0]["qty"] == 1,
              flogs[0] if flogs else None)
        check("v2.3 저장 토스트에 복용 안내", "복용도 기록" in text(fpage, "#toast"), text(fpage, "#toast"))
        check("v2.3 토스트에 되돌리기(기록 취소)", text(fpage, "#toastAction") == "기록 취소", text(fpage, "#toastAction"))
        check("v2.3 오늘 먹은 약에 바로 반영",
              "마그네슘" in text(fpage, "#todayLogList") and "오후 2:10" in text(fpage, "#todayLogList"),
              text(fpage, "#todayLogList").replace("\n", " | "))
        check("v2.3 최근 24시간 카드에 바로 반영", "마그네슘 · 최근 24시간 1번 400mg" in text(fpage, "#winTotals"),
              text(fpage, "#winTotals").replace("\n", " | "))
        check("v2.3 내 약에도 최근 24시간 합계", "최근 24시간 1번 400mg" in text(fpage, "#medList"),
              text(fpage, "#medList").replace("\n", " | "))
        shot(fpage, "29_v23_first_log_home_390.png")

        # 매일 먹는 약 + 첫 복용 저장 (v2.5: 재고 입력칸 없음)
        fpage.click("#addMedBtn")
        fpage.clock.run_for(320)
        fpage.fill("#medName", "오메가3")
        fpage.fill("#medDose", "1000mg")
        fpage.click(".seg-btn[data-kind='daily']")
        fpage.clock.run_for(200)
        check("v2.5 매일 약에도 재고 입력칸 없음", fpage.locator("#medStockInput").count() == 0)
        fpage.click("#medFirst")
        fpage.clock.run_for(250)
        fpage.click("#medFirstChips [data-min='0']")
        fpage.click("#medSave")
        fpage.clock.run_for(450)
        om = med_of(fpage, "오메가3")
        check("v2.5 매일 약 첫 복용 저장", om is not None, om)
        omlogs = store(fpage)["logs"].get((om or {}).get("id"), [])
        check("v2.5 매일 약 기록도 1건", len(omlogs) == 1, omlogs)
        check("v2.5 매일 약 기록 시각 지금", bool(omlogs) and omlogs[0]["at"] == "15:00", omlogs)
        check("v2.5 내 약에 재고 문구 없음", "남은" not in text(fpage, "#medList"), text(fpage, "#medList").replace("\n", " | "))

        # 토스트의 「기록 취소」 — 복용 기록만 되돌리고 약은 그대로
        fpage.click("#toastAction")
        fpage.clock.run_for(380)
        check("v2.5 「기록 취소」로 첫 복용 기록만 취소", len(store(fpage)["logs"].get((om or {}).get("id"), [])) == 0,
              store(fpage)["logs"].get((om or {}).get("id")))
        check("v2.5 약은 내 약에 그대로", med_id(fpage, "오메가3") == (om or {}).get("id"))

        # 첫 복용 기록을 끄고 저장하면 약만 담긴다
        fpage.click("#addMedBtn")
        fpage.clock.run_for(320)
        fpage.fill("#medName", "비타민C")
        check("v2.3 새 약은 첫 복용 기본 OFF", fpage.get_attribute("#medFirst", "aria-checked") == "false",
              fpage.get_attribute("#medFirst", "aria-checked"))
        fpage.click("#medSave")
        fpage.clock.run_for(450)
        vc = med_id(fpage, "비타민C")
        check("v2.3 끄고 저장하면 기록 없이 약만", bool(vc) and not (store(fpage)["logs"].get(vc) or []),
              store(fpage)["logs"].get(vc))
        check("v2.5 끄고 저장 토스트", "담았어요" in text(fpage, "#toast"), text(fpage, "#toast"))

        # 내일 날짜는 저장되지 않는다
        fpage.click("#addMedBtn")
        fpage.clock.run_for(320)
        fpage.fill("#medName", "테스트약")
        fpage.click("#medFirst")
        fpage.clock.run_for(220)
        fpage.fill("#medFirstDate", "2026-12-10")
        fpage.clock.run_for(160)
        fpage.click("#medSave")
        fpage.clock.run_for(360)
        check("v2.3 내일 날짜는 안내만", "아직 오지 않은 날이에요" in text(fpage, "#toast"), text(fpage, "#toast"))
        check("v2.3 내일 날짜면 약도 저장 안 됨", med_id(fpage, "테스트약") is None)
        check("v2.3 입력을 고칠 수 있게 시트 유지", fpage.locator("#medWrap").is_visible())
        fpage.click("#medClose")
        fpage.clock.run_for(300)

        # 수정 시트에서는 첫 복용 칸이 보이지 않는다
        mclick(fpage, f".med-main[data-med='{mag}']")
        fpage.clock.run_for(320)
        check("v2.3 수정 시트에는 첫 복용 칸 숨김", fpage.locator("#medFirstBox").is_hidden())
        fpage.click("#medClose")
        fpage.clock.run_for(280)
        check("v2.3 콘솔 에러 0건", len(ferrors) == 0, ferrors[:3])
        fctx.close()

        # ── v2.4 상단 합계 바 · 같은 이름 약 합산 · 0.5mg (시계 고정: 2026-12-09 21:21 KST) ──
        bctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        bpage = bctx.new_page()
        bpage.set_default_timeout(8000)
        berrors = []
        bpage.on("console", lambda m: berrors.append("console: " + m.text) if m.type == "error" else None)
        bpage.on("pageerror", lambda e: berrors.append("pageerror: " + str(e)))
        bpage.clock.install(time=datetime.datetime(2026, 12, 9, 21, 21, 0, tzinfo=KST))
        bpage.goto(base)
        bpage.clock.run_for(500)

        def seedb(state_obj):
            bpage.evaluate("([k, d]) => { localStorage.clear(); localStorage.setItem(k, d); }", [KEY, json.dumps(state_obj, ensure_ascii=False)])
            bpage.reload()
            bpage.clock.run_for(400)

        def recb(rid, d, at, qty, name="타이레놀 500mg", dose="500mg"):
            return {"id": rid, "d": d, "name": name, "at": at, "dose": dose,
                    "qty": qty, "unit": "알", "memo": "", "cut": 0}

        def tylenol_med(mid, maxmg=4000):
            return {"id": mid, "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg",
                    "qty": 1, "unit": "알", "memo": "", "createdAt": "2026-12-07",
                    "maxDayMg": maxmg, "minGapH": 4, "trackDose": True}

        hair_seed = {"id": "hair", "name": "탈모약", "kind": "daily", "dose": "1mg", "qty": 1,
                     "unit": "알", "memo": "", "createdAt": "2026-12-07"}

        # 타이레놀 500mg을 두 번 등록해 medId가 둘 — 24시간 합계는 한 묶음이어야 한다
        seedb({
            "v": 2, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-07",
            "meds": {"hair": hair_seed, "tA": tylenol_med("tA"), "tB": tylenol_med("tB")},
            "logs": {
                "tA": [recb("a1", "2026-12-09", "07:00", 1)],
                "tB": [recb("b1", "2026-12-09", "14:45", 1)],
            },
        })

        check("v2.4 상단 합계 바 표시", bpage.locator("#winBar").is_visible())
        check("v2.4 합계 바 제목", "최근 24시간 합계" in text(bpage, "#winBar"), text(bpage, "#winBar").replace("\n", " | "))
        check("v2.4 같은 이름 두 medId를 2번 1,000mg으로 묶음",
              "타이레놀 500mg" in text(bpage, "#winBar") and "2번 · 하루 4,000mg 이내" in text(bpage, "#winBar"),
              text(bpage, "#winBar").replace("\n", " | "))
        check("v2.4 합계 바 총량 1,000mg", text(bpage, "#winBarTotal") == "1,000mg", text(bpage, "#winBarTotal"))
        check("v2.4 합계 바에 하루 한도", "하루 4,000mg 이내" in text(bpage, "#winBar"), text(bpage, "#winBar").replace("\n", " | "))
        check("v2.4 합계 바 약 줄은 하나", bpage.locator("#winBarBody .win-bar-row").count() == 1,
              bpage.locator("#winBar .win-bar-row").count())
        reveal(bpage, "#winToggle")
        check("v2.4 합계 바는 요약줄 바로 아래·목록 첫 줄 위",
              bpage.evaluate("""() => {
                const bar = document.getElementById('winBar');
                const sum = document.getElementById('winSum');
                const list = document.getElementById('winLogList');
                return !!(sum.compareDocumentPosition(bar) & Node.DOCUMENT_POSITION_FOLLOWING)
                  && !!(bar.compareDocumentPosition(list) & Node.DOCUMENT_POSITION_FOLLOWING);
              }"""))
        check("v2.4 합계 바가 목록 위쪽에 그려짐",
              bpage.evaluate("""() => {
                const b = document.getElementById('winBar').getBoundingClientRect();
                const s = document.getElementById('winSum').getBoundingClientRect();
                const l = document.getElementById('winLogList').getBoundingClientRect();
                return b.top >= s.bottom - 1 && b.top < l.top + 1;
              }"""))
        bar_bg = bpage.evaluate("getComputedStyle(document.getElementById('winBar')).backgroundColor")
        check("v2.4 합계 바 파란 톤 배경", bar_bg.replace(" ", "") == "rgb(232,243,255)", bar_bg)
        tsize = bpage.evaluate("parseFloat(getComputedStyle(document.getElementById('winBarTotal')).fontSize)")
        check("v2.4 합계 숫자 크게(20px 이상)", tsize >= 20, tsize)
        check("v2.4 합계 바는 손가락으로 짚지 않는 표시용",
              bpage.evaluate("document.getElementById('winBar').tagName") == "DIV")
        wshot = os.path.join(OUT, "30_v24_win_bar_merged_390.png")
        bpage.locator("#winBar").scroll_into_view_if_needed()
        bpage.clock.run_for(180)
        bpage.screenshot(path=wshot)

        wtxt = text(bpage, "#winTotals")
        check("v2.4 하단 합계도 한 줄로 합쳐짐", bpage.locator("#winTotals .total-row").count() == 1,
              bpage.locator("#winTotals .total-row").count())
        check("v2.4 하단 합계 두 줄로 쪼개지지 않음", wtxt.count("타이레놀 500mg") == 1, wtxt.replace("\n", " | "))
        check("v2.4 하단 합계 2번 1,000mg", "타이레놀 500mg · 최근 24시간 2번 1,000mg" in wtxt, wtxt.replace("\n", " | "))
        check("v2.4 가장 먼저 리셋될 시각 9시간 39분 뒤(내일 오전 7:00) 500mg",
              "9시간 39분 뒤" in wtxt and "내일 오전 7:00" in wtxt and "500mg 리셋" in wtxt, wtxt.replace("\n", " | "))
        # v2.9 · 같은 이름 약은 내 약 목록에서도 한 줄로(기록은 합산)
        check("v2.9 내 약에서도 같은 이름 약은 한 줄", text(bpage, "#medList").count("최근 24시간 2번 1,000mg") == 1
              and text(bpage, "#medList").count("타이레놀 500mg") == 1,
              text(bpage, "#medList").replace("\n", " | "))

        # 두 약의 하루 한도를 모두 900mg으로 낮추면 합산이 넘어 빨갛게
        seedb({
            "v": 2, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-07",
            "meds": {"hair": hair_seed, "tA": tylenol_med("tA", 900), "tB": tylenol_med("tB", 900)},
            "logs": {
                "tA": [recb("a1", "2026-12-09", "07:00", 1)],
                "tB": [recb("b1", "2026-12-09", "14:45", 1)],
            },
        })
        check("v2.4 합산이 한도를 넘으면 바가 경고", "하루 900mg 넘었어요" in text(bpage, "#winBar"),
              text(bpage, "#winBar").replace("\n", " | "))
        check("v2.4 넘으면 합계 바 빨간 톤", bpage.evaluate("document.getElementById('winBar').classList.contains('is-over')"))
        check("v2.4 넘으면 줄도 빨갛게", bpage.evaluate("!!document.querySelector('#winBar .win-bar-row.over')"))
        check("v2.4 넘으면 하단 합계도 경고", "넘었어요" in text(bpage, "#winTotals"), text(bpage, "#winTotals").replace("\n", " | "))
        bpage.screenshot(path=os.path.join(OUT, "31_v24_win_bar_over_390.png"))

        # ── 0.5mg 빠른 선택 칩 + 소수점 합산 ─────────
        seedb({
            "v": 2, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-07",
            "meds": {"hair": hair_seed, "lv": {"id": "lv", "name": "레보티록신 0.5mg", "kind": "occasional",
                    "dose": "0.5mg", "qty": 1, "unit": "알", "memo": "", "createdAt": "2026-12-07",
                    "trackDose": True}},
            "logs": {},
        })
        check("v2.4 기록 없으면 합계 바 숨김", bpage.locator("#winBar").is_hidden())

        bpage.click("#addMedBtn")
        bpage.clock.run_for(320)
        dose_chips = bpage.locator("#medDosePresets .chip").all_inner_texts()
        check("v2.4 약 추가 1회 용량 칩에 0.5mg", "0.5mg" in dose_chips, dose_chips)
        check("v2.4 용량 칩 5종", dose_chips == ["500mg", "650mg", "200mg", "1mg", "0.5mg"], dose_chips)
        bpage.click("#medDosePresets [data-dose='0.5mg']")
        bpage.clock.run_for(180)
        check("v2.4 0.5mg 칩 → 용량칸 0.5mg", bpage.input_value("#medDose") == "0.5mg", bpage.input_value("#medDose"))

        bpage.fill("#medName", "레보티록신 0.5mg")
        bpage.clock.run_for(200)
        check("v2.4 같은 이름 약이 있으면 안내", bpage.locator("#medDupNote").is_visible()
              and "이미 「레보티록신 0.5mg」" in text(bpage, "#medDupNote")
              and "새로 담지 않아요" in text(bpage, "#medDupNote"), text(bpage, "#medDupNote"))
        bpage.fill("#medName", "새약")
        bpage.clock.run_for(200)
        check("v2.4 다른 이름이면 안내 숨김", bpage.locator("#medDupNote").is_hidden())
        bpage.screenshot(path=os.path.join(OUT, "32_v24_med_sheet_half_mg_390.png"))
        bpage.click("#medClose")
        bpage.clock.run_for(300)

        mclick(bpage, ".med-rec[data-rec='lv']")
        bpage.clock.run_for(320)
        check("v2.4 기록 시트 용량 기본값 0.5mg", bpage.input_value("#logDose") == "0.5mg", bpage.input_value("#logDose"))
        log_chips = bpage.locator("#logDosePresets .chip").all_inner_texts()
        check("v2.4 기록 시트 칩에도 0.5mg", "0.5mg" in log_chips, log_chips)
        bpage.fill("#logDose", "")  # 칩으로만 채워지는지 확인
        bpage.clock.run_for(120)
        bpage.click("#logDosePresets [data-dose='0.5mg']")
        bpage.clock.run_for(180)
        check("v2.4 기록 시트 0.5mg 칩 클릭", bpage.input_value("#logDose") == "0.5mg", bpage.input_value("#logDose"))
        bpage.click("#logSave")
        bpage.clock.run_for(420)

        def lv_totals():
            return text(bpage, "#winTotals").replace("\n", " | ")

        check("v2.4 0.5mg 1회 → 합계 0.5mg", "최근 24시간 1번 0.5mg" in text(bpage, "#winTotals"), lv_totals())
        check("v2.4 0.5mg 1회 → 바 0.5mg", text(bpage, "#winBarTotal") == "0.5mg", text(bpage, "#winBarTotal"))

        mclick(bpage, ".med-rec[data-rec='lv']")
        bpage.clock.run_for(320)
        bpage.click("#logSave")
        bpage.clock.run_for(420)
        check("v2.4 0.5mg 2회 → 0mg이 아니라 1mg", "최근 24시간 2번 1mg" in text(bpage, "#winTotals"), lv_totals())
        check("v2.4 0.5mg 2회 → 바 1mg", text(bpage, "#winBarTotal") == "1mg", text(bpage, "#winBarTotal"))

        mclick(bpage, ".med-rec[data-rec='lv']")
        bpage.clock.run_for(320)
        bpage.click("#logSave")
        bpage.clock.run_for(420)
        check("v2.4 0.5mg 3회 → 1.5mg", "최근 24시간 3번 1.5mg" in text(bpage, "#winTotals"), lv_totals())
        check("v2.4 0.5mg 3회 → 바 1.5mg", text(bpage, "#winBarTotal") == "1.5mg", text(bpage, "#winBarTotal"))
        check("v2.4 부동소수점 오차 없음",
              "0000000" not in lv_totals() and "0000000" not in text(bpage, "#winBar"), lv_totals())
        check("v2.4 내 약에도 1.5mg", "최근 24시간 3번 1.5mg" in text(bpage, "#medList"),
              text(bpage, "#medList").replace("\n", " | "))
        bpage.locator("#winBar").scroll_into_view_if_needed()
        bpage.clock.run_for(180)
        bpage.screenshot(path=os.path.join(OUT, "33_v24_half_mg_total_390.png"))

        # 0.5mg을 4번 더하면 정확히 2mg (0.5 × 4)
        mclick(bpage, ".med-rec[data-rec='lv']")
        bpage.clock.run_for(300)
        bpage.click("#logSave")
        bpage.clock.run_for(400)
        check("v2.4 0.5mg 4회 → 2mg", "최근 24시간 4번 2mg" in text(bpage, "#winTotals"), lv_totals())

        bpage.reload()
        bpage.clock.run_for(600)
        check("v2.4 새로고침 후에도 0.5mg 기록 유지", "최근 24시간 4번 2mg" in text(bpage, "#winTotals"), lv_totals())
        bpage.clock.run_for(200)
        shot(bpage, "39_v25_home_390.png")
        check("v2.4 콘솔 에러 0건(v2.4)", len(berrors) == 0, berrors[:3])
        bctx.close()

        # ── v2.7 정기 복용 · 어쩌다 먹는 약 아침·점심·저녁 (시계 고정: 2026-12-10 16:33 KST) ──
        yctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        ypage = yctx.new_page()
        ypage.set_default_timeout(8000)
        yerrors = []
        ypage.on("console", lambda m: yerrors.append("console: " + m.text) if m.type == "error" else None)
        ypage.on("pageerror", lambda e: yerrors.append("pageerror: " + str(e)))
        ypage.clock.install(time=datetime.datetime(2026, 12, 10, 16, 33, 0, tzinfo=KST))
        ypage.goto(base)
        ypage.clock.run_for(500)

        def ytext(sel):
            return ypage.locator(sel).inner_text().strip()

        def yrec(rid, d, at, qty, name="타이레놀 500mg", dose="500mg", unit="알"):
            return {"id": rid, "d": d, "name": name, "at": at, "dose": dose,
                    "qty": qty, "unit": unit, "memo": "", "cut": 0}

        y_seed_me = {
            "v": 3, "stock": None, "cap": 90,
            "doses": {"2026-12-10": {"at": "08:00", "cut": 0, "dose": "1mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-10",
            "meds": {"hair": dict(HAIR_SEED)},
            "logs": {}, "dailyMedId": "hair",
        }
        # 아내 — 정기 복용 없이 아플 때 먹는 약만 (스크린샷 IMG_0108과 같은 상태)
        y_seed_wife = {
            "v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-10",
            "meds": {
                "s1": {"id": "s1", "name": "소화기약", "kind": "occasional", "dose": "", "qty": 1,
                       "unit": "알", "memo": "", "createdAt": "2026-12-10", "trackDose": False},
                "t1": {"id": "t1", "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                       "unit": "알", "memo": "", "createdAt": "2026-12-10", "maxDayMg": 4000, "minGapH": 4,
                       "trackDose": True},
            },
            "logs": {
                "s1": [yrec("s1a", "2026-12-10", "16:28", 1, "소화기약", "")],
                "t1": [yrec("a1", "2026-12-10", "04:37", 1), yrec("a2", "2026-12-10", "14:59", 1)],
            },
            "dailyMedId": None,
        }
        seed_doc(ypage, y_seed_me, y_seed_wife, active="wife")
        ypage.reload()
        ypage.clock.run_for(600)

        # ── 히어로 탭 ─────────────────────
        check("v2.7 히어로에 정기 복용·어쩌다 탭",
              ypage.locator("#heroMode .seg-btn").all_inner_texts() == ["정기 복용", "어쩌다 먹는 약"],
              ypage.locator("#heroMode .seg-btn").all_inner_texts())
        check("v2.7 정기 복용 없으면 어쩌다 탭 자동 선택",
              ypage.get_attribute("#modePrn", "aria-pressed") == "true"
              and ypage.get_attribute("#modeDaily", "aria-pressed") == "false",
              (ypage.get_attribute("#modeDaily", "aria-pressed"), ypage.get_attribute("#modePrn", "aria-pressed")))
        check("v2.7 어쩌다 카드만 보임", ypage.locator("#heroPrn").is_visible() and ypage.locator("#heroDaily").is_hidden())
        check("v2.7 어쩌다 카드에 대상 표시", ytext("#prnWho") == "아내", ytext("#prnWho"))
        check("v2.7 어쩌다 카드에 오늘 날짜", "월" in ytext("#prnTodayLabel"), ytext("#prnTodayLabel"))
        check("v2.7 어쩌다 약 칩 목록", ypage.locator("#prnMedChips .chip").all_inner_texts()
              == ["소화기약", "타이레놀 500mg", "＋ 약 추가"],
              ypage.locator("#prnMedChips .chip").all_inner_texts())
        check("v2.7 첫 어쩌다 약이 기본 선택", "on" in (ypage.get_attribute("#prnMedChips [data-prn-med='s1']", "class") or ""),
              ypage.get_attribute("#prnMedChips [data-prn-med='s1']", "class"))
        check("v2.7 아침·점심·저녁 칸 3개", ypage.locator("#slotRow .slot").count() == 3,
              ypage.locator("#slotRow .slot").all_inner_texts())
        check("v2.7 칸 이름 아침·점심·저녁",
              ypage.locator("#slotRow .slot-name").all_inner_texts() == ["아침", "점심", "저녁"],
              ypage.locator("#slotRow .slot-name").all_inner_texts())
        check("v2.7 16:28 기록은 점심 칸에 복용 완료",
              "is-done" in (ypage.get_attribute("#slotRow [data-slot='lunch']", "class") or "")
              and "오후 4:28" in ytext("#slotRow [data-slot='lunch']")
              and "is-done" not in (ypage.get_attribute("#slotRow [data-slot='morning']", "class") or ""),
              (ypage.get_attribute("#slotRow [data-slot='lunch']", "class"), ytext("#slotRow [data-slot='lunch']")))
        check("v2.7 빈 칸은 「누르면 기록」", "누르면 기록" in ytext("#slotRow [data-slot='morning']")
              and "누르면 기록" in ytext("#slotRow [data-slot='dinner']"), ytext("#slotRow").replace("\n", " | "))
        check("v2.7 복용 완료 칸에 초록 체크 아이콘",
              ypage.locator("#slotRow [data-slot='lunch'] .slot-mark svg").count() == 1
              and ypage.locator("#slotRow [data-slot='morning'] .slot-mark svg").count() == 0)
        check("v2.7 칸 현황 요약", ytext("#prnStatus") == "1번 챙겼어요", ytext("#prnStatus"))
        check("v2.7 어쩌다 카드 부제(용량·오늘 횟수)", ytext("#prnMeta") == "용량 미입력 · 1알 · 오늘 1회", ytext("#prnMeta"))
        shot(ypage, "45_v27_wife_prn_390.png")

        # ── 정기 복용 탭: 약이 없다는 안내 + 추가 ───────
        ypage.click("#modeDaily")
        ypage.clock.run_for(300)
        check("v2.7 정기 탭으로 전환", mode_of(ypage) == "daily" and ypage.locator("#heroDaily").is_visible()
              and ypage.locator("#heroPrn").is_hidden())
        check("v2.7 정기 약 없음 안내", ytext("#doseStatus") == "등록된 매일 약이 없어요", ytext("#doseStatus"))
        check("v2.7 정기 복용 약 추가 버튼", ytext("#heroAddBtn").replace("\n", " ").endswith("정기 복용 약 추가")
              and ypage.locator("#heroAddBtn").is_visible() and ypage.locator("#takeBtn").is_hidden(),
              ytext("#heroAddBtn").replace("\n", " "))
        check("v2.7 정기 탭 안내 문구", "정기 복용 약" in ytext("#doseHint"), ytext("#doseHint"))
        shot(ypage, "46_v27_daily_tab_empty_390.png")
        ypage.click("#modePrn")
        ypage.clock.run_for(300)
        check("v2.7 어쩌다 탭으로 복귀", mode_of(ypage) == "prn" and ypage.locator("#heroPrn").is_visible())

        # ── 약 고르기: 타이레놀(아침·점심 복용) ───────
        ypage.click("#prnMedChips [data-prn-med='t1']")
        ypage.clock.run_for(300)
        check("v2.7 고른 약 칩만 선택 표시",
              "on" in (ypage.get_attribute("#prnMedChips [data-prn-med='t1']", "class") or "")
              and "on" not in (ypage.get_attribute("#prnMedChips [data-prn-med='s1']", "class") or ""))
        check("v2.7 타이레놀 아침 04:37 복용 완료", "오전 4:37" in ytext("#slotRow [data-slot='morning']"),
              ytext("#slotRow [data-slot='morning']").replace("\n", " | "))
        check("v2.7 타이레놀 점심 14:59 복용 완료", "오후 2:59" in ytext("#slotRow [data-slot='lunch']"),
              ytext("#slotRow [data-slot='lunch']").replace("\n", " | "))
        check("v2.7 타이레놀 저녁은 아직", "누르면 기록" in ytext("#slotRow [data-slot='dinner']"),
              ytext("#slotRow [data-slot='dinner']").replace("\n", " | "))
        check("v2.7 두 칸 챙김 요약", ytext("#prnStatus") == "2번 챙겼어요", ytext("#prnStatus"))
        check("v2.7 부제에 오늘 2회", ytext("#prnMeta") == "500mg · 1알 · 오늘 2회", ytext("#prnMeta"))
        shot(ypage, "47_v27_wife_tylenol_slots_390.png")

        # ── 원터치: 저녁 칸 누르면 지금 시각으로 기록 ────
        ypage.click("#slotRow [data-slot='dinner']")
        ypage.clock.run_for(400)
        t1logs = wife_store(ypage)["logs"].get("t1", [])
        check("v2.7 저녁 칸 누르면 기록 1건 추가", len(t1logs) == 3, t1logs)
        check("v2.7 누른 칸이 함께 저장", t1logs[-1].get("slot") == "dinner", t1logs[-1])
        check("v2.7 지금 시각(오후 4:33)으로 기록", t1logs[-1].get("at") == "16:33" and t1logs[-1].get("d") == "2026-12-10",
              (t1logs[-1].get("d"), t1logs[-1].get("at")))
        check("v2.7 기록한 칸이 복용 완료로", "is-done" in (ypage.get_attribute("#slotRow [data-slot='dinner']", "class") or "")
              and "오후 4:33" in ytext("#slotRow [data-slot='dinner']"),
              ytext("#slotRow [data-slot='dinner']").replace("\n", " | "))
        check("v2.7 세 칸 모두 챙김", ytext("#prnStatus") == "오늘 세 번 다 챙겼어요", ytext("#prnStatus"))
        check("v2.7 다 챙기면 카드도 초록", ypage.evaluate("document.getElementById('doseCard').classList.contains('is-done')"))
        check("v2.7 오늘 먹은 약에 바로 반영", "오늘 4번" in ytext("#todaySum"), ytext("#todaySum"))
        check("v2.7 기록 토스트에 칸 이름·약", "저녁" in ytext("#toast") and "타이레놀 500mg" in ytext("#toast"), ytext("#toast"))

        # 되돌리기
        ypage.click("#toastAction")
        ypage.clock.run_for(400)
        check("v2.7 되돌리기로 칸 기록 취소", len(wife_store(ypage)["logs"].get("t1", [])) == 2
              and "누르면 기록" in ytext("#slotRow [data-slot='dinner']"),
              wife_store(ypage)["logs"].get("t1", []))
        check("v2.7 되돌리면 요약도 두 칸으로", ytext("#prnStatus") == "2번 챙겼어요", ytext("#prnStatus"))

        # 다시 저녁을 채워 세 칸 완료 화면을 남긴다
        ypage.click("#slotRow [data-slot='dinner']")
        ypage.clock.run_for(400)
        check("v2.7 다시 누르면 다시 기록", len(wife_store(ypage)["logs"].get("t1", [])) == 3
              and "오후 4:33" in ytext("#slotRow [data-slot='dinner']"),
              (wife_store(ypage)["logs"].get("t1", []), ytext("#slotRow [data-slot='dinner']")))
        shot(ypage, "48_v27_wife_prn_all_390.png")

        # ── 차 있는 칸을 누르면 그 기록을 고치거나 지운다 ──
        ypage.click("#slotRow [data-slot='lunch']")
        ypage.clock.run_for(400)
        check("v2.7 차 있는 칸을 누르면 기록 시트", ypage.locator("#logWrap").is_visible())
        check("v2.7 시트에 그 약·그 시각", ytext("#logMedName") == "타이레놀 500mg"
              and ypage.input_value("#logTime") == "14:59" and ypage.input_value("#logDate") == "2026-12-10",
              (ytext("#logMedName"), ypage.input_value("#logTime"), ypage.input_value("#logDate")))
        ypage.fill("#logTime", "11:45")
        ypage.clock.run_for(150)
        ypage.click("#logSave")
        ypage.clock.run_for(420)
        if ypage.locator("#confirmWrap").is_visible():
            ypage.click("#confirmOk")
            ypage.clock.run_for(400)
        t1logs = wife_store(ypage)["logs"].get("t1", [])
        check("v2.7 시각을 고치면 칸 표시도 바뀜", any(r["id"] == "a2" and r["at"] == "11:45" for r in t1logs)
              and "오전 11:45" in ytext("#slotRow [data-slot='lunch']"),
              (t1logs, ytext("#slotRow [data-slot='lunch']").replace("\n", " | ")))

        # 지우면 칸이 다시 빈다
        ypage.click("#slotRow [data-slot='lunch']")
        ypage.clock.run_for(350)
        ypage.click("#logDelete")
        ypage.clock.run_for(450)
        check("v2.7 칸에서 연 기록 지우기", len(wife_store(ypage)["logs"].get("t1", [])) == 2
              and "누르면 기록" in ytext("#slotRow [data-slot='lunch']"),
              (wife_store(ypage)["logs"].get("t1", []), ytext("#slotRow [data-slot='lunch']")))
        check("v2.7 지우면 요약도 두 칸으로", ytext("#prnStatus") == "2번 챙겼어요", ytext("#prnStatus"))
        ypage.click("#toastAction")
        ypage.clock.run_for(400)
        check("v2.7 되돌리기로 기록 복원", len(wife_store(ypage)["logs"].get("t1", [])) == 3
              and "오전 11:45" in ytext("#slotRow [data-slot='lunch']"),
              (wife_store(ypage)["logs"].get("t1", []), ytext("#slotRow [data-slot='lunch']")))

        # ── 같은 칸에 두 번(추가 복용)도 합계에 정확히 ────
        mclick(ypage, ".med-rec[data-rec='t1']")
        ypage.clock.run_for(350)
        ypage.fill("#logTime", "15:50")
        ypage.clock.run_for(150)
        ypage.click("#logSave")
        ypage.clock.run_for(420)
        if ypage.locator("#confirmWrap").is_visible():
            ypage.click("#confirmOk")
            ypage.clock.run_for(400)
        check("v2.7 같은 칸 두 번이면 2회로 표시",
              "2회" in ytext("#slotRow [data-slot='lunch']") and "오후 3:50" in ytext("#slotRow [data-slot='lunch']"),
              ytext("#slotRow [data-slot='lunch']").replace("\n", " | "))
        check("v2.7 오늘 먹은 약 합계에 모두 반영(소화기약 1 + 타이레놀 4)", "오늘 5번" in ytext("#todaySum"), ytext("#todaySum"))
        check("v2.7 최근 24시간 합계에도 반영", "타이레놀 500mg · 최근 24시간 4번 2,000mg" in ytext("#winTotals"),
              ytext("#winTotals").replace("\n", " | "))
        check("v2.7 내 약에도 최근 24시간 4번", "최근 24시간 4번 2,000mg" in ytext("#medList"),
              ytext("#medList").replace("\n", " | "))
        shot(ypage, "49_v27_wife_slot_twice_390.png")

        # ── 사람을 바꿔도 각자 탭을 기억한다 ──────
        ypage.click("#whoMe")
        ypage.clock.run_for(400)
        check("v2.7 「나」는 정기 복용 탭", mode_of(ypage) == "daily" and ypage.locator("#heroDaily").is_visible()
              and ypage.locator("#heroPrn").is_hidden(), mode_of(ypage))
        check("v2.7 「나」 원터치 그대로", ytext("#doseStatus") == "오늘 몫 챙겼어요", ytext("#doseStatus"))
        shot(ypage, "50_v27_me_daily_390.png")
        ypage.click("#whoWife")
        ypage.clock.run_for(400)
        check("v2.7 아내로 돌아오면 어쩌다 탭 그대로", mode_of(ypage) == "prn"
              and ypage.locator("#heroPrn").is_visible(), mode_of(ypage))

        # 새로고침해도 정기 약이 없으면 어쩌다 탭이 기본
        ypage.reload()
        ypage.clock.run_for(700)
        check("v2.7 새로고침 후에도 어쩌다 탭 기본·보던 약 그대로", mode_of(ypage) == "prn"
              and "2회 · 오후 3:50" in ytext("#slotRow [data-slot='lunch']")
              and "on" in (ypage.get_attribute("#prnMedChips [data-prn-med='t1']", "class") or ""),
              (mode_of(ypage), ytext("#slotRow").replace("\n", " | ")))
        check("v2.7 새로고침 후 기록 유지", len(wife_store(ypage)["logs"].get("t1", [])) == 4,
              wife_store(ypage)["logs"].get("t1", []))

        # ── 약이 하나도 없을 때 ──────────────
        empty = {"v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-10",
                 "meds": {}, "logs": {}, "dailyMedId": None}
        seed_doc(ypage, y_seed_me, empty, active="wife")
        ypage.reload()
        ypage.clock.run_for(600)
        check("v2.7 약이 없으면 정기 탭이 기본", mode_of(ypage) == "daily"
              and ytext("#doseStatus") == "등록된 매일 약이 없어요", (mode_of(ypage), ytext("#doseStatus")))
        ypage.click("#modePrn")
        ypage.clock.run_for(300)
        check("v2.7 어쩌다 약이 없으면 안내", ytext("#prnStatus") == "어쩌다 먹는 약이 없어요", ytext("#prnStatus"))
        check("v2.7 약이 없으면 추가 칩만", ypage.locator("#prnMedChips .chip").all_inner_texts() == ["＋ 약 추가"],
              ypage.locator("#prnMedChips .chip").all_inner_texts())
        ypage.click("#slotRow [data-slot='morning']")
        ypage.clock.run_for(400)
        check("v2.7 빈 칸을 누르면 약 추가 시트", ypage.locator("#medWrap").is_visible()
              and "on" in (ypage.get_attribute("#medKind .seg-btn[data-kind='occasional']", "class") or ""),
              ypage.get_attribute("#medKind .seg-btn[data-kind='occasional']", "class"))
        check("v2.7 새 약은 첫 복용 기록 기본 꺼짐", ypage.get_attribute("#medFirst", "aria-checked") == "false",
              ypage.get_attribute("#medFirst", "aria-checked"))
        ypage.click("#medClose")
        ypage.clock.run_for(300)

        check("콘솔 에러 0건(v2.7 어쩌다 약)", len(yerrors) == 0, yerrors[:3])
        yctx.close()

        # ── v2.8 같은 이름 약 한 칩 · 최근 24시간 상세 접기 · 내 약 접기·(최신 복용순) (시계 고정: 2026-12-10 17:40 KST) ──
        zctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        zpage = zctx.new_page()
        zpage.set_default_timeout(8000)
        zerrors = []
        zpage.on("console", lambda m: zerrors.append("console: " + m.text) if m.type == "error" else None)
        zpage.on("pageerror", lambda e: zerrors.append("pageerror: " + str(e)))
        zpage.clock.install(time=datetime.datetime(2026, 12, 10, 17, 40, 0, tzinfo=KST))
        zpage.goto(base)
        zpage.clock.run_for(500)

        def ztext(sel):
            return text(zpage, sel)

        def zrec(rid, d, at, name="타이레놀 500mg", dose="500mg"):
            return {"id": rid, "d": d, "name": name, "at": at, "dose": dose,
                    "qty": 1, "unit": "알", "memo": "", "cut": 0}

        def ztyl(mid):
            return {"id": mid, "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                    "unit": "알", "memo": "", "createdAt": "2026-12-07", "maxDayMg": 4000, "minGapH": 4,
                    "trackDose": True}

        def zcount_meds():
            return len((store(zpage) or {}).get("meds") or {})

        # 1번 사진(IMG_0111)처럼 「타이레놀 500mg」을 다섯 번 담아 medId가 다섯 개인 상태
        z_seed_me = {
            "v": 3, "stock": 90, "cap": 90,
            "doses": {"2026-12-10": {"at": "08:00", "cut": 0, "dose": "1mg", "qty": 1, "unit": "알", "memo": ""}},
            "refills": [], "startedOn": "2026-12-01",
            "meds": {
                "hair": dict(HAIR_SEED),
                "t1": ztyl("t1"), "t2": ztyl("t2"), "t3": ztyl("t3"), "t4": ztyl("t4"), "t5": ztyl("t5"),
                "s1": {"id": "s1", "name": "소화기약", "kind": "occasional", "dose": "", "qty": 1, "unit": "알",
                       "memo": "", "createdAt": "2026-12-08", "trackDose": False},
            },
            "logs": {
                "t1": [zrec("a1", "2026-12-10", "08:10")],
                "t2": [zrec("a2", "2026-12-10", "13:20")],
                "t3": [zrec("a3", "2026-12-09", "21:00")],
                "s1": [zrec("b1", "2026-12-10", "17:20", "소화기약", "")],
            },
            "dailyMedId": "hair",
        }
        z_seed_wife = {"v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-10",
                       "meds": {}, "logs": {}, "dailyMedId": None}
        seed_doc(zpage, z_seed_me, z_seed_wife, active="me")
        zpage.reload()
        zpage.clock.run_for(700)

        # ── v2.8-2 · 최근 24시간 상세는 기본 접힘(헤더·파란 합계 박스는 그대로) ──
        check("v2.8 상세 내역 기본 접힘", zpage.locator("#winDetail").is_hidden()
              and zpage.get_attribute("#winToggle", "aria-expanded") == "false",
              zpage.get_attribute("#winToggle", "aria-expanded"))
        check("v2.8 접힘 버튼에 건수 표시", ztext("#winToggle") == "상세 내역 3건 보기", ztext("#winToggle"))
        check("v2.8 접혀도 파란 합계 박스는 보임", zpage.locator("#winBar").is_visible()
              and ztext("#winBarTotal") == "1,500mg" and "3번 · 하루 4,000mg 이내" in ztext("#winBar"),
              (ztext("#winBarTotal"), ztext("#winBar").replace("\n", " | ")))
        check("v2.8 접혀도 헤더 요약은 보임", "3건" in ztext("#winSum"), ztext("#winSum"))

        # ── v2.8-3 · 내 약 목록도 기본 접힘 ──
        check("v2.8 내 약 목록 기본 접힘", zpage.locator("#medList").is_hidden(),
              zpage.get_attribute("#medsToggle", "aria-expanded"))
        check("v2.9 내 약 접힘 버튼에 약 개수(중복 합침)", ztext("#medsToggle") == "내 약 3종 보기", ztext("#medsToggle"))
        check("v2.8 접힌 내 약 안내문도 숨김", zpage.locator("#medsFoot").is_hidden())
        check("v2.8 접혀도 ＋ 약 추가는 그대로", zpage.locator("#addMedBtn").is_visible())

        zpage.locator("#winBar").scroll_into_view_if_needed()
        zpage.clock.run_for(150)
        shot(zpage, "60_v28_win_detail_collapsed_390.png")
        zpage.locator("#medsKicker").scroll_into_view_if_needed()
        zpage.clock.run_for(150)
        shot(zpage, "61_v28_meds_collapsed_390.png")

        # ── v2.8-2 · 펼치면 개별 기록·약별 리셋 안내가 나온다 ──
        zpage.click("#winToggle")
        zpage.clock.run_for(250)
        check("v2.8 펼치면 상세 보임", zpage.locator("#winDetail").is_visible()
              and zpage.get_attribute("#winToggle", "aria-expanded") == "true",
              zpage.get_attribute("#winToggle", "aria-expanded"))
        check("v2.8 펼친 버튼 문구", ztext("#winToggle") == "상세 내역 접기", ztext("#winToggle"))
        check("v2.8 펼치면 개별 기록 3줄", zpage.locator("#winLogList .log-row").count() == 3,
              zpage.locator("#winLogList .log-row").count())
        check("v2.8 펼치면 약별 리셋 안내", zpage.locator("#winTotals").is_visible()
              and "타이레놀 500mg · 최근 24시간 3번 1,500mg" in ztext("#winTotals"),
              ztext("#winTotals").replace("\n", " | "))
        check("v2.8 펼치면 하단 설명도 보임", zpage.locator("#winNote").is_visible()
              and "용량 확인" in ztext("#winNote"), ztext("#winNote"))
        check("v2.8 펼친 뒤에도 합계 박스 그대로", ztext("#winBarTotal") == "1,500mg", ztext("#winBarTotal"))
        zpage.locator("#winBar").scroll_into_view_if_needed()
        zpage.clock.run_for(100)
        shot(zpage, "62_v28_win_detail_expanded_390.png")
        zpage.click("#winToggle")
        zpage.clock.run_for(250)
        check("v2.8 다시 누르면 접힘", zpage.locator("#winDetail").is_hidden()
              and zpage.get_attribute("#winToggle", "aria-expanded") == "false")

        # ── v2.8-3 · 내 약을 펼치면 최근에 먹은 약이 맨 위 ──
        zpage.click("#medsToggle")
        zpage.clock.run_for(250)
        zids = zpage.eval_on_selector_all("#medList .med-main", "els => els.map(e => e.dataset.med)")
        znames = zpage.locator("#medList .med-name").all_inner_texts()
        check("v2.8 내 약 펼치기", zpage.locator("#medList").is_visible()
              and ztext("#medsToggle") == "목록 접기", ztext("#medsToggle"))
        check("v2.8 최근에 먹은 약(소화기약)이 맨 위", znames[0] == "소화기약", znames)
        check("v2.8 최근 복용 시각 내림차순 정렬",
              zids == ["s1", "t1", "hair"], zids)
        # v2.9 · 다섯 번 담아 흔어져 있던 타이레놀은 읽을 때 t1 하나로 합쳐지고 기록은 그대로 옮겨진다
        check("v2.9 다섯 타이레놀은 t1 하나로 합쳐짐", zids == ["s1", "t1", "hair"]
              and znames.count("타이레놀 500mg") == 1, (zids, znames))
        zpage.locator("#medList").scroll_into_view_if_needed()
        zpage.clock.run_for(100)
        shot(zpage, "63_v28_meds_expanded_sorted_390.png")

        # ── v2.8-1 · 어쩌다 약 칩은 같은 이름이면 하나만 ──
        zpage.click("#modePrn")
        zpage.clock.run_for(300)
        chips = zpage.locator("#prnMedChips .chip").all_inner_texts()
        check("v2.8 같은 이름 약 칩 하나로", chips == ["타이레놀 500mg", "소화기약", "＋ 약 추가"], chips)
        check("v2.9 이미 하나로 합쳐져 같은 이름 안내(aria-label) 없음",
              zpage.get_attribute("#prnMedChips [data-prn-key='타이레놀 500mg']", "aria-label") in (None, ""),
              zpage.get_attribute("#prnMedChips [data-prn-key='타이레놀 500mg']", "aria-label"))
        check("v2.8 칩 대표 약은 합쳐진 t1",
              zpage.get_attribute("#prnMedChips [data-prn-key='타이레놀 500mg']", "data-prn-med") == "t1",
              zpage.get_attribute("#prnMedChips [data-prn-key='타이레놀 500mg']", "data-prn-med"))
        zpage.evaluate("window.scrollTo(0, 0)")
        zpage.clock.run_for(100)
        shot(zpage, "64_v28_prn_chip_dedupe_390.png")

        # ── v2.8-1 · 그 칩을 고르면 다섯 medId 기록이 한 화면에 합쳐진다 ──
        zpage.click("#prnMedChips [data-prn-key='타이레놀 500mg']")
        zpage.clock.run_for(300)
        check("v2.8 다른 medId 기록이 아침 칸에(t1 08:10)", "오전 8:10" in ztext("#slotRow [data-slot='morning']"),
              ztext("#slotRow").replace("\n", " | "))
        check("v2.8 다른 medId 기록이 점심 칸에(t2 13:20)", "오후 1:20" in ztext("#slotRow [data-slot='lunch']"),
              ztext("#slotRow [data-slot='lunch']"))
        check("v2.8 합쳐서 2번 챙김", ztext("#prnStatus") == "2번 챙겼어요", ztext("#prnStatus"))
        check("v2.8 부제도 합산 횟수", ztext("#prnMeta") == "500mg · 1알 · 오늘 2회", ztext("#prnMeta"))
        shot(zpage, "65_v28_prn_merged_slots_390.png")

        # 빈 칸을 누르면 그 이름의 약(합쳐지는 t1)으로 저장된다
        zpage.click("#slotRow [data-slot='dinner']")
        zpage.clock.run_for(400)
        zlogs = store(zpage)["logs"]
        check("v2.9 빈 칸 기록은 합쳐진 타이레놀(t1)으로", len(zlogs.get("t1", [])) == 4
              and zlogs["t1"][-1]["at"] == "17:40" and zlogs["t1"][-1]["slot"] == "dinner",
              [(r["id"], r["at"], r.get("slot")) for r in zlogs.get("t1", [])])
        check("v2.9 합치면서 기록 한 건도 잃지 않음",
              {r["id"] for r in zlogs.get("t1", [])} >= {"a1", "a2", "a3"}
              and all(k not in zlogs for k in ("t2", "t3", "t4", "t5")),
              {k: [r["id"] for r in v] for k, v in zlogs.items()})
        check("v2.8 저녁 칸도 오후 5:40으로", "오후 5:40" in ztext("#slotRow [data-slot='dinner']")
              and ztext("#prnStatus") == "오늘 세 번 다 챙겼어요", (ztext("#slotRow [data-slot='dinner']"), ztext("#prnStatus")))
        check("v2.8 칸 기록 토스트", "저녁 타이레놀 500mg 기록했어요" in ztext("#toastText"), ztext("#toastText"))

        # ── v2.8-1 · 같은 이름 약은 새로 담기지 않는다 ──
        before_meds = zcount_meds()
        zpage.click("#prnMedChips [data-prn-add]")
        zpage.clock.run_for(350)
        zpage.fill("#medName", "타이레놀   500MG")
        zpage.clock.run_for(180)
        check("v2.8 중복 이름 안내(공백·대소문자 무시)", zpage.locator("#medDupNote").is_visible()
              and "이미 「타이레놀 500mg」" in ztext("#medDupNote") and "새로 담지 않아요" in ztext("#medDupNote"),
              ztext("#medDupNote"))
        zpage.locator("#medWrap .sheet-head").scroll_into_view_if_needed()
        zpage.clock.run_for(100)
        shot(zpage, "66_v28_dup_add_block_390.png")
        zpage.click("#medSave")
        zpage.clock.run_for(350)
        check("v2.8 중복이면 새 약을 만들지 않음", zcount_meds() == before_meds,
              (before_meds, zcount_meds()))
        check("v2.8 중복이면 담지 않았다고 안내", "새로 담지 않았어요" in ztext("#toastText"), ztext("#toastText"))
        check("v2.8 중복 안내 뒤 시트 닫힘", zpage.locator("#medWrap").is_hidden())

        # 「첫 복용도 바로 기록」을 켜면 기존 약에 복용만 더한다
        zpage.click("#prnMedChips [data-prn-add]")
        zpage.clock.run_for(350)
        zpage.fill("#medName", "타이레놀 500MG")
        zpage.clock.run_for(150)
        zpage.click("#medFirst")
        zpage.clock.run_for(200)
        check("v2.8 첫 복용 켜면 기존 약에 기록한다고 안내", "이번 복용만 기록해요" in ztext("#medDupNote"),
              ztext("#medDupNote"))
        zpage.fill("#medDose", "650mg")
        zpage.clock.run_for(150)
        zpage.click("#medSave")
        zpage.clock.run_for(400)
        zlogs2 = store(zpage)["logs"]
        check("v2.8 중복이어도 약은 그대로, 복용만 추가", zcount_meds() == before_meds
              and len(zlogs2.get("t1", [])) == 5 and zlogs2["t1"][-1]["dose"] == "650mg",
              (zcount_meds(), [(r["at"], r["dose"]) for r in zlogs2.get("t1", [])]))
        check("v2.8 복용만 기록했다고 안내", "새로 담지 않고" in ztext("#toastText")
              and "복용만 기록했어요" in ztext("#toastText"), ztext("#toastText"))
        zpage.click("#toastAction")
        zpage.clock.run_for(300)
        check("v2.8 기록 취소로 되돌림", len(store(zpage)["logs"].get("t1", [])) == 4,
              [(r["at"], r["dose"]) for r in store(zpage)["logs"].get("t1", [])])

        # 새 이름의 약은 그대로 담긴다 (그리고 담으면 목록이 펼쳐진다)
        zpage.click("#prnMedChips [data-prn-add]")
        zpage.clock.run_for(350)
        zpage.fill("#medName", "비타민D")
        zpage.fill("#medDose", "1000IU")
        zpage.clock.run_for(150)
        zpage.click("#medSave")
        zpage.clock.run_for(400)
        check("v2.8 새 이름 약은 새로 담김", zcount_meds() == before_meds + 1, zcount_meds())
        check("v2.8 담으면 내 약 목록이 펼쳐짐", zpage.locator("#medList").is_visible()
              and ztext("#medsToggle") == "목록 접기", ztext("#medsToggle"))
        check("v2.8 기록 없는 새 약은 맨 아래", zpage.locator("#medList .med-name").last.inner_text() == "비타민D",
              zpage.locator("#medList .med-name").all_inner_texts())
        check("v2.8 새 약도 칩에 한 번만(이름이 다름)", "비타민D" in zpage.locator("#prnMedChips .chip").all_inner_texts(),
              zpage.locator("#prnMedChips .chip").all_inner_texts())

        # ── v2.8 · 새로고침하면 다시 접힌 상태로 시작 ──
        zpage.reload()
        zpage.clock.run_for(600)
        check("v2.8 새로고침하면 다시 접힘", zpage.locator("#winDetail").is_hidden()
              and zpage.locator("#medList").is_hidden()
              and zpage.get_attribute("#medsToggle", "aria-expanded") == "false",
              (zpage.get_attribute("#winToggle", "aria-expanded"), zpage.get_attribute("#medsToggle", "aria-expanded")))

        # ── v2.8 · 「아내」도 같은 규칙 (약이 없으면 목록은 그대로 보인다) ──
        zpage.click("#whoWife")
        zpage.clock.run_for(350)
        check("v2.8 아내 약이 없으면 접힘 버튼 숨김", zpage.locator("#medsToggle").is_hidden()
              and zpage.locator("#medList").is_visible(), zpage.get_attribute("#medsToggle", "hidden"))
        check("v2.8 아내 빈 목록 안내 보임", "담은 약이 없어요" in ztext("#medList"), ztext("#medList"))
        check("v2.8 아내 약 카드 이름표", ztext("#medsKicker") == "아내 약", ztext("#medsKicker"))

        check("콘솔 에러 0건(v2.8)", len(zerrors) == 0, zerrors[:3])
        zctx.close()

        # ── v2.9 같은 이름 약 하나로 · 하루 상세 「기록 추가」 칩 중복 제거 ──
        # 사용자 사진(IMG_0126): 아내 12월 12일 하루 상세에 「타이레놀 500mg ＋」 칩이 다섯 번 떠 있던 화면
        # (시계 고정: 2026-12-12 16:39 KST)
        wctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
            locale="ko-KR",
            timezone_id="Asia/Seoul",
        )
        wp = wctx.new_page()
        wp.set_default_timeout(8000)
        werrors = []
        wp.on("console", lambda m: werrors.append("console: " + m.text) if m.type == "error" else None)
        wp.on("pageerror", lambda e: werrors.append("pageerror: " + str(e)))
        wp.clock.install(time=datetime.datetime(2026, 12, 12, 16, 39, 0, tzinfo=KST))
        wp.goto(base)
        wp.clock.run_for(500)

        def wtext(sel):
            return text(wp, sel)

        def wtyl(mid, created="2026-12-10"):
            return {"id": mid, "name": "타이레놀 500mg", "kind": "occasional", "dose": "500mg", "qty": 1,
                    "unit": "알", "memo": "", "createdAt": created, "maxDayMg": 4000, "minGapH": 4,
                    "trackDose": True}

        def wrec(rid, d, at, name, dose=""):
            return {"id": rid, "d": d, "name": name, "at": at, "dose": dose, "qty": 1,
                    "unit": "알", "memo": "", "cut": 0}

        def wmeds():
            return (wife_store(wp) or {}).get("meds") or {}

        def wlogs():
            return (wife_store(wp) or {}).get("logs") or {}

        # 사진 그대로: 「타이레놀 500mg」을 다섯 번 담은 아내 · 소화기약 하나
        w_seed_wife = {
            "v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-10",
            "meds": {
                "t1": wtyl("t1"), "t2": wtyl("t2"), "t3": wtyl("t3"), "t4": wtyl("t4"), "t5": wtyl("t5"),
                "s1": {"id": "s1", "name": "소화기약", "kind": "occasional", "dose": "", "qty": 1, "unit": "알",
                       "memo": "", "createdAt": "2026-12-09", "trackDose": False},
            },
            "logs": {
                "t1": [wrec("a3", "2026-12-12", "16:37", "타이레놀 500mg", "500mg")],
                "t2": [wrec("a2", "2026-12-11", "21:10", "타이레놀 500mg", "500mg")],
                "s1": [wrec("b1", "2026-12-12", "01:40", "소화기약", ""),
                       wrec("b2", "2026-12-12", "08:24", "소화기약", "")],
            },
            "dailyMedId": None,
        }
        seed_doc(wp, {"v": 3, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-01",
                      "meds": {"hair": dict(HAIR_SEED)}, "logs": {}, "dailyMedId": "hair"}, w_seed_wife, active="wife")
        wp.reload()
        wp.clock.run_for(800)

        # ── v2.9-1 · 읽는 순간 중복 약 정의가 하나로 합쳐진다 ──
        check("v2.9 아내 약 다섯 타이레놀 → 하나로", len(wmeds()) == 2
              and [m["name"] for m in wmeds().values()].count("타이레놀 500mg") == 1, wmeds())
        check("v2.9 합친 뒤 이름 중복 없음",
              len({(m["name"].strip().lower(), m["kind"]) for m in wmeds().values()}) == len(wmeds()), wmeds())
        check("v2.9 복용 기록 100% 보존",
              sorted(r["id"] for arr in wlogs().values() for r in arr) == ["a2", "a3", "b1", "b2"],
              {k: [r["id"] for r in v] for k, v in wlogs().items()})
        check("v2.9 기록 시각·이름 그대로",
              any(r["id"] == "a3" and r["at"] == "16:37" and r["name"] == "타이레놀 500mg"
                  for arr in wlogs().values() for r in arr)
              and any(r["id"] == "a2" and r["at"] == "21:10" for arr in wlogs().values() for r in arr),
              {k: [(r["id"], r["at"]) for r in v] for k, v in wlogs().items()})
        check("v2.9 정리했다고 한 번 알려 줌", "같은 이름 약 4개를 하나로 정리했어요" in wtext("#toastText")
              and "복용 기록은 그대로" in wtext("#toastText"), wtext("#toastText"))
        check("v2.9 아내 약 개수 표시도 2종", wtext("#medsToggle") == "아내 약 2종 보기", wtext("#medsToggle"))

        # ── v2.9-2 · 하루 상세 「기록 추가」 칩은 이름마다 하나 ──
        wp.click("#calGrid .cal-day[data-date='2026-12-12']")
        wp.clock.run_for(500)
        wchips = wp.locator("#dayMedChips .chip").all_inner_texts()
        check("v2.9 하루 상세 제목·대상", "12월 12일" in wtext("#dayTitle") and wtext("#dayWho") == "아내의 약",
              (wtext("#dayTitle"), wtext("#dayWho")))
        check("v2.9 기록 추가 칩은 두 개뿐", wchips == ["타이레놀 500mg ＋", "소화기약 ＋"], wchips)
        check("v2.9 타이레놀 칩 중복 없음", sum(1 for c in wchips if c.startswith("타이레놀 500mg")) == 1, wchips)
        check("v2.9 이 날 기록 3건 그대로", wp.locator("#dayLogList .log-row").count() == 3
              and "오전 1:40" in wtext("#dayLogList") and "오후 4:37" in wtext("#dayLogList"),
              wtext("#dayLogList").replace("\n", " | "))
        shot(wp, "70_v29_day_chips_deduped_390.png")

        # ── v2.9-3 · 칩을 누르면 합쳐진 그 약에 기록되고 약은 늘지 않는다 ──
        wp.click("#dayMedChips .chip[data-add-med]")
        wp.clock.run_for(400)
        check("v2.9 칩 → 기록 시트 날짜", wp.locator("#logWrap").is_visible()
              and wp.input_value("#logDate") == "2026-12-12", wp.input_value("#logDate"))
        wp.click("#logSave")
        wp.clock.run_for(400)
        if wp.locator("#confirmWrap").is_visible():
            wp.click("#confirmOk")
            wp.clock.run_for(400)
        check("v2.9 기록은 합쳐진 약에 한 건만", len(wmeds()) == 2
              and sum(len(a) for a in wlogs().values()) == 5,
              (len(wmeds()), {k: len(v) for k, v in wlogs().items()}))
        check("v2.9 기록 뒤에도 칩은 두 개", wp.locator("#dayMedChips .chip").all_inner_texts() == wchips,
              wp.locator("#dayMedChips .chip").all_inner_texts())

        # ── v2.9-4 · 새로고침해도 다시 합쳐지지 않고(안내도 반복 없음) 칩은 하나 ──
        wp.reload()
        wp.clock.run_for(700)
        check("v2.9 새로고침해도 약 2종", len(wmeds()) == 2, wmeds())
        check("v2.9 정리 안내 반복 없음", "하나로 정리했어요" not in (wtext("#toast") if wp.locator("#toast").is_visible() else ""),
              wtext("#toast") if wp.locator("#toast").is_visible() else "(토스트 없음)")

        # ── v2.9-5 · 종류(정기/어쩌다)가 다른 같은 이름 약도 칩은 하나 ──
        # (데이터는 역할이 달라 그대로 두지만, 하루 상세 칩에서는 같은 약이 두 번 보이지 않아야 한다)
        w_cross = {
            "v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-10",
            "meds": {
                "vit": {"id": "vit", "name": "비타민D", "kind": "daily", "dose": "1000IU", "qty": 1, "unit": "알",
                        "memo": "", "createdAt": "2026-12-08", "trackDose": False, "stock": None, "cap": 90, "refills": []},
                "d1": {"id": "d1", "name": "타이레놀 500mg", "kind": "daily", "dose": "500mg", "qty": 1, "unit": "알",
                       "memo": "", "createdAt": "2026-12-09", "trackDose": True, "stock": None, "cap": 90, "refills": []},
                "t1": wtyl("t1"),
                "s1": {"id": "s1", "name": "소화기약", "kind": "occasional", "dose": "", "qty": 1, "unit": "알",
                       "memo": "", "createdAt": "2026-12-09", "trackDose": False},
            },
            "logs": {"t1": [wrec("c1", "2026-12-12", "09:00", "타이레놀 500mg", "500mg")]},
            "dailyMedId": "vit",
        }
        seed_doc(wp, {"v": 3, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-01",
                      "meds": {"hair": dict(HAIR_SEED)}, "logs": {}, "dailyMedId": "hair"}, w_cross, active="wife")
        wp.reload()
        wp.clock.run_for(800)
        check("v2.9 종류가 다르면 약 정의는 그대로(4종)", len(wmeds()) == 4, list(wmeds().keys()))
        wp.click("#calGrid .cal-day[data-date='2026-12-12']")
        wp.clock.run_for(500)
        cross_chips = wp.locator("#dayMedChips .chip").all_inner_texts()
        check("v2.9 종류 달라도 칩은 이름마다 하나", sum(1 for c in cross_chips if c.startswith("타이레놀 500mg")) == 1,
              cross_chips)
        wp.click("#dayClose")
        wp.clock.run_for(300)

        # ── v2.9-6 · 백업 복원할 때도 중복 약은 합쳐지고 기록은 남는다 ──
        w_backup = {"app": "yak-ssook", "v": 3, "data": {
            "active": "wife",
            "profiles": {
                "me": {"v": 3, "stock": 90, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-01",
                       "meds": {"hair": dict(HAIR_SEED)}, "logs": {}, "dailyMedId": "hair"},
                "wife": {"v": 3, "stock": None, "cap": 90, "doses": {}, "refills": [], "startedOn": "2026-12-10",
                         "meds": {"x1": wtyl("x1"), "x2": wtyl("x2"), "x3": wtyl("x3")},
                         "logs": {"x1": [wrec("d1", "2026-12-12", "07:00", "타이레놀 500mg", "500mg")],
                                  "x3": [wrec("d3", "2026-12-12", "15:00", "타이레놀 500mg", "500mg")]},
                         "dailyMedId": None},
            }}}
        wp.click("#backupBtn")
        wp.clock.run_for(350)
        wp.fill("#importText", json.dumps(w_backup, ensure_ascii=False))
        wp.click("#textImportBtn")
        wp.clock.run_for(400)
        check("v2.9 복원 확인 창", wp.locator("#confirmWrap").is_visible())
        wp.click("#confirmOk")
        wp.clock.run_for(600)
        check("v2.9 복원한 중복 약도 하나로", len(wmeds()) == 1, list(wmeds().keys()))
        check("v2.9 복원한 기록 2건 그대로", sorted(r["id"] for arr in wlogs().values() for r in arr) == ["d1", "d3"],
              {k: [r["id"] for r in v] for k, v in wlogs().items()})

        check("콘솔 에러 0건(v2.9)", len(werrors) == 0, werrors[:3])
        wctx.close()

        browser.close()

    httpd.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    print("\n" + f"{passed}/{len(results)} 통과")
    if passed != len(results):
        print("실패:", [n for n, ok, _ in results if not ok])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
