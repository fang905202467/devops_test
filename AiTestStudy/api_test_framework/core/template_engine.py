from __future__ import annotations

import copy
import json
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any


class TemplateEngine:
    PLACEHOLDER_PATTERN = re.compile(r"\{\{(\$)?([^}]+)\}\}")

    @staticmethod
    def load(path: Path) -> dict[str, Any]:
        with path.open(encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def render(data: dict[str, Any], variables: dict[str, Any] | None = None) -> dict[str, Any]:
        variables = variables or {}
        rendered = copy.deepcopy(data)
        return TemplateEngine._render_value(rendered, variables)

    @staticmethod
    def _render_value(value: Any, variables: dict[str, Any]) -> Any:
        if isinstance(value, dict):
            return {k: TemplateEngine._render_value(v, variables) for k, v in value.items()}
        if isinstance(value, list):
            return [TemplateEngine._render_value(item, variables) for item in value]
        if isinstance(value, str):
            return TemplateEngine._render_string(value, variables)
        return value

    @staticmethod
    def _render_string(text: str, variables: dict[str, Any]) -> str:
        def replacer(match: re.Match[str]) -> str:
            key = match.group(2).strip()
            if key == "timestamp":
                return datetime.now().strftime("%Y%m%d%H%M%S")
            if key == "timestamp_ms":
                return str(int(datetime.now().timestamp() * 1000))
            if key == "uuid":
                return str(uuid.uuid4())
            if key in variables:
                return str(variables[key])
            return match.group(0)

        return TemplateEngine.PLACEHOLDER_PATTERN.sub(replacer, text)
