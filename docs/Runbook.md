# 运维 Runbook

## 常用操作
- 停止自动发送：Telegram `/stop`
- 切手动模式：Telegram `/manual`
- 恢复自动：Telegram `/start`
- 查看状态：Telegram `/status`

## 故障处理
1. VPS API 不通：检查 Tailscale 在线状态。
2. 微信发不出去：检查前台窗口与聊天标题匹配。
3. 重复发送：检查 message_id 去重缓存与 SQLite 唯一索引。
4. 内存高：切手动模式，重启 edge-agent。
