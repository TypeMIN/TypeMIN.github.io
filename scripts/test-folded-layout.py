"""Run after npm run build. Pass the starter's responsive-profiles.mjs as argv[1]."""
import argparse
import functools
import json
import os
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


parser = argparse.ArgumentParser()
parser.add_argument("profiles", type=Path)
parser.add_argument("--dist", type=Path, default=Path("dist"))
parser.add_argument("--capture", type=Path)
parser.add_argument("--baseline-only", action="store_true")
args = parser.parse_args()
profiles = json.loads(subprocess.check_output([
    "node", "--input-type=module", "-e",
    "const p = await import(process.argv[1]); console.log(JSON.stringify([...p.mobileProfiles, ...p.desktopProfiles]))",
    args.profiles.resolve().as_uri(),
]))
# Run every named layout on the installed engine. Desktop entries repeat
# the same geometry for both engines in the canonical module.
selected = {p["name"]: p for p in profiles}
server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=args.dist))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f"http://127.0.0.1:{server.server_port}"
routes = ["/", "/webapp-projects/", "/portfolio/", "/about/", "/portfolio/what-should-eat/"]
visits = 0
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    for name, profile in selected.items():
        if args.baseline_only and name != "iPhone Duo cover portrait":
            continue
        page = browser.new_page(viewport={k: profile[k] for k in ("width", "height")},
                                is_mobile=profile["mobile"], has_touch=profile["mobile"])
        page.context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/") else route.abort())
        for path in routes:
            assert page.goto(origin + path).ok
            compact = profile["height"] <= 650 and profile["width"] <= 680
            if compact:
                page.evaluate("""() => {
                    const pill = document.body.appendChild(document.createElement('div'));
                    pill.id = 'system-pill';
                    pill.style.cssText = 'position:fixed;left:84%;right:2%;top:3%;height:21%;border-radius:99px;background:#17181b;z-index:9999';
                }""")
            if name == "iPhone Duo cover portrait" and path == "/" and args.capture:
                page.screenshot(path=args.capture)
            if args.baseline_only:
                break
            if path == "/":
                header = page.locator(".site-header")
                top = header.bounding_box()["y"]
                page.evaluate("window.scrollTo({top: 320, behavior: 'instant'})")
                assert page.evaluate("scrollY >= Math.min(300, document.documentElement.scrollHeight - innerHeight)")
                assert abs(header.bounding_box()["y"] - top) < 1 and top == 0
                if args.capture and name == "iPhone Duo cover portrait":
                    page.screenshot(path=args.capture.with_stem(args.capture.stem + "-scroll"))
                if compact:
                    action = page.locator(".header-github")
                    destination = action.get_attribute("href")
                    page.context.route(destination, lambda route: route.fulfill(body="Local GitHub fixture"))
                    with page.expect_popup() as popup:
                        action.tap()
                    popup.value.wait_for_load_state()
                    assert popup.value.url.rstrip("/") == destination.rstrip("/")
                    popup.value.close()
                page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
            if compact and path == "/":
                title = page.locator(".brand-name")
                original = title.inner_text()
                title.evaluate("el => el.textContent = 'TypeMIN'.repeat(64)")
                brand = page.locator(".wordmark").bounding_box()
                action = page.locator(".header-github").bounding_box()
                assert brand["x"] + brand["width"] < action["x"]
                assert abs(brand["y"] - action["y"]) < 1
                assert action["x"] + action["width"] < profile["width"] * .84
                title.evaluate("(el, text) => el.textContent = text", original)
            for link in page.locator(".site-header a:visible").all():
                assert link.evaluate("""el => {
                    const b = el.getBoundingClientRect(), pill = document.querySelector('#system-pill')?.getBoundingClientRect();
                    const hit = document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);
                    return el.contains(hit) && (!pill || b.right <= pill.left || b.left >= pill.right ||
                        b.bottom <= pill.top || b.top >= pill.bottom);
                }"""), (name, path, link.inner_text())
                link.focus()
                assert link.evaluate("el => el === document.activeElement")
                link.click(trial=True)
            if path == "/":
                assert page.locator(".featured-project, .project-placeholder").count() == 8
                launch = page.locator(".featured-project[target=_blank]").first
                destination = launch.get_attribute("href")
                page.context.route(destination, lambda route: route.fulfill(body="Local launch fixture"))
                with page.expect_popup() as popup:
                    launch.click()
                popup.value.wait_for_load_state()
                assert popup.value.url.rstrip("/") == destination.rstrip("/")
                popup.value.close()
            # The schema has no text-length ceiling. Exercise a long unbroken token.
            page.locator("main :is(h1,h2,h3,p)").evaluate_all(
                "els => els.forEach(el => el.append('한'.repeat(256)))")
            assert page.evaluate("document.documentElement.scrollWidth") <= profile["width"], (name, path)
            visits += 1
        if not args.baseline_only:
            page.get_by_role("navigation").get_by_text("Portfolio", exact=True).click()
            assert page.url == origin + "/portfolio/"
            assert page.locator("nav [aria-current=page]").inner_text() == "Portfolio"
            page.locator(".project-card h2 a").first.click()
            assert page.locator(".project-detail").count() == 1
        page.close()
        print(name, "passed", flush=True)
    browser.close()
server.server_close()
print(f"{visits} route/profile cases verified")
