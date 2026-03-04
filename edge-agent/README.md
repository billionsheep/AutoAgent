# edge-agent (Mac 执行端)

职责：监听消息事件、调用云端回复、执行 AppleScript 发送。

## 当前实现
- 支持 `file` 消息源（读取 `INBOX_FILE` 的 JSONL 事件）。
- 定时拉取云端控制模式（auto/manual/stopped）。
- 定时上报心跳（RSS、队列长度、模式）。
- 发送前窗口标题校验，发送后回传结果。

## 启动
```bash
cd edge-agent
PYTHONPATH=src python -m edge_agent.main
```

## 事件格式（JSONL）
```json
{"message_id":"m-001","conversation_id":"c-001","conversation_title":"张三","sender_id":"u-001","text":"你好，多少钱","timestamp_ms":1730000000000}
```
