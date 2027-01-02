"""Local/CI browser smoke test; no live sensor service or provider credentials."""
import sys, subprocess, os, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parents[2]
procs=[]
def start(command,cwd,env=None):
    procs.append(subprocess.Popen(command,cwd=cwd, env={**os.environ,**(env or {})}))
def ready(url):
    for _ in range(80):
        try:
            if urllib.request.urlopen(url,timeout=1).status == 200:
                return
        except Exception:
            time.sleep(.5)
    raise RuntimeError(f"Not ready: {url}")
try:
    start([sys.executable,"-m","uvicorn","app:app","--host","127.0.0.1","--port","43131"],root/"backend")
    start(["npm","run","dev","--","--host","127.0.0.1","--port","43132","--strictPort"],root/"frontend",{"VITE_API_URL":"http://127.0.0.1:43131"})
    ready("http://127.0.0.1:43131/health")
    ready("http://127.0.0.1:43132/")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=["--no-sandbox"])
        for width,height,motion in [(1440,1000,"no-preference"),(390,844,"reduce")]:
            ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion=motion)
            page=ctx.new_page()
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto("http://127.0.0.1:43132/",wait_until="networkidle")
            page.get_by_role("heading",name="Read the air. Understand the data.").wait_for()
            assert page.get_by_text("bundled examples, not live measurements",exact=False).is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
            page.keyboard.press("Tab")
            assert page.get_by_role("link",name="Skip to content").evaluate("(el) => el === document.activeElement")
            filter=page.get_by_role("searchbox",name="Search cities")
            filter.fill("Pune")
            assert page.get_by_role("row",name="Pune",exact=False).count()==1
            filter.fill("not a city")
            assert page.get_by_text("No matching example city.",exact=False).is_visible()
            filter.fill("")
            page.get_by_role("combobox",name="Sort cities").select_option("lowest")
            assert page.locator(".city-table tbody tr").first.get_by_text("Bangalore").is_visible()
            page.screenshot(path=f"aqi-{width}.png")
            page.get_by_role("link",name="Air Quality Assistant",exact=True).click()
            page.get_by_role("heading",name="Urban air quality assistant").wait_for()
            page.get_by_label("Choose city").select_option("Pune")
            page.get_by_role("textbox",name="Ask about air quality").fill("Explain the AQI categories")
            page.get_by_role("button",name="Send message").click()
            page.locator(".assistant-response-meta").wait_for(timeout=15000)
            assert page.locator(".assistant-response-meta").get_by_text("No observation timestamp").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
            assert not errors, errors
            page.screenshot(path=f"aqi-assistant-{width}.png",full_page=True)
            ctx.close()
            print(f"AQI {width}px: filter, sort, empty state, provenance, assistant endpoint and no overflow.")
        browser.close()
finally:
    for p in procs:
        p.terminate()
