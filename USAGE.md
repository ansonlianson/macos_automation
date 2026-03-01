# macOS 端自动化执行中枢 - 使用手册

## 1. 快速启动

### 1.1 启动服务

```bash
cd /Users/anson/realtime-chat/macos_automation

# 激活虚拟环境
source venv/bin/activate

# 启动服务
python main.py
```

服务启动后显示：
```
============================================================
macOS 端自动化执行中枢启动中...
============================================================
服务地址: http://localhost:8080
健康检查: http://localhost:8080/health
Webhook 端点: http://localhost:8080/webhook
============================================================
```

### 1.2 常用命令

```bash
# 查看服务状态
curl http://localhost:8080/health

# 查看支持的 API
curl http://localhost:8080/webhook
```

---

## 2. API 调用手册

### 2.1 自动执行任务（推荐）

执行完整的自动化流程：AIPPT → YouTube

```bash
curl -X POST http://localhost:8080/webhook \
  -H "Content-Type: application/json" \
  -d '{"action": "auto_execution"}'
```

### 2.2 单独执行任务

#### PPT 生成
```bash
curl -X POST http://localhost:8080/webhook \
  -H "Content-Type: application/json" \
  -d '{"action": "ppt_generation"}'
```

#### 视频搜索与下载
```bash
curl -X POST http://localhost:8080/webhook \
  -H "Content-Type: application/json" \
  -d '{"action": "video_search", "params": {"video_url": "https://example.com/video.mp4"}}'
```

#### 语音呼叫（已废弃）
```bash
curl -X POST http://localhost:8080/webhook \
  -H "Content-Type: application/json" \
  -d '{"action": "voice_call"}'
```

---

## 3. 任务执行流程

### 3.1 auto_execution 完整流程

```
┌─────────────────────────────────────────────────────────┐
│  步骤 1: 启动浏览器                                      │
│  - 使用 Chrome 用户配置（保留登录状态）                    │
│  - 窗口最大化铺满屏幕                                    │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│  步骤 2: AIPPT 任务                                      │
│  - 访问 https://www.aippt.cn/generate                   │
│  - 输入 Prompt: "做一个LOOI的桌面机器人的市场调研报告"    │
│  - 按 Enter 提交                                        │
│  - 等待大纲生成 (15秒)                                   │
│  - 点击 "生成PPT" 按钮                                   │
│  - 展示 15 秒                                           │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│  步骤 3: 等待 10 秒                                      │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│  步骤 4: YouTube 任务                                    │
│  - 创建新窗口                                            │
│  - 访问 YouTube                                         │
│  - 搜索 "LOOI robot"                                    │
│  - 滚动页面 3 次                                        │
│  - 下载视频封面图片                                      │
│  - 保存到 ~/Desktop/LOOI_Assets/                        │
│  - 打开 Finder                                          │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│  步骤 5: 保持浏览器打开                                  │
│  - 浏览器保持打开状态，不自动关闭                          │
│  - 用户可手动关闭浏览器                                   │
└─────────────────────────────────────────────────────────┘
```

### 3.2 时间估算

| 步骤 | 时间 |
|------|------|
| 浏览器启动 | ~3 秒 |
| AIPPT 输入 | ~2 秒 |
| 等待大纲生成 | 15 秒 |
| 等待 PPT 生成 | 15 秒 |
| 等待 10 秒 | 10 秒 |
| YouTube 搜索下载 | ~15 秒 |
| **总计** | **~60 秒** |

---

## 4. 文件输出位置

| 文件类型 | 保存位置 |
|----------|----------|
| YouTube 封面图片 | ~/Desktop/LOOI_Assets/looi_cover_1.jpg |
| YouTube 封面图片 | ~/Desktop/LOOI_Assets/looi_cover_2.jpg |
| ... | ... |

---

## 5. 移动端调用示例

### iOS Swift
```swift
func triggerAutomation() {
    let url = URL(string: "http://[MAC_IP]:8080/webhook")!
    var request = URLRequest(url: url)
    request.httpMethod = "POST"
    request.setValue("application/json", forHTTPHeaderField: "Content-Type")
    
    let body = ["action": "auto_execution"]
    request.httpBody = try? JSONEncoder().encode(body)
    
    URLSession.shared.dataTask(with: request).resume()
}
```

### Android Kotlin
```kotlin
fun triggerAutomation() {
    val client = OkHttpClient()
    val json = JSONObject().put("action", "auto_execution")
    val body = RequestBody.create(
        MediaType.parse("application/json"),
        json.toString()
    )
    val request = Request.Builder()
        .url("http://[MAC_IP]:8080/webhook")
        .post(body)
        .build()
    client.newCall(request).enqueue(object : Callback {
        override fun onResponse(call: Call, response: Response) {}
        override fun onFailure(call: Call, e: IOException) {}
    })
}
```

### Flutter
```dart
Future<void> triggerAutomation() async {
    final response = await http.post(
        Uri.parse('http://[MAC_IP]:8080/webhook'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'action': 'auto_execution'}),
    );
}
```

---

## 6. 注意事项

1. **Chrome 登录状态**：每次触发任务时会关闭已有 Chrome 进程，然后使用用户配置启动新 Chrome，保留登录状态

2. **网络要求**：需要访问 AIPPT 和 YouTube，确保网络通畅

3. **端口占用**：如果端口 8080 被占用，可修改 main.py 中的端口号

4. **浏览器保持**：任务完成后浏览器会保持打开状态，按 Ctrl+C 关闭

---

## 7. 故障排查

### 7.1 Chrome 无法启动
```bash
# 检查端口是否被占用
lsof -i :8080
```

### 7.2 查看日志
```bash
tail -f logs/automation.log
```

### 7.3 重启服务
```bash
# 停止服务
lsof -i :8080 | grep LISTEN | awk '{print $2}' | xargs kill

# 重新启动
python main.py
```

---

## 8. 项目结构

```
macos_automation/
├── main.py                      # 服务入口
├── requirements.txt              # 依赖列表
├── app/
│   ├── server.py                # FastAPI 配置
│   └── routes/
│       └── webhook.py           # API 路由
├── agents/
│   ├── base_agent.py            # 任务基类
│   ├── coordinator_agent.py     # 协调任务
│   ├── ppt_agent.py             # PPT 任务
│   ├── video_agent.py          # 视频任务
│   └── voice_agent.py           # 语音任务
└── utils/
    ├── logger.py                 # 日志配置
    ├── browser.py               # 浏览器管理
    └── downloader.py            # 下载工具
```
