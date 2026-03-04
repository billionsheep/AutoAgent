# WeChat-Embedded-Sales-2.1

云端协同的个人销售自动化项目（Mac 执行端 + VPS 大脑端）。

## 项目定位
- 目标：先打通微信自动回复闭环，再逐步增强记忆和运营能力。
- 原则：8GB Mac 优先稳定、低内存、低并发、可熔断。
- 边界：不在本地部署大模型；AI 推理走云 API。

## 核心架构
- `edge-agent`：运行在 Mac，负责 UI 监听、执行发送、状态上报。
- `cloud-brain`：运行在 VPS，负责对话编排、记忆管理、Telegram 控制台。
- `shared`：协议、JSON Schema、系统提示词。
- `ops`：部署脚本、环境变量样板、运维入口。
- `docs`：计划书、架构、资源预算、路线图。

## 目录入口
- 计划书：[docs/WeChat-Embedded-Sales-2.1-Planbook.md](docs/WeChat-Embedded-Sales-2.1-Planbook.md)
- 8GB 预算：[docs/Memory-Budget-8GB.md](docs/Memory-Budget-8GB.md)
- 里程碑：[docs/Roadmap-4Weeks.md](docs/Roadmap-4Weeks.md)
- 开发接力：[docs/DEV-HANDOFF.md](docs/DEV-HANDOFF.md)

## 快速开始（建议顺序）
1. 先看计划书，确认功能边界。
2. 在 VPS 运行 `ops/scripts/run_cloud.sh`。
3. 在 Mac 运行 `ops/scripts/run_edge.sh` 并完成 AppleScript 授权。
4. 跑 `ops/scripts/smoke_test.sh` 验证链路。
5. 用 `python ops/scripts/send_test_event.py ./logs/edge_inbox.jsonl \"你好\"` 注入测试消息。
