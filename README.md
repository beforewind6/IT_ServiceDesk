# IT 智能服务台 🖥️

> 一个试图用 AI 拯救你于"重启试试"和"填个工单"之间的智能助手

---

## 🤔 这是什么？

你是否厌倦了以下场景：
- 邮箱密码忘了 → "找IT" 
- VPN 连不上了 → "找IT"
- 打印机卡纸了 → "找IT"（然后IT说"你重启一下打印机"）
- 老板让你写个网络故障报告 → 你在工单系统里写小作文

**IT 智能服务台** 就是来解决这个问题的。它基于 RAG + ReAct Agent，能：
- 📚 从企业 IT 知识库里检索答案（不用再翻 Confluence 翻到头秃）
- 📝 自动生成格式规范的 IT 工单（比你手写的专业 10 倍）
- 🤖 7×24 小时在线（AI 不需要睡觉，也不会怼你"重启试试"）

---

## 🏗️ 架构

```
你 (绝望的员工)
    │
    ▼
┌─────────────────────────────┐
│   Streamlit 前端 (漂亮UI)    │  ← 你在这里打字
└──────────────┬──────────────┘
               │ POST /predict
               ▼
┌─────────────────────────────┐
│    FastAPI 后端 (8002)       │  ← 请求到达
└──────────────┬──────────────┘
               │
       ┌───────┴───────┐
       ▼               ▼
┌──────────┐   ┌──────────────┐
│ RAG 检索  │   │ 工单生成      │
│ (Chroma) │   │ (LLM直调)    │
└─────┬────┘   └──────┬───────┘
      │               │
      └───────┬───────┘
              ▼
      ┌──────────────┐
      │  ReAct Agent │  ← 脑子
      │  (Qwen-Plus) │
      └──────────────┘
```

---

## 🚀 快速开始

### 1. 装依赖
```bash
pip install -r requirements.txt
```

### 2. 配 API Key
> ⚠️ 不配 Key 就跑，会得到一个巨大的报错提示，别怪我没提醒你

任选一种：
```bash
# 方式A：环境变量（推荐）
export IT_API_KEY=sk-your-actual-key
export IT_BASE_URL=https://your-api-endpoint/v1

# 方式B：直接改 Configs/config.yml
# 把 api_key: "your-api-key-here" 换成你的真实 Key
```

### 3. 初始化知识库
```bash
python setup_data.py
# 输出: Split 4 documents into 25 chunks.
# 恭喜，你的知识库已经烤好了 🍞
```

### 4. 启动！
```bash
# 终端1 - 后端
python app_api.py

# 终端2 - 前端
streamlit run app_streamlit.py
```

浏览器打开 `http://localhost:8501`，开始和 AI 聊天。

---

## 📂 项目结构

```
IT_ServiceDesk/
├── app_api.py              # FastAPI 后端
├── app_streamlit.py         # Streamlit 前端（颜值担当）
├── setup_data.py            # 一键初始化向量库
├── Agent/
│   ├── Action.py            # Agent 动作定义
│   └── ReAct.py             # ReAct 智能体（大脑）
├── Models/
│   └── Factory.py           # LLM & Embedding 工厂
├── Tools/
│   ├── RagQATool.py         # 知识库问答
│   ├── TicketTool.py        # 工单生成
│   ├── VecStore.py          # Chroma 向量存储
│   └── Tools.py             # 工具注册
├── Utils/
│   └── FileReader.py        # 文件/配置读取
├── Configs/
│   ├── config.yml           # 模型配置
│   └── rag_config.yml       # 知识库路径
├── data/                    # IT 知识文档（4篇）
│   ├── it_policy.txt        # 公司 IT 使用规范
│   ├── software_guide.txt   # 常用软件指南
│   ├── security_policy.txt  # 信息安全制度
│   └── network_guide.txt    # 网络与基础设施指南
└── prompts/
    ├── main.txt             # Agent 主提示词
    └── ticket_prompt.txt    # 工单生成提示词
```

---

## 🎯 示例

| 你问 | AI 答 |
|------|-------|
| "VPN怎么连？" | 从知识库检索出 VPN 地址、端口、协议、客户端下载方式 |
| "帮我生成一个网络故障工单" | 输出 IT-20260709-0001 号工单，含优先级、处理方案 |
| "公司数据怎么分级？" | 检索安全制度，列出绝密/机密/内部/公开四级 |
| "打印机IP是多少？" | 直接告诉你 10.10.1.50 和 10.10.2.50 |
| "😡 我的 Outlook 又崩了！" | 先安抚你，然后告诉你 Office 修复激活步骤 |

---

## 🛠️ 技术栈

| 层 | 选型 | 原因 |
|----|------|------|
| 后端 | FastAPI | 快，自带 Swagger 文档，比 Flask 少写一半代码 |
| 前端 | Streamlit | 纯 Python 写 UI，不用碰 HTML/CSS/JS 三件套 |
| AI 框架 | LangChain | ReAct Agent + RAG 全家桶 |
| 向量库 | Chroma | 轻量级，存本地，不用再装个 Docker |
| LLM | Qwen-Plus | 通义千问，中文友好 |
| Embedding | text-embedding-v3 | 1024维，够用 |

---

## ❓ FAQ

**Q: 为什么不用 Gradio？**  
A: Streamlit 更好看。承认吧，颜值即正义。

**Q: 知识库文档能换成我公司的吗？**  
A: 当然。把 `data/` 目录下的 txt 文件换成你的，重新跑 `python setup_data.py`。

**Q: AI 回答不准怎么办？**  
A: 调整 `prompts/main.txt` 提示词，或者换更强的模型（改 `config.yml` 的 model_name）。

**Q: 这个项目有测试吗？**  
A: 最好的测试就是直接跑起来😎。（真要加测试的话，`app_api.py` 用 FastAPI 的 TestClient 非常方便）

---

## 📜 License

MIT — 拿去吧，记得 Star ⭐

---

> *"Hello, IT. Have you tried turning it off and on again?"*  
> *— 每个 IT 人的经典台词，现在让 AI 替你说*
