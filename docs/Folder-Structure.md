# 目录结构（可执行版）

```text
WeChat-Embedded-Sales-2.1/
├── README.md
├── docs/
│   ├── WeChat-Embedded-Sales-2.1-Planbook.md
│   ├── Architecture.md
│   ├── Memory-Budget-8GB.md
│   ├── Roadmap-4Weeks.md
│   ├── Runbook.md
│   └── Folder-Structure.md
├── edge-agent/
│   ├── pyproject.toml
│   ├── applescript/
│   │   ├── activate_wechat.scpt
│   │   ├── get_active_chat_title.scpt
│   │   └── send_message.scpt
│   ├── launchd/
│   │   └── com.wechat.embedded.edge-agent.plist
│   ├── src/edge_agent/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── idempotency.py
│   │   ├── rate_limiter.py
│   │   ├── vps_client.py
│   │   └── wechat_gateway.py
│   └── tests/
├── cloud-brain/
│   ├── pyproject.toml
│   ├── migrations/
│   │   └── 001_init.sql
│   ├── systemd/
│   │   └── wechat-embedded-brain.service
│   ├── src/cloud_brain/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── memory_store.py
│   │   └── reply_engine.py
│   ├── data/
│   └── tests/
├── shared/
│   ├── prompts/
│   │   └── reply_system_prompt.txt
│   └── schemas/
│       ├── message-event.schema.json
│       ├── reply-payload.schema.json
│       └── control-command.schema.json
├── ops/
│   ├── env/
│   │   ├── edge.env.example
│   │   └── cloud.env.example
│   ├── scripts/
│   │   ├── bootstrap_mac.sh
│   │   ├── bootstrap_vps.sh
│   │   ├── smoke_test.sh
│   │   └── health_check.sh
│   └── docker/
│       └── docker-compose.vps.yml
└── logs/
```

## 模块职责
- `edge-agent`：Mac 本地执行层，负责“监听 + 发送 + 校验 + 限流”。
- `cloud-brain`：VPS 决策层，负责“回复生成 + 记忆 + 控制指令”。
- `shared`：通信契约，防止边缘端和云端协议漂移。
- `ops`：部署、配置、健康检查入口。
- `docs`：架构与实施标准文档。
