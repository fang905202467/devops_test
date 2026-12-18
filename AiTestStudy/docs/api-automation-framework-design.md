# OMS 接口自动化测试框架 — 设计文档

> 版本：v1.0  
> 日期：2026-06-24  
> 参考实现：`oms_request.py`、`oms_transport_do.json`

---

## 1. 背景与目标

### 1.1 背景

当前 OMS 下单接口（`/oms/transfer/pre`）已通过脚本 `oms_request.py` 完成单次联调验证，具备以下特征：

- 请求格式：`application/x-www-form-urlencoded`
- 表单字段：`msgType` + `content`（JSON 字符串，URL 编码）
- 报文体：独立 JSON 文件（如 `oms_transport_do.json`），体量大（1000+ 明细行）
- 动态字段：`docId`、`docDT`、`customerOrderCode` 等需在每次请求前刷新

现有脚本适合**手工联调**，但缺少可复用、可扩展、可 CI 集成的自动化测试能力。

### 1.2 目标

| 目标 | 说明 |
|------|------|
| 可复用 | 封装 OMS 通用请求模式，新接口只需配置 YAML + JSON 模板 |
| 数据驱动 | 报文与用例分离，支持参数化、大规模明细数据 |
| 易维护 | 分层清晰，业务同学可维护 JSON/YAML，开发维护框架代码 |
| 可断言 | 支持 HTTP 状态码、响应 JSON、业务字段多级校验 |
| 可集成 | pytest 驱动，支持本地 / Jenkins / GitLab CI 执行 |
| 可观测 | 结构化日志、Allure 报告、失败自动保存请求/响应 |

### 1.3 非目标（v1 不做）

- UI 自动化
- 性能压测（后续可扩展 locust 插件）
- 多租户权限管理平台

---

## 2. 参考实现分析

### 2.1 当前请求流程

```
oms_transport_do.json
        │
        ▼  加载 + 动态字段注入
   content (dict)
        │
        ▼  json.dumps(indent=4)
   content_json (str)
        │
        ▼  urlencode({ msgType, content })
   form body (str)
        │
        ▼  POST /oms/transfer/pre
   response
```

### 2.2 关键约束（必须保留）

```python
# oms_request.py 核心模式
payload = urlencode({
    "msgType": "OMS_TRANSPORT_DO",
    "content": json.dumps(content, ensure_ascii=False, indent=4),
})
headers = {"Content-Type": "application/x-www-form-urlencoded"}
requests.post(url, headers=headers, data=payload, timeout=120)
```

| 要点 | 说明 |
|------|------|
| `msgType` | 表单顶层字段，与 content 内 `msgType` 一致 |
| `content` | 完整报文 JSON，含报文头 + data |
| 编码 | `urlencode` 自动处理中文 UTF-8 百分号编码 |
| 超时 | 大报文建议 ≥ 120s |
| 幂等 | 每次请求刷新 `docId`、`docDT`、`customerOrderCode` |

### 2.3 现有痛点

| 痛点 | 框架应对 |
|------|----------|
| 逻辑硬编码在脚本中 | 抽取 `OmsClient` + 配置化 |
| 无断言 | 引入 `Validator` 断言层 |
| 无多环境切换 | `config/{env}.yaml` |
| 无测试报告 | pytest + Allure |
| 大 JSON 难维护 | 模板 + 变量替换 + 数据工厂 |

---

## 3. 总体架构

### 3.1 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    Test Layer (pytest)                   │
│   test_transport_do.py  /  test_xxx.py                  │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                  Case Layer (用例编排)                    │
│   BaseTestCase / fixtures / parametrize                 │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                 Service Layer (业务服务)                  │
│   TransportOrderService.create_order()                  │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                  Core Layer (框架核心)                    │
│  OmsClient │ PayloadBuilder │ TemplateEngine │ Validator│
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│               Infrastructure (基础设施)                   │
│  Config │ Logger │ HttpSession │ DataFactory │ Report    │
└─────────────────────────────────────────────────────────┘
```

### 3.2 核心类关系

```mermaid
classDiagram
    class OmsClient {
        +base_url: str
        +session: Session
        +post(msg_type, content) ResponseWrapper
    }
    class PayloadBuilder {
        +build(msg_type, template_path) dict
        +to_form_body(msg_type, content) str
    }
    class TemplateEngine {
        +load(path) dict
        +render(data, variables) dict
    }
    class DynamicInjector {
        +inject_oms_defaults(content) dict
    }
    class Validator {
        +assert_status_code(resp, expected)
        +assert_json_path(resp, path, expected)
        +assert_business_success(resp)
    }
    class TransportOrderService {
        +create_order(template, overrides) ResponseWrapper
    }

    TransportOrderService --> OmsClient
    TransportOrderService --> PayloadBuilder
    PayloadBuilder --> TemplateEngine
    PayloadBuilder --> DynamicInjector
    TransportOrderService --> Validator
    OmsClient --> PayloadBuilder
```

---

## 4. 目录结构

```
api_test_framework/
├── config/                          # 环境配置
│   ├── sit.yaml                     # SIT 环境
│   ├── uat.yaml                     # UAT 环境
│   └── logging.yaml                 # 日志配置
│
├── core/                            # 框架核心
│   ├── __init__.py
│   ├── client.py                    # OmsClient HTTP 客户端
│   ├── payload_builder.py           # 报文构建（form-urlencoded）
│   ├── template_engine.py           # JSON 模板加载与变量替换
│   ├── dynamic_injector.py          # 动态字段注入（docId/docDT 等）
│   ├── validator.py                 # 断言工具
│   └── response_wrapper.py          # 响应封装（status/body/elapsed）
│
├── services/                        # 业务服务层
│   ├── __init__.py
│   └── transport_order_service.py   # 运输下单服务
│
├── data/                            # 测试数据
│   ├── templates/                   # 报文模板（JSON）
│   │   ├── oms_transport_do.json
│   │   └── oms_transport_do_minimal.json
│   ├── cases/                       # 用例数据（YAML）
│   │   └── transport_do_cases.yaml
│   └── factory/                     # 数据工厂
│       └── order_detail_factory.py  # 批量生成明细
│
├── tests/                           # 测试用例
│   ├── conftest.py                  # pytest fixtures
│   ├── test_transport_do.py
│   └── test_transport_do_bulk.py    # 1000 行明细压测场景
│
├── utils/                           # 工具
│   ├── config_loader.py
│   ├── logger.py
│   └── json_path.py                 # JSONPath 提取
│
├── reports/                         # 报告输出（gitignore）
├── logs/                            # 日志（gitignore）
│
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## 5. 核心模块设计

### 5.1 配置管理 `config_loader.py`

**sit.yaml 示例：**

```yaml
env: sit
base_url: https://omssit.jusdaglobal.com
timeout: 120
retry:
  times: 2
  interval: 3

oms:
  transfer_path: /oms/transfer/pre
  default_sender_id: JUSLINK
  default_receiver_id: IDEAS2

logging:
  level: INFO
  file: logs/api_test.log
```

**设计要点：**

- 通过环境变量 `TEST_ENV=sit|uat` 切换配置
- 敏感信息（Token 等）放 `.env`，不提交 Git
- 支持 CLI 覆盖：`pytest --env=uat`

---

### 5.2 HTTP 客户端 `OmsClient`

**职责：** 封装 OMS 统一传输协议，对上层屏蔽 form-urlencoded 细节。

```python
class OmsClient:
    def __init__(self, base_url: str, timeout: int = 120):
        self.session = requests.Session()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def post_transfer(self, msg_type: str, content: dict) -> ResponseWrapper:
        """
        POST /oms/transfer/pre
        body: msgType=xxx&content=<urlencoded json>
        """
        form_body = PayloadBuilder.to_form_body(msg_type, content)
        url = f"{self.base_url}/oms/transfer/pre"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}

        resp = self.session.post(
            url, headers=headers, data=form_body, timeout=self.timeout
        )
        return ResponseWrapper(resp)
```

**扩展能力（v1.1）：**

- 请求/响应拦截器（日志、鉴权 Header 注入）
- 失败重试（网络超时）
- Session 复用（连接池）

---

### 5.3 报文构建 `PayloadBuilder`

**职责：** 将 JSON 模板转为 OMS 要求的 form body。

```python
class PayloadBuilder:

    @staticmethod
    def to_form_body(msg_type: str, content: dict) -> str:
        content_json = json.dumps(content, ensure_ascii=False, indent=4)
        return urlencode({
            "msgType": msg_type,
            "content": content_json,
        })

    @staticmethod
    def build_from_template(
        template_path: Path,
        variables: dict | None = None,
        overrides: dict | None = None,
    ) -> dict:
        data = TemplateEngine.load(template_path)
        if variables:
            data = TemplateEngine.render(data, variables)
        if overrides:
            data = deep_merge(data, overrides)
        data = DynamicInjector.inject_oms_defaults(data)
        return data
```

---

### 5.4 模板引擎 `TemplateEngine`

**职责：** 支持 JSON 模板中的占位符替换。

**占位符规范：**

| 占位符 | 替换规则 | 示例 |
|--------|----------|------|
| `{{timestamp}}` | `yyyyMMddHHmmss` | `20260624143000` |
| `{{timestamp_ms}}` | 毫秒时间戳 | `1721011863757` |
| `{{uuid}}` | UUID v4 | `1f2c9af6-...` |
| `{{random_int(n)}}` | n 位随机整数 | `{{random_int(6)}}` |
| `{{env.xxx}}` | 读取配置 | `{{env.base_url}}` |
| `{{case.xxx}}` | 用例参数 | `{{case.customer_order_code}}` |

**实现策略：**

- 递归遍历 dict/list/str，对字符串做正则替换
- 复杂结构（1000 行明细）不写在模板占位符里，用 `DataFactory` 生成后 merge

---

### 5.5 动态字段注入 `DynamicInjector`

**职责：** 保证每次请求唯一性，对齐 `oms_request.py` 逻辑。

```python
class DynamicInjector:

    @staticmethod
    def inject_oms_defaults(content: dict) -> dict:
        content = copy.deepcopy(content)
        now = datetime.now()

        content["docId"] = str(uuid.uuid4())
        content["docDT"] = int(time.time() * 1000)

        # 替换 customerOrderCode 中的占位符
        for order in content.get("data", {}).get("orderList", {}).get("orderInfo", []):
            code = order.get("customerOrderCode", "")
            order["customerOrderCode"] = code.replace(
                "{{$timestamp}}", now.strftime("%Y%m%d%H%M%S")
            ).replace("{{timestamp}}", now.strftime("%Y%m%d%H%M%S"))

        return content
```

**可配置注入规则（YAML）：**

```yaml
dynamic_fields:
  - path: $.docId
    generator: uuid
  - path: $.docDT
    generator: timestamp_ms
  - path: $.data.orderList.orderInfo[0].customerOrderCode
    generator: "TTEST{{timestamp}}"
```

---

### 5.6 断言层 `Validator`

**职责：** 统一响应校验，测试用例只描述期望。

```python
class Validator:

    @staticmethod
    def assert_status_code(resp: ResponseWrapper, expected: int = 200):
        assert resp.status_code == expected, (
            f"期望 HTTP {expected}，实际 {resp.status_code}，body={resp.text}"
        )

    @staticmethod
    def assert_json_path(resp: ResponseWrapper, json_path: str, expected):
        actual = JsonPath.extract(resp.json(), json_path)
        assert actual == expected, f"{json_path}: 期望 {expected}，实际 {actual}"

    @staticmethod
    def assert_business_success(resp: ResponseWrapper):
        """OMS 业务成功判定（按实际响应结构调整）"""
        body = resp.json()
        # 示例：假设响应含 success / code 字段
        assert body.get("success") is True or body.get("code") == "0"
```

**支持的断言类型：**

| 类型 | 说明 |
|------|------|
| `status_code` | HTTP 状态码 |
| `json_path` | JSONPath 精确匹配 |
| `json_path_exists` | 路径存在 |
| `json_path_contains` | 包含子串 |
| `response_time` | 响应时间 ≤ N 秒 |
| `schema` | JSON Schema 校验（可选） |

---

### 5.7 业务服务层 `TransportOrderService`

**职责：** 面向业务的语义化 API，测试用例不直接操作 HTTP。

```python
class TransportOrderService:

    def __init__(self, client: OmsClient):
        self.client = client

    def create_order(
        self,
        template: str = "oms_transport_do.json",
        overrides: dict | None = None,
        detail_count: int | None = None,
    ) -> ResponseWrapper:
        template_path = DATA_DIR / "templates" / template
        content = PayloadBuilder.build_from_template(template_path, overrides=overrides)

        if detail_count is not None:
            content = OrderDetailFactory.set_detail_count(content, detail_count)

        return self.client.post_transfer("OMS_TRANSPORT_DO", content)
```

---

## 6. 测试用例设计

### 6.1 pytest + YAML 数据驱动

**transport_do_cases.yaml：**

```yaml
cases:
  - name: 正常下单_单明细
    template: oms_transport_do_minimal.json
    msg_type: OMS_TRANSPORT_DO
    detail_count: 1
    expect:
      status_code: 200
      json_path:
        - path: $.success
          value: true

  - name: 正常下单_1000明细
    template: oms_transport_do.json
    detail_count: 1000
    expect:
      status_code: 200
      response_time_max: 120

  - name: 缺少必填字段_consignor
    template: oms_transport_do_minimal.json
    overrides:
      data.orderList.orderInfo[0].consignor: ""
    expect:
      status_code: 200
      json_path:
        - path: $.success
          value: false
```

**test_transport_do.py：**

```python
import pytest
import allure
from utils.case_loader import load_cases

cases = load_cases("transport_do_cases.yaml")

@pytest.mark.parametrize("case", cases, ids=lambda c: c["name"])
def test_transport_do(order_service, case):
    allure.dynamic.title(case["name"])

    resp = order_service.create_order(
        template=case.get("template", "oms_transport_do.json"),
        overrides=case.get("overrides"),
        detail_count=case.get("detail_count"),
    )

    Validator.assert_status_code(resp, case["expect"].get("status_code", 200))

    for rule in case["expect"].get("json_path", []):
        Validator.assert_json_path(resp, rule["path"], rule["value"])
```

### 6.2 conftest.py fixtures

```python
@pytest.fixture(scope="session")
def config():
    return ConfigLoader.load(env=os.getenv("TEST_ENV", "sit"))

@pytest.fixture(scope="session")
def oms_client(config):
    client = OmsClient(config.base_url, timeout=config.timeout)
    yield client
    client.session.close()

@pytest.fixture
def order_service(oms_client):
    return TransportOrderService(oms_client)
```

---

## 7. 大规模明细数据策略

针对 1000+ 行 `orderDetail` 场景：

| 策略 | 说明 |
|------|------|
| 模板 + 工厂 | 模板只保留 1 条明细结构，`OrderDetailFactory.generate(n)` 批量生成 |
| 按需生成 | 用例参数 `detail_count: 1000` 控制，不维护 4 万行静态 JSON |
| 汇总同步 | 工厂自动重算 `totalGrossWeight`、`totalVolume`、`wholeCartonNum` |
| 性能基线 | 1000 明细用例标记 `@pytest.mark.slow`，CI 可选执行 |

**迁移现有 `generate_order_details.py`：**

```
data/factory/order_detail_factory.py  ←  吸收现有脚本逻辑
```

---

## 8. 日志与报告

### 8.1 日志

每次请求记录：

```
[INFO] POST https://omssit.jusdaglobal.com/oms/transfer/pre
[INFO] msgType=OMS_TRANSPORT_DO, content_size=1.2MB, elapsed=3.5s
[DEBUG] request_body → logs/20260624_143000_request.txt  （失败时保存）
[DEBUG] response_body → logs/20260624_143003_response.txt （失败时保存）
```

### 8.2 Allure 报告

- 用例名称、环境、模板文件
- 请求 msgType、customerOrderCode、明细行数
- 响应摘要、断言结果
- 失败附件：完整请求/响应 body

```bash
pytest tests/ --alluredir=reports/allure
allure serve reports/allure
```

---

## 9. 执行方式

```bash
# 安装依赖
pip install -r requirements.txt

# 默认 SIT 环境，运行全部用例
pytest tests/ -v

# 指定环境
TEST_ENV=uat pytest tests/ -v

# 只跑运输下单
pytest tests/test_transport_do.py -v

# 跳过大报文慢用例
pytest tests/ -v -m "not slow"

# 生成 Allure 报告
pytest tests/ --alluredir=reports/allure
```

**requirements.txt（建议）：**

```
requests>=2.31.0
pytest>=8.0.0
pytest-html>=4.0.0
allure-pytest>=2.13.0
pyyaml>=6.0.0
jsonpath-ng>=1.6.0
python-dotenv>=1.0.0
```

---

## 10. CI/CD 集成

```yaml
# .gitlab-ci.yml 示例
api_test:
  stage: test
  script:
    - pip install -r api_test_framework/requirements.txt
    - cd api_test_framework
    - TEST_ENV=sit pytest tests/ -v -m "not slow" --alluredir=reports/allure
  artifacts:
    when: always
    paths:
      - api_test_framework/reports/
      - api_test_framework/logs/
```

---

## 11. 扩展规划

| 阶段 | 内容 | 优先级 |
|------|------|--------|
| v1.0 | OmsClient + 模板 + 动态注入 + pytest + 基础断言 | P0 |
| v1.1 | YAML 数据驱动 + Allure 报告 | P0 |
| v1.2 | 多接口支持（msgType 配置化）、鉴权 | P1 |
| v1.3 | 数据库校验（下单后查库）、MQ 监听 | P2 |
| v2.0 | 性能测试插件、Mock 服务 | P3 |

---

## 12. 与现有代码的映射

| 现有文件 | 框架中的位置 |
|----------|-------------|
| `oms_request.py` | `core/client.py` + `core/payload_builder.py` + `core/dynamic_injector.py` |
| `oms_transport_do.json` | `data/templates/oms_transport_do.json` |
| `generate_order_details.py` | `data/factory/order_detail_factory.py` |

**oms_request.py 迁移对照：**

```python
# 现有写法                          →  框架写法
json.load(JSON_FILE)               →  PayloadBuilder.build_from_template()
手动替换 docId/docDT               →  DynamicInjector.inject_oms_defaults()
urlencode({msgType, content})      →  PayloadBuilder.to_form_body()
requests.post(...)                 →  OmsClient.post_transfer()
print(response.text)               →  Validator + Allure 报告
```

---

## 13. 风险与应对

| 风险 | 应对 |
|------|------|
| 大报文导致超时/OOM | 可配置 timeout；工厂按需生成，避免重复加载 4 万行 JSON |
| 测试数据污染 SIT | 独立测试货主/订单号前缀（如 `ATAUTO_`）；必要时增加 teardown 取消订单 |
| 响应格式不统一 | `ResponseWrapper` 统一解析；业务成功规则配置化 |
| 接口无鉴权文档 | v1 先跑通，后续在 `OmsClient` 拦截器加 Token |

---

## 14. 实施计划（建议 2 周）

| 天数 | 任务 |
|------|------|
| D1-D2 | 搭建目录结构、配置加载、OmsClient、PayloadBuilder |
| D3-D4 | TemplateEngine、DynamicInjector、迁移 oms_transport_do.json |
| D5-D6 | Validator、TransportOrderService、首条 pytest 用例跑通 |
| D7-D8 | YAML 数据驱动、OrderDetailFactory 迁移 |
| D9-D10 | Allure 报告、日志、CI 配置、文档完善 |

---

## 15. 总结

本框架以 `oms_request.py` 已验证的 **form-urlencoded（msgType + content）** 模式为核心，通过分层设计实现：

1. **Core 层** — 固化 OMS 传输协议，一处维护
2. **Service 层** — 业务语义化，测试用例简洁
3. **Data 层** — JSON 模板 + 工厂 + YAML 用例，支持大规模明细
4. **Test 层** — pytest 标准生态，易集成 CI

下一步建议：按本文档 **第 4 节目录结构** 初始化工程，优先实现 `OmsClient` + `PayloadBuilder`，用现有 `oms_transport_do.json` 跑通第一条自动化用例。
