"""Browser test. Start the server first, then: python e2e.py [url]"""
import sys
from playwright.sync_api import sync_playwright
URL=(sys.argv[1:] or ["http://127.0.0.1:8000"])[0]; done="#status:text-is('Finished')"
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    errors=[]
    def open_page(w,h):
        nonlocal_b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        g=nonlocal_b.new_page(viewport={"width":w,"height":h})
        g.on("pageerror",lambda e:errors.append(str(e))); g.on("console",lambda m:m.type=="error" and errors.append(m.text))
        g.goto(URL); g.wait_for_selector('#map[data-ready="true"]'); return g
    g=open_page(1200,1000); count=g.locator(".stats b").first
    assert count.inner_text()=="195"
    for a in ["nearest","2opt","annealing","genetic","ortools"]:
        g.select_option("#algo",a); g.click("#run"); g.wait_for_selector(done,timeout=60000); print(a,g.inner_text("#km"))
    g.locator("input[type=range]").fill("40"); g.click("button:text-is('Play')"); g.wait_for_timeout(1000)
    g.click("button:text-is('Pause')"); g.click("button:text-is('Restart')")
    g.wait_for_selector("#progress:has-text('to North Pole, 100%')",timeout=30000); print("sleigh returned to the pole")
    g.screenshot(path="docs/desktop.png")
    g.select_option("#cont","Europe"); europe=int(count.inner_text()); assert europe<195
    g.fill("#search","France"); g.locator("tbody input").first.uncheck(); g.wait_for_function("n=>+document.querySelector('.stats b').textContent===n",arg=europe-1,timeout=5000)
    g.click("text=Settings"); g.get_by_label("OR-Tools seconds").fill("60"); g.click("#run"); g.wait_for_timeout(1500)
    g.click("button:text-is('Stop')"); g.wait_for_selector("#status:text-is('Cancelled')")
    g.get_by_label("OR-Tools seconds").fill("1"); g.click("#run"); g.wait_for_selector(done); print("filter, exclude, cancel, rerun ok")
    g.click("text=Compare"); g.click("#compare"); g.wait_for_selector(done,timeout=250000)
    assert g.locator("#bench tbody tr").count()==5 and g.locator(".recharts-wrapper:visible").count()==3
    with g.expect_download() as dl: g.click("button:text-is('Export CSV')")
    assert len(open(dl.value.path()).read().splitlines())==6; print("csv ok"); g.screenshot(path="docs/compare.png",full_page=True)
    g.click("text=Learn the algorithm"); g.screenshot(path="docs/learn.png"); g.click("button:text-is('2opt')"); g.wait_for_selector("pre:has-text('def two_opt')")
    g.close(); m=open_page(390,800); m.screenshot(path="docs/mobile.png")
    over=m.evaluate("document.documentElement.scrollWidth-innerWidth"); assert over<=0; m.close(); t=open_page(820,1100); print("tablet overflow px",t.evaluate("document.documentElement.scrollWidth-innerWidth")); t.close()
    print("mobile overflow px",over,"errors",errors)
    assert not errors; b.close()
