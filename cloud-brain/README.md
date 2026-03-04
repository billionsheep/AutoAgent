# cloud-brain (VPS 大脑端)

职责：对话编排、记忆存储、控制面、日志审计。

## 启动 API
```bash
cd cloud-brain
uvicorn cloud_brain.main:app --host 0.0.0.0 --port 8080
```

## 启动 Telegram 控制台（可选）
```bash
cd cloud-brain
python -m cloud_brain.telegram_bot
```

## 核心接口
- `GET /health`
- `GET /v1/control/mode`
- `POST /v1/control/mode`
- `POST /v1/control/command`
- `POST /v1/reply`
- `POST /v1/reply/result`
- `POST /v1/edge/heartbeat`
- `GET /v1/edge/status`
