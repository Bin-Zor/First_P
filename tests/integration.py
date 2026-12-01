"""Run against the published application in an isolated temporary data directory."""
import concurrent.futures
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from contextlib import contextmanager

from playwright.sync_api import sync_playwright, expect

PUBLISH = Path(sys.argv[1]).resolve()
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    PORT = sock.getsockname()[1]
BASE = f"http://127.0.0.1:{PORT}"

def request(method, path, body=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        res = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as error:
        res = error
    with res:
        data = res.read()
        content = json.loads(data) if data and "json" in res.headers.get("Content-Type", "") else data
        return res.status, content, res.headers

def api(method, suffix="", body=None, raw=None):
    return request(method, "/api/employees" + suffix, body, raw)

def check(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")
    print(f"PASS: {label}", flush=True)

@contextmanager
def server(data_file):
    env = dict(os.environ, PeopleDesk__DataFile=str(data_file), ASPNETCORE_ENVIRONMENT="Production")
    with tempfile.TemporaryFile() as logs:
        process = subprocess.Popen(["dotnet", "EmployeeManager.dll", "--urls", BASE],
                                   cwd=PUBLISH, env=env, stdout=logs, stderr=subprocess.STDOUT)
        try:
            for _ in range(60):
                if process.poll() is not None:
                    raise RuntimeError("Server exited during startup")
                try:
                    if api("GET")[0] == 200:
                        break
                except (OSError, urllib.error.URLError):
                    pass
                time.sleep(0.5)
            else:
                raise RuntimeError("Server did not start")
            yield
        except BaseException:
            logs.seek(0)
            print(logs.read().decode(errors="replace"), flush=True)
            raise
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

demo = {"name":"Demo Test","email":"demo@example.test","department":"IT","role":"Developer"}

def browser_test():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width":1280,"height":800})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(BASE)
        expect(page.locator("#total")).to_have_text("0")
        for key, value in demo.items():
            page.locator("#" + key).fill(value)
        page.locator("#save").click()
        expect(page.locator("#rows")).to_contain_text(demo["name"])
        expect(page.locator("#total")).to_have_text("1")
        expect(page.locator("#departments")).to_have_text("1")
        page.locator("#search").fill("no-match-123")
        expect(page.locator("#empty")).to_be_visible()
        page.locator("#search").fill("Demo")
        expect(page.locator("#rows")).to_contain_text(demo["name"])
        page.get_by_role("button", name="Bearbeiten").click()
        page.locator("#role").fill("<b>Tester</b>")
        page.locator("#save").click()
        expect(page.locator("#rows")).to_contain_text("<b>Tester</b>")
        check("HTML input displayed as text", page.locator("#rows b").count(), 0)
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Löschen").click()
        expect(page.locator("#total")).to_have_text("0")
        page.set_viewport_size({"width":390,"height":844})
        expect(page.locator("#editor")).to_be_visible()
        check("browser JavaScript errors", errors, [])
        browser.close()
        print("PASS: browser CRUD, search, counters and mobile viewport", flush=True)

with tempfile.TemporaryDirectory() as temp:
    data_file = Path(temp) / "employees.json"
    with server(data_file):
        status, html, headers = request("GET", "/")
        check("homepage", status, 200)
        check("homepage title", b"PeopleDesk" in html, True)
        check("security header", headers.get("X-Content-Type-Options"), "nosniff")
        check("frame protection", headers.get("X-Frame-Options"), "DENY")
        check("CSP", "frame-ancestors 'none'" in headers.get("Content-Security-Policy", ""), True)
        check("API no-store", api("GET")[2].get("Cache-Control"), "no-store")
        check("empty list", api("GET")[1], [])
        for field in demo:
            for invalid in ("", "   ", None):
                check(f"invalid {field}: {invalid!r}", api("POST", body={**demo,field:invalid})[0], 400)
        for field, limit in {"name":100,"email":254,"department":80,"role":80}.items():
            check(f"length limit {field}", api("POST", body={**demo,field:"x"*(limit+1)})[0], 400)
        check("invalid email", api("POST",body={**demo,"email":"invalid"})[0],400)
        check("malformed JSON", api("POST",raw=b"{")[0],400)
        missing = "/" + str(uuid.uuid4())
        for method in ("GET","PUT","DELETE"):
            check(f"missing ID {method}", api(method,missing,body=demo if method=="PUT" else None)[0],404)
        status, item, headers = api("POST",body={**demo,"name":"  Demo Test  "})
        check("create",status,201)
        suffix = "/" + item["id"]
        check("trim input",item["name"],"Demo Test")
        check("location header",headers.get("Location"),"/api/employees"+suffix)
        check("read",api("GET",suffix)[1],item)
        check("invalid update",api("PUT",suffix,body={**demo,"name":""})[0],400)
        check("unchanged after invalid update",api("GET",suffix)[1],item)
        check("update",api("PUT",suffix,body={**demo,"role":"Tester"})[0],200)
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
            created=list(pool.map(lambda i: api("POST",body={**demo,"name":f"Concurrent {i}"}),range(12)))
        check("concurrent create statuses", [x[0] for x in created],[201]*12)
        check("unique IDs",len({x[1]["id"] for x in created}),12)
        check("all records retained",len(api("GET")[1]),13)
        for _, record, _ in created:
            check("delete concurrent record",api("DELETE","/"+record["id"])[0],204)
    with server(data_file):
        check("persisted after restart",api("GET",suffix)[1]["role"],"Tester")
        check("persisted count",len(api("GET")[1]),1)
        check("delete",api("DELETE",suffix)[0],204)
        check("deleted record",api("GET",suffix)[0],404)
        check("repeat delete",api("DELETE",suffix)[0],404)
        browser_test()
    with server(data_file):
        check("deletion persisted after restart",api("GET")[1],[])
print("All integration and browser checks passed.",flush=True)
