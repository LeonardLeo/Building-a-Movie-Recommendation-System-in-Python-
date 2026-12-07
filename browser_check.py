"""Capture and verify the real catalogue interface."""
import base64
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
from catalogue import load_catalogue
from discovery import Discovery, make_handler

movies,_=load_catalogue()
app=Discovery(movies)
server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(app))
thread=Thread(target=server.serve_forever,daemon=True)
thread.start()
url=f"http://127.0.0.1:{server.server_port}"
out=Path("results")
out.mkdir(exist_ok=True)
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for name,width,height,size in [("desktop",1366,900,6),("mobile",390,844,4)]:
            page=browser.new_page(viewport={"width":width,"height":height})
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(url+"/") else route.abort())
            page.goto(url)
            expect(page.locator("#result-title")).to_have_text("Similar to The Godfather",timeout=20000)
            expect(page.locator("#results h3").first).to_have_text("The Godfather Part II")
            expect(page.locator("#results li")).to_have_count(size)
            def capture(view):
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                shot=page.screenshot(full_page=True,type="jpeg",quality=85)
                (out/f"{name}_{view}.jpg").write_bytes(shot)
                data=base64.b64encode(shot).decode()
                for i in range(0,len(data),6000):
                    print(f"FILM_SHOT_{name}_{view}_{i//6000} "+data[i:i+6000],flush=True)
            capture("title")
            page.locator("#next").click()
            expect(page.locator("#range")).to_have_text(f"{size+1}–{size*2} of 30")
            page.locator("#prev").click()
            page.locator("#genre-mode").click()
            page.locator("#genres").get_by_role("button",name="Crime",exact=True).click()
            page.locator("#genres").get_by_role("button",name="Drama",exact=True).click()
            page.locator("#genre-submit").click()
            expect(page.locator("#result-title")).to_have_text("Crime + Drama")
            expect(page.locator("#results li")).to_have_count(size)
            capture("genre")
            page.locator("#title-mode").click()
            page.locator("#query").fill("zzzz-no-title")
            page.locator("#search-form button").click()
            expect(page.locator("#search-status")).to_contain_text("No matching titles")
            assert not errors, errors
            page.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)
print("DISCOVERY_BROWSER_PASS")
