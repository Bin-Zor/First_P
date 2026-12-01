"""Run against a fresh local demo instance: python tests/smoke.py"""
import json
import urllib.request
import urllib.error
import os

base = os.environ.get("TEST_URL", "http://127.0.0.1:5080").rstrip("/") + "/api/employees"
def call(method, path="", data=None):
    req = urllib.request.Request(base + path, data=None if data is None else json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            body = res.read()
            return res.status, json.loads(body) if body else None
    except urllib.error.HTTPError as error:
        return error.code, None

data = {"name":"Demo Test","email":"demo@example.test","department":"IT","role":"Developer"}
assert call("POST", data={**data,"email":"invalid"})[0] == 400
status, item = call("POST", data=data)
assert status == 201
path = "/" + item["id"]
try:
    assert call("GET",path)[1]["name"] == data["name"]
    assert call("PUT",path,{**data,"role":"Tester"})[0] == 200
    assert call("GET",path)[1]["role"] == "Tester"
    assert any(e["id"] == item["id"] for e in call("GET")[1])
finally:
    assert call("DELETE",path)[0] == 204
assert call("GET",path)[0] == 404
print("CRUD and validation smoke checks passed")
