from __future__ import annotations

from typing import Any

from jsonpath_ng import parse


class JsonPath:
    @staticmethod
    def extract(data: Any, path: str) -> Any:
        if path.startswith("$."):
            path = path[2:]
        elif path == "$":
            return data

        expr = parse(path if path.startswith("$") else f"$.{path}")
        matches = expr.find(data)
        if not matches:
            raise KeyError(f"JSONPath not found: {path}")
        if len(matches) == 1:
            return matches[0].value
        return [m.value for m in matches]

    @staticmethod
    def exists(data: Any, path: str) -> bool:
        try:
            JsonPath.extract(data, path)
            return True
        except KeyError:
            return False
