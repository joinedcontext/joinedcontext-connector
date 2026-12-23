#!/usr/bin/env python3
"""check.py against canned answers: a changed answer is its own failed check, never "unreachable".

Usage: python3 test_check.py   (standard library only, no network)
"""
import contextlib
import io
import unittest
import urllib.error
from unittest import mock

import check

TOOL = {"name": "search", "title": "Search",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}}


def answers(search):
    """rpc() as a healthy connector, whose search answers `search`."""
    def rpc(method, params=None, rid=1):
        if method == "initialize":
            return {"protocolVersion": "2025-06-18", "capabilities": {}}
        if method == "tools/list":
            return {"tools": [TOOL]}
        if params["name"] == "search":
            return {"content": [{}], "structuredContent": search}
        return {"content": [{}]}
    return rpc


class Page:
    status = 200

    def __init__(self, body=b"", kind="application/json"):
        self.body, self.headers = body, mock.Mock(get_content_type=lambda: kind)

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Check(unittest.TestCase):
    def failed(self, rpc):
        check.failures.clear()
        with mock.patch.object(check, "rpc", rpc), \
                mock.patch.object(check.urllib.request, "urlopen", lambda *_, **__: Page()), \
                contextlib.redirect_stdout(io.StringIO()):
            check.main()
        return list(check.failures)

    def test_a_healthy_connector_passes(self):
        hit = {"nextQuery": {"tool": "query_entities", "arguments": {}}}
        self.assertEqual(self.failed(answers({"hits": [hit]})), [])

    def test_each_missing_member_is_its_own_failure(self):
        for search, name in [
            (None, "search: structuredContent is a dict"),
            ({}, "search: hits is a list"),
            ({"hits": [{}]}, "search: the first hit: nextQuery is a dict"),
            ({"hits": [{"nextQuery": {"arguments": {}}}]}, "search: nextQuery: tool is a str"),
            ({"hits": [{"nextQuery": {"tool": "x"}}]}, "search: nextQuery: arguments is a dict"),
        ]:
            self.assertEqual(self.failed(answers(search)), [name])

    def test_an_answer_that_is_no_result_is_not_unreachable(self):
        for body, kind in [(b"<html>", "text/html"), (b"[]", "application/json"),
                           (b"{}", "application/json"), (b": ping", "text/event-stream"),
                           (b'{"error": {"code": 1}}', "application/json")]:
            with mock.patch.object(check.urllib.request, "urlopen", lambda *_, **__: Page(body, kind)):
                with self.assertRaises(check.BadAnswer):
                    check.rpc("tools/list")

    def test_a_network_error_stays_one(self):
        def down(*_, **__):
            raise urllib.error.URLError("down")
        with mock.patch.object(check.urllib.request, "urlopen", down):
            with self.assertRaises(OSError):
                check.rpc("tools/list")


if __name__ == "__main__":
    unittest.main()
