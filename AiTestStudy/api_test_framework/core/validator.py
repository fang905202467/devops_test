from __future__ import annotations

from typing import Any

from core.response_wrapper import ResponseWrapper
from utils.json_path import JsonPath


class Validator:
    @staticmethod
    def assert_status_code(resp: ResponseWrapper, expected: int = 200) -> None:
        assert resp.status_code == expected, (
            f"期望 HTTP {expected}，实际 {resp.status_code}，body={resp.text[:500]}"
        )

    @staticmethod
    def assert_json_path(resp: ResponseWrapper, path: str, expected: Any) -> None:
        body = resp.json()
        actual = JsonPath.extract(body, path)
        assert actual == expected, f"{path}: 期望 {expected!r}，实际 {actual!r}"

    @staticmethod
    def assert_json_path_exists(resp: ResponseWrapper, path: str) -> None:
        body = resp.json()
        assert JsonPath.exists(body, path), f"JSONPath 不存在: {path}"

    @staticmethod
    def assert_response_time(resp: ResponseWrapper, max_seconds: float) -> None:
        assert resp.elapsed <= max_seconds, (
            f"响应时间 {resp.elapsed:.2f}s 超过上限 {max_seconds}s"
        )

    @staticmethod
    def assert_business_success(resp: ResponseWrapper) -> None:
        body = resp.json()
        if isinstance(body, dict):
            if "success" in body:
                assert body["success"] is True, f"业务失败: {body}"
                return
            if "code" in body:
                assert str(body["code"]) in {"0", "200", "SUCCESS"}, f"业务失败: {body}"
                return
        raise AssertionError(f"无法判定业务成功，响应: {body}")
