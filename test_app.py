#!/usr/bin/env python3
"""약쏘옥 · 자동 검증

    LD_LIBRARY_PATH=/workspace/.browserlibs/lib python3 test_app.py

검증 항목
  · PWA 자원(manifest·sw·robots·아이콘)과 첫 화면, 서비스워커 등록
  · 오늘 복용 원터치 → 복용 완료(시각) 표시 → 오늘 기록 취소
  · 남은 약: 초기 미설정 → 90알 입력 → 복용 시 1알 차감 → 7알 이하 배지 → 0알 경고
  · 달력: 오늘 강조, 지난 날짜 탭으로 기록 추가/해제, 미래 날짜 비활성
  · 통계: 이번 달 복용률·먹은 날·연속 복용일
  · 백업: JSON 파일 내려받기, JSON 복사, 텍스트 붙여넣기 복원(확인 창)
  · 새로고침 후 localStorage 유지
  · 시트 열림 중 배경 스크롤 잠금, 닫으면 해제
  · 아이폰 화면 고정(viewport 메타·입력칸 16px 이상·가로 넘침 없음), noindex/robots
  · 콘솔 에러 0건 (390×844 · 1280×800)
"""
import functools
import http.server
import json
import os
import socketserver
import threading

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/workspace/downloads/yak_ssook"

results = []


def check(name, cond, detail=""):
    ok = bool(cond)
    results.append((name, ok, detail))
    print(("PASS  " if ok else "FAIL  ") + name + ((" · " + str(detail)) if detail else ""))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=HERE)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def text(page, sel):
    return page.locator(sel).inner_text().strip()


def shot(page, name):
    page.evaluate("const t=document.getElementById('toast'); if(t) t.hidden = true;")
    page.wait_for_timeout(180)
    page.screenshot(path=os.path.join(OUT, name))


def store(page):
    return page.evaluate("JSON.parse(localStorage.getItem('yak-ssook.v1') || 'null')")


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
        page.wait_for_timeout(500)

        # ── PWA 자원 ─────────────────────────────
        man = page.evaluate("fetch('./manifest.webmanifest').then(r=>r.json())")
        check("manifest 이름·표시 방식", man["name"].startswith("약쏘옥") and man["display"] == "standalone", man["name"])
        check("manifest 아이콘 3종", len(man["icons"]) == 3, len(man["icons"]))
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

        # ── 첫 화면 ─────────────────────────────
        check("제목 약쏘옥", text(page, ".brand-title") == "약쏘옥", text(page, ".brand-title"))
        check("오늘 날짜 표시", "12월" in text(page, "#todayLabel") or "월" in text(page, "#todayLabel"), text(page, "#todayLabel"))
        check("첫 상태: 아직 안 먹었어요", text(page, "#doseStatus") == "아직 안 먹었어요", text(page, "#doseStatus"))
        check("첫 상태: 남은 약 미설정(—)", text(page, "#stockNum") == "—", text(page, "#stockNum"))
        check("첫 상태: 알 수 입력 버튼", text(page, "#refillBtn") == "알 수 입력", text(page, "#refillBtn"))
        check("첫 상태: 복용률 0%", text(page, "#rateNum") == "0%", text(page, "#rateNum"))
        check("오늘 버튼 문구", "오늘 탈모약 먹었어요" in text(page, "#takeBtn"), text(page, "#takeBtn").replace("\n", " "))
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

        # ── 오늘 복용 ─────────────────────────────
        page.click("#takeBtn")
        page.wait_for_timeout(300)
        check("복용 완료 상태로 전환", page.locator("#doseDone").is_visible() and page.locator("#doseAction").is_hidden())
        check("복용 완료 문구", "오늘 복용 완료" in text(page, "#doseDone"), text(page, "#doseDone").replace("\n", " / "))
        check("복용 시각 표시", "에 기록했어요" in text(page, "#doneTime"), text(page, "#doneTime"))
        check("오늘 몫 챙겼어요", text(page, "#doseStatus") == "오늘 몫 챙겼어요", text(page, "#doseStatus"))
        st = store(page)
        check("localStorage에 오늘 기록", st and today in st["doses"], list((st or {}).get("doses", {}).keys()))
        shot(page, "02_home_done_390.png")

        page.click("#undoToday")
        page.wait_for_timeout(250)
        check("오늘 기록 취소 → 다시 안 먹음", text(page, "#doseStatus") == "아직 안 먹었어요" and page.locator("#takeBtn").is_visible())
        check("취소 후 localStorage 기록 삭제", today not in (store(page)["doses"]), list(store(page)["doses"].keys()))

        # ── 남은 약 설정 ─────────────────────────
        page.click("#refillBtn")
        page.wait_for_timeout(300)
        check("약 채우기 시트 열림", page.locator("#stockWrap").is_visible())
        check("시트 열림 중 배경 스크롤 잠금", "modal-open" in page.evaluate("document.body.className"))
        input_font = page.evaluate("parseFloat(getComputedStyle(document.getElementById('stockInput')).fontSize)")
        check("숫자 입력칸 16px 이상", input_font >= 16, input_font)
        page.click("[data-add='90']")
        page.wait_for_timeout(150)
        check("+90알 빠른 채우기", page.input_value("#stockInput") == "90", page.input_value("#stockInput"))
        check("채우기 미리보기", "90알" in text(page, "#stockPreview"), text(page, "#stockPreview"))
        shot(page, "03_stock_sheet_390.png")
        page.click("#stockSave")
        page.wait_for_timeout(350)
        check("저장 후 시트 닫힘", page.locator("#stockWrap").is_hidden())
        check("시트 닫힌 뒤 스크롤 잠금 해제", "modal-open" not in page.evaluate("document.body.className"))
        check("남은 약 90알", text(page, "#stockNum") == "90", text(page, "#stockNum"))
        check("남은 약 90일치 안내", "90일치" in text(page, "#stockMeta"), text(page, "#stockMeta"))
        check("저장된 재고 90", store(page)["stock"] == 90, store(page)["stock"])
        check("7알 초과 시 배지 숨김", page.locator("#stockAlert").is_hidden())

        # ── 복용 시 1알 차감 ─────────────────────
        page.click("#takeBtn")
        page.wait_for_timeout(300)
        check("복용 후 89알", text(page, "#stockNum") == "89", text(page, "#stockNum"))
        check("완료 문구에 남은 약", "89알 남음" in text(page, "#doneTime"), text(page, "#doneTime"))
        check("저장된 재고 89", store(page)["stock"] == 89, store(page)["stock"])

        # ── 7알 이하 배지 ────────────────────────
        page.click("#refillBtn")
        page.wait_for_timeout(250)
        page.fill("#stockInput", "7")
        page.wait_for_timeout(120)
        check("직접 입력 미리보기", "7알" in text(page, "#stockPreview"), text(page, "#stockPreview"))
        page.click("#stockSave")
        page.wait_for_timeout(350)
        check("7알이면 처방전 배지", page.locator("#stockAlert").is_visible() and "처방전 받을 때가 다가와요" in text(page, "#stockAlert"), text(page, "#stockAlert"))
        check("배지에 남은 알 수", "7알 남음" in text(page, "#stockAlertTxt"), text(page, "#stockAlertTxt"))
        shot(page, "04_home_low_stock_390.png")

        page.click("#refillBtn")
        page.wait_for_timeout(250)
        page.fill("#stockInput", "0")
        page.click("#stockSave")
        page.wait_for_timeout(320)
        check("0알이면 다 떨어짐 경고", "약이 다 떨어졌어요" in text(page, "#stockAlert"), text(page, "#stockAlert"))
        check("0알 경고 스타일", page.evaluate("document.getElementById('stockAlert').classList.contains('is-out')"))

        # 다시 90알로
        page.click("#refillBtn")
        page.wait_for_timeout(250)
        page.fill("#stockInput", "90")
        page.click("#stockSave")
        page.wait_for_timeout(320)
        check("90알로 복구", text(page, "#stockNum") == "90", text(page, "#stockNum"))

        # ── 달력 ─────────────────────────────
        page.locator(f"#calGrid [data-date='{today}']")
        check("달력 오늘 강조", "today" in (page.get_attribute(f"#calGrid [data-date='{today}']", "class") or ""))
        check("달력 오늘 복용 표시", "taken" in (page.get_attribute(f"#calGrid [data-date='{today}']", "class") or ""))
        future = page.evaluate("""(() => {
          const d = new Date(); d.setDate(d.getDate() + 1);
          const p = n => String(n).padStart(2, '0');
          return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}`;
        })()""")
        if page.locator(f"#calGrid [data-date='{future}']").count():
            check("미래 날짜 비활성", page.locator(f"#calGrid [data-date='{future}']").is_disabled())

        page.click(f"#calGrid [data-date='{yesterday}']")
        page.wait_for_timeout(300)
        check("지난 날짜 탭 → 복용 기록 추가", "taken" in (page.get_attribute(f"#calGrid [data-date='{yesterday}']", "class") or ""))
        check("지난 날짜 기록 시 재고 차감", store(page)["stock"] == 89, store(page)["stock"])
        check("지난 날짜 기록 토스트", "복용으로 기록" in text(page, "#toast"), text(page, "#toast"))
        check("먹은 날 2일", text(page, "#monthNum") == "2일", text(page, "#monthNum"))
        check("연속 복용 2일", text(page, "#streakNum") == "2일", text(page, "#streakNum"))
        check("이번 달 복용률 100%", text(page, "#rateNum") == "100%", text(page, "#rateNum"))
        shot(page, "05_calendar_390.png")

        page.click(f"#calGrid [data-date='{yesterday}']")
        page.wait_for_timeout(280)
        check("지난 날짜 다시 탭 → 기록 해제", "taken" not in (page.get_attribute(f"#calGrid [data-date='{yesterday}']", "class") or ""))
        check("해제 시 재고 복구", store(page)["stock"] == 90, store(page)["stock"])

        # 다시 이틀치로 (백업 검증용)
        page.click(f"#calGrid [data-date='{yesterday}']")
        page.wait_for_timeout(260)

        # ── 아이폰 알림 팁 ───────────────────────
        page.click(".tip-summary")
        page.wait_for_timeout(250)
        check("알림 팁 접히는 카드", page.locator(".tip-body").is_visible())
        page.click(".tip-summary")

        # ── 백업 ─────────────────────────────
        page.click("#backupBtn")
        page.wait_for_timeout(320)
        check("백업 시트 열림", page.locator("#backupWrap").is_visible())
        check("백업 정보 표시", "복용 기록 2일" in text(page, "#backupInfo"), text(page, "#backupInfo"))
        shot(page, "06_backup_sheet_390.png")

        with page.expect_download() as dl_info:
            page.click("#exportBtn")
        dl = dl_info.value
        path = dl.path()
        check("JSON 파일 이름", dl.suggested_filename == f"yak-ssook-backup-{today}.json", dl.suggested_filename)
        payload = json.loads(open(path, encoding="utf-8").read())
        check("JSON 파일 내용(앱·기록)", payload.get("app") == "yak-ssook" and len(payload["data"]["doses"]) == 2, payload.get("app"))

        page.click("#copyBtn")
        page.wait_for_timeout(300)
        clip = page.evaluate("navigator.clipboard.readText()")
        try:
            clip_json = json.loads(clip)
        except Exception:
            clip_json = None
        check("JSON 복사(클립보드)", clip_json is not None and clip_json.get("app") == "yak-ssook")

        # 텍스트 복원
        restored = {
            "app": "yak-ssook",
            "v": 1,
            "data": {
                "stock": 42,
                "cap": 90,
                "doses": {
                    day_before: {"at": "07:40", "cut": 1},
                    yesterday: {"at": "08:05", "cut": 1},
                    today: {"at": "08:10", "cut": 1},
                },
                "refills": [{"at": day_before, "amount": 90, "total": 90}],
                "startedOn": day_before,
            },
        }
        page.fill("#importText", json.dumps(restored, ensure_ascii=False))
        page.click("#textImportBtn")
        page.wait_for_timeout(350)
        check("복원 확인 창", page.locator("#confirmWrap").is_visible())
        check("확인 창에 바뀔 기록 수", "3일" in text(page, "#confirmDesc"), text(page, "#confirmDesc"))
        page.click("#confirmOk")
        page.wait_for_timeout(450)
        check("복원 후 시트 닫힘", page.locator("#backupWrap").is_hidden())
        check("복원된 재고 42", text(page, "#stockNum") == "42", text(page, "#stockNum"))
        check("복원된 기록 3일", page.evaluate("Object.keys(JSON.parse(localStorage.getItem('yak-ssook.v1')).doses).length") == 3)
        check("복원 후 먹은 날 3일", text(page, "#monthNum") == "3일", text(page, "#monthNum"))
        check("복원 후 연속 3일", text(page, "#streakNum") == "3일", text(page, "#streakNum"))

        # ── 새로고침 유지 ────────────────────────
        page.reload()
        page.wait_for_timeout(600)
        check("새로고침 후 기록 유지", text(page, "#stockNum") == "42" and store(page)["stock"] == 42, text(page, "#stockNum"))
        check("새로고침 후 복용 완료 유지", text(page, "#doseStatus") == "오늘 몫 챙겼어요", text(page, "#doseStatus"))
        shot(page, "07_home_restored_390.png")

        # ── 화면 고정 ────────────────────────────
        vp = page.evaluate("document.querySelector('meta[name=viewport]').content")
        check("viewport 확대 금지", all(k in vp for k in ["maximum-scale=1.0", "user-scalable=no", "viewport-fit=cover"]), vp)
        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check("가로 넘침 없음", overflow <= 1, overflow)
        small_inputs = page.evaluate("""(() => {
          return [...document.querySelectorAll('input, textarea, select')]
            .filter(e => e.offsetParent !== null)
            .map(e => parseFloat(getComputedStyle(e).fontSize))
            .filter(v => v < 16).length;
        })()""")
        check("모든 입력칸 16px 이상", small_inputs == 0, small_inputs)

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
        shot(dpage, "08_desktop_1280.png")
        check("콘솔 에러 0건(데스크톱)", len(derrors) == 0, derrors[:3])

        browser.close()

    httpd.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    print("\n" + f"{passed}/{len(results)} 통과")
    if passed != len(results):
        print("실패:", [n for n, ok, _ in results if not ok])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
