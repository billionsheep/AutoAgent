# 开发接力文档（DEV HANDOFF）

更新时间：2026-03-04  
当前分支：`dev`

## 1. 当前状态快照
- 项目已从原始 PoC 重构为 `WeChat-Embedded-Sales-2.1`。
- 已完成“云端大脑 + 边端执行”MVP 主链路的可运行实现。
- 已具备：控制模式、消息去重、心跳上报、回执日志、基础 Telegram 控制台。

## 2. 已完成内容
### 2.1 云端（cloud-brain）
- API 已实现：
  - `GET /health`
  - `GET /v1/control/mode`
  - `POST /v1/control/mode`
  - `POST /v1/control/command`
  - `POST /v1/reply`
  - `POST /v1/reply/result`
  - `POST /v1/edge/heartbeat`
  - `GET /v1/edge/status`
- SQLite 存储已扩展：`message_events`、`conversations`、`customer_profiles`、`reply_logs`、`control_state`、`control_events`、`edge_heartbeats`。
- 回复引擎已支持：
  - system prompt 加载
  - 上下文拼接
  - LLM API 调用（失败自动回退到本地模板回复）
- Telegram Bot 已实现命令：
  - `/status`
  - `/stop`
  - `/start`
  - `/manual`

### 2.2 边端（edge-agent）
- 主循环已实现：
  - 控制模式轮询（云端）
  - 心跳上报（RSS、队列、模式）
  - 事件消费与去重
  - 会话限流
  - 发送结果回执
- 消息源已实现：
  - `file`（JSONL 文件事件源）
  - `null`（占位源）
- 微信执行网关已实现：
  - `activate_wechat`
  - `get_active_chat_title`
  - `send_text_message`

### 2.3 协议与运维
- 新增 schema：
  - `control-mode.schema.json`
  - `edge-heartbeat.schema.json`
  - `reply-result.schema.json`
- 新增脚本：
  - `ops/scripts/run_cloud.sh`
  - `ops/scripts/run_edge.sh`
  - `ops/scripts/send_test_event.py`
  - `ops/scripts/smoke_test.sh`

## 3. 已验证结果
- 语法检查通过：
  - `python3 -m compileall edge-agent/src cloud-brain/src`
- 单测通过：
  - `pytest -q edge-agent/tests cloud-brain/tests`
  - 结果：`5 passed`
- 本地联调已跑通：
  - `cloud-brain` 启动成功
  - `edge-agent` 启动成功
  - 注入测试消息后，云端可看到消息记录、回复日志与心跳状态

## 4. 下次继续开发的入口（直接执行）
1. 启动云端：
```bash
source .venv/bin/activate
bash ops/scripts/run_cloud.sh
```

2. 启动边端（新终端）：
```bash
source .venv/bin/activate
bash ops/scripts/run_edge.sh
```

3. 注入一条测试消息：
```bash
source .venv/bin/activate
python ops/scripts/send_test_event.py ./logs/edge_inbox.jsonl "你好，我想了解STM32小车方案" demo-chat
```

4. 查看状态：
```bash
source .venv/bin/activate
bash ops/scripts/smoke_test.sh http://127.0.0.1:8080
```

## 5. 待开发（下一阶段）
### P0（下一步优先）
- 实现真实微信消息监听器（替换当前 `file` 消息源）
- AppleScript 精确化：
  - 聊天窗口识别
  - 输入框定位稳定化
  - 发送失败重试
- 控制命令补全：
  - `/push price_sheet` 端到端执行链路（当前仅记录事件）

### P1（随后）
- 对话记忆增强（标签更新策略、上下文截断优化）
- 自动熔断（连续失败阈值）与恢复策略
- 更细粒度指标（请求耗时、失败分类、重试次数）

## 6. 继续开发前需要的配置
- `ops/env/cloud.env.example` 对应真实值：
  - `LLM_API_KEY`
  - `TELEGRAM_BOT_TOKEN`
  - `TELEGRAM_ADMIN_CHAT_ID`
  - `CONTROL_AUTH_TOKEN`
- `ops/env/edge.env.example` 对应真实值：
  - `CLOUD_BRAIN_URL`
  - `CLOUD_AUTH_TOKEN`

## 7. 关键文件导航
- 云端入口：`cloud-brain/src/cloud_brain/main.py`
- 存储层：`cloud-brain/src/cloud_brain/memory_store.py`
- 回复引擎：`cloud-brain/src/cloud_brain/reply_engine.py`
- Telegram 控制台：`cloud-brain/src/cloud_brain/telegram_bot.py`
- 边端入口：`edge-agent/src/edge_agent/main.py`
- 消息源：`edge-agent/src/edge_agent/message_source.py`
- 微信网关：`edge-agent/src/edge_agent/wechat_gateway.py`
