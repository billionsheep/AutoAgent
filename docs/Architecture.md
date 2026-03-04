# 架构说明

## 数据流
1. edge-agent 监听微信消息并生成 `message_id`。
2. edge-agent 调用 cloud-brain `/v1/reply`。
3. cloud-brain 读取上下文、调用 LLM API、返回回复与策略。
4. edge-agent 进行会话标题校验、等待随机延迟后执行发送。
5. edge-agent 回传发送结果到 cloud-brain `/v1/reply/result`。
6. Telegram Bot 推送处理日志并接受控制命令。

## 关键边界
- Mac 只执行，VPS 只决策。
- 协议使用 `shared/schemas` 约束。
- 任何发送动作前都做幂等与目标会话校验。
