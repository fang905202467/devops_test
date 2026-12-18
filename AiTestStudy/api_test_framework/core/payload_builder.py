from __future__ import annotations

import copy
import json
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from core.dynamic_injector import DynamicInjector
from core.template_engine import TemplateEngine
from utils.config_loader import FRAMEWORK_ROOT

DATA_DIR = FRAMEWORK_ROOT / "data"
TEMPLATES_DIR = DATA_DIR / "templates"


class PayloadBuilder:
    @staticmethod
    def to_form_body(msg_type: str, content: dict[str, Any]) -> str:
        content_json = json.dumps(content, ensure_ascii=False, indent=4)
        return urlencode({"msgType": msg_type, "content": content_json})

    @staticmethod
    def build_from_template(
        template_name: str,
        variables: dict[str, Any] | None = None,
        overrides: dict[str, Any] | None = None,
        inject_defaults: bool = True,
    ) -> dict[str, Any]:
        template_path = TEMPLATES_DIR / template_name
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        data = TemplateEngine.load(template_path)
        if variables:
            data = TemplateEngine.render(data, variables)
        if overrides:
            data = PayloadBuilder._apply_overrides(data, overrides)
        if inject_defaults:
            data = DynamicInjector.inject_oms_defaults(data)
        return data

    @staticmethod
    def _apply_overrides(data: dict[str, Any], overrides: dict[str, Any]) -> dict[str, Any]:
        result = copy.deepcopy(data)
        for dotted_key, value in overrides.items():
            PayloadBuilder._set_by_path(result, dotted_key, value)
        return result

    @staticmethod
    def _set_by_path(data: dict[str, Any], path: str, value: Any) -> None:
        keys = path.split(".")
        current: Any = data
        for key in keys[:-1]:
            if key.isdigit():
                current = current[int(key)]
            elif key.endswith("]"):
                name, index = key[:-1].split("[")
                current = current[name][int(index)]
            else:
                current = current[key]
        last = keys[-1]
        if last.isdigit():
            current[int(last)] = value
        elif last.endswith("]"):
            name, index = last[:-1].split("[")
            current[name][int(index)] = value
        else:
            current[last] = value
