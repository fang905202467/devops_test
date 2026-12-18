# OMS 接口自动化测试框架

基于 `oms_request.py` 封装的 OMS 接口自动化测试骨架，支持 form-urlencoded（`msgType` + `content`）请求模式。

## 快速开始

```bash
cd api_test_framework
pip install -r requirements.txt

# 运行用例（默认 SIT，跳过 slow）
pytest -m "not slow"

# 指定环境
pytest --env=uat -m "not slow"

# 运行 1000 明细慢用例
pytest -m slow

# Allure 报告
pytest --alluredir=reports/allure
allure serve reports/allure
```

## 目录结构

```
api_test_framework/
├── config/           # sit / uat 环境配置
├── core/             # OmsClient、PayloadBuilder、Validator
├── services/         # TransportOrderService
├── data/
│   ├── templates/    # JSON 报文模板
│   ├── cases/        # YAML 用例数据
│   └── factory/      # 明细数据工厂
├── tests/            # pytest 用例
└── utils/            # 配置、日志、JSONPath
```

## 编写用例

1. 在 `data/templates/` 添加或修改 JSON 模板
2. 在 `data/cases/` 添加 YAML 用例
3. 运行 `pytest tests/test_transport_do.py`

## 与 oms_request.py 对照

| 原脚本 | 框架 |
|--------|------|
| `json.load(...)` | `PayloadBuilder.build_from_template()` |
| 手动刷新 docId | `DynamicInjector.inject_oms_defaults()` |
| `urlencode({msgType, content})` | `PayloadBuilder.to_form_body()` |
| `requests.post(...)` | `OmsClient.post_transfer()` |

## 模板说明

- `oms_transport_do_minimal.json` — 单明细精简模板（推荐日常使用）
- `oms_transport_do.json` — 完整大报文模板（可选，来自项目根目录）

设计文档见：`../docs/api-automation-framework-design.md`
