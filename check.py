#!/usr/bin/env python3
"""Checks the joinedcontext open-data MCP connector against the Claude Connectors Directory rules.

Usage: python3 check.py [MCP_URL]   (default: the production connector)
Exit code 0 when every check passes. Standard library only.
"""
import json
import sys
import urllib.error
import urllib.request

MCP_URL = sys.argv[1] if len(sys.argv) > 1 else "https://api.smartcity.joinedcontext.com/api/mcp"
SITE = "https://opendata.smartcity.joinedcontext.com/en"
PAGES = ["connector", "privacy", "terms", "support"]  # docs, privacy policy, terms, support contact
HEADERS = {"content-type": "application/json", "accept": "application/json, text/event-stream"}

failures = []


class BadAnswer(Exception):
    """The connector answered, with something that is no JSON-RPC result."""


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
    if not ok:
        failures.append(name)


def rpc(method, params=None, rid=1):
    body = json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}}).encode()
    req = urllib.request.Request(MCP_URL, data=body, headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode()
        if resp.headers.get_content_type() == "text/event-stream":
            raw = next((line[5:] for line in raw.splitlines() if line.startswith("data:")), "")
    try:
        msg = json.loads(raw)
    except json.JSONDecodeError as e:
        raise BadAnswer(f"{method}: the answer is no JSON: {e}") from e
    if not isinstance(msg, dict) or not ("error" in msg or "result" in msg):
        raise BadAnswer(f"{method}: the answer has neither a result nor an error")
    if "error" in msg:
        raise BadAnswer(f"{method}: {msg['error']}")
    return msg["result"]


def member(value, name, kind, where):
    """value[name] when it is a kind, else None and a failed check that names the member."""
    found = value.get(name) if isinstance(value, dict) else None
    if isinstance(found, kind):
        return found
    check(f"{where}: {name} is a {kind.__name__}", False, f"got {type(found).__name__}")
    return None


def call(tool, arguments):
    result = rpc("tools/call", {"name": tool, "arguments": arguments}, rid=3)
    if not isinstance(result, dict):
        check(f"tools/call {tool}", False, f"the result is a {type(result).__name__}")
        return {}
    check(f"tools/call {tool}", not result.get("isError") and bool(result.get("content")))
    return result


def main():
    try:
        init = rpc("initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "joinedcontext-connector-check", "version": "1"},
        })
    except urllib.error.HTTPError as e:
        check("initialize without a token (no OAuth needed for open data)", False, f"HTTP {e.code}")
        return
    member(init, "capabilities", dict, "initialize")
    version = member(init, "protocolVersion", str, "initialize")
    check("initialize without a token (no OAuth needed for open data)", True, f"protocol {version}")

    tools = member(rpc("tools/list", rid=2), "tools", list, "tools/list") or []
    check("tools/list returns tools", len(tools) > 0, f"{len(tools)} tools")
    named = [t for t in tools if member(t, "name", str, "tools/list: a tool")]
    for t in named:
        ann = t.get("annotations") or {}
        title = t.get("title") or ann.get("title")
        check(f"tool {t['name']}: title", bool(title), title or "missing")
        # Claude needs one of the two hints; ChatGPT needs all three as explicit booleans.
        for hint in ("readOnlyHint", "destructiveHint", "openWorldHint"):
            check(f"tool {t['name']}: {hint}", isinstance(ann.get(hint), bool))
        check(f"tool {t['name']}: name at most 64 characters", len(t["name"]) <= 64)
    check("tool titles are unique",
          len({t.get("title") or (t.get("annotations") or {}).get("title") for t in named}) == len(named))

    # The example prompts in plugin/README.md, as the tool calls Claude makes for them.
    found = member(call("search", {"query": "air quality", "limit": 3}), "structuredContent", dict, "search")
    hits = member(found, "hits", list, "search") if found is not None else None
    if hits is not None:
        check("search finds air-quality datasets", len(hits) > 0, f"{len(hits)} hits")
    if hits:
        nxt = member(hits[0], "nextQuery", dict, "search: the first hit")
        if nxt is not None:
            tool = member(nxt, "tool", str, "search: nextQuery")
            arguments = member(nxt, "arguments", dict, "search: nextQuery")
            if tool and arguments is not None:
                call(tool, arguments)
    call("list_endpoints", {})
    call("area_overview", {"endpoint": "PID stops — Prague", "geometry": "Point",
                           "coordinates": [14.4269, 50.0810], "maxDistance": 500, "limit": 2})

    for page in PAGES:
        try:
            with urllib.request.urlopen(f"{SITE}/{page}", timeout=30) as resp:
                check(f"page /en/{page}", resp.status == 200)
        except urllib.error.URLError as e:
            check(f"page /en/{page}", False, str(e))


if __name__ == "__main__":
    try:
        main()
    except BadAnswer as e:
        check("connector answers JSON-RPC results", False, str(e))
    except OSError as e:  # URLError, a timeout and a reset connection
        check("connector reachable", False, repr(e))
    print(f"\n{len(failures)} failed" if failures else "\nall checks passed")
    sys.exit(1 if failures else 0)
