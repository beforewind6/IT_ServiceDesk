import streamlit as st
import requests

st.set_page_config(
    page_title="IT智能服务台",
    page_icon="",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a73e8 0%, #0d47a1 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .main-header h1 { color: white; margin: 0; font-size: 2rem; }
    .main-header p { opacity: 0.9; margin: 0.5rem 0 0 0; }
    .chat-bubble-user {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 12px 12px 4px 12px;
        margin: 0.5rem 0;
        border-left: 4px solid #1a73e8;
    }
    .chat-bubble-ai {
        background: #f5f5f5;
        padding: 1rem;
        border-radius: 12px 12px 12px 4px;
        margin: 0.5rem 0;
        border-left: 4px solid #4caf50;
    }
    .stButton > button {
        background: linear-gradient(135deg, #1a73e8, #0d47a1);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-size: 1rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(26,115,232,0.4);
    }
    .info-card {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        border: 1px solid #e0e0e0;
    }
    .status-dot {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #4caf50;
        margin-right: 6px;
    }
    .footer {
        text-align: center;
        color: #999;
        font-size: 0.8rem;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>IT 智能服务台</h1>
    <p>企业IT问题智能问答 · 工单自动生成</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/server.png", width=64)
    st.markdown("### 关于")
    st.markdown("""
    <div class="info-card">
    <p><span class="status-dot"></span><strong>服务状态：运行中</strong></p>
    <p>API端口：<code>8002</code></p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 支持的功能")
    st.markdown("""
    <div class="info-card">
    <p> IT政策查询</p>
    <p> 软件使用指南</p>
    <p> 安全规范问答</p>
    <p> 网络问题排查</p>
    <p> IT工单生成</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 示例问题")
    examples = [
        "公司VPN怎么连接？",
        "密码过期了怎么重置？",
        "企业微信登录失败怎么办？",
        "帮我生成一个网络故障工单",
        "公司数据安全分级有哪些？",
        "OneDrive同步异常怎么修复？",
        "防火墙申请流程是什么？",
    ]
    for ex in examples:
        if st.button(ex, key=f"ex_{ex[:10]}"):
            st.session_state.user_input = ex

    st.markdown("---")
    st.markdown('<p class="footer">IT智能服务台 v1.0</p>', unsafe_allow_html=True)

# Initialize session
if "messages" not in st.session_state:
    st.session_state.messages = []
if "user_input" not in st.session_state:
    st.session_state.user_input = ""

# Chat input
user_input = st.text_area(
    "请输入您的IT问题：",
    value=st.session_state.user_input,
    height=80,
    placeholder="例如：公司VPN怎么连接？打印机IP是多少？帮我生成一个系统故障工单...",
    key="input_box",
)

col1, col2, col3 = st.columns([1, 1, 1])
with col1:
    submit = st.button("提交问题", type="primary")
with col2:
    clear = st.button("清空对话")

if clear:
    st.session_state.messages = []
    st.session_state.user_input = ""
    st.rerun()

# Handle submit
if submit and user_input.strip():
    with st.spinner("AI正在分析您的问题..."):
        try:
            resp = requests.post(
                "http://127.0.0.1:8002/predict",
                json={"query": user_input.strip(), "uuid": 1001},
                timeout=120,
            )
            resp.raise_for_status()
            answer = resp.json().get("answer", "未获取到回答")

            st.session_state.messages.append({"role": "user", "content": user_input})
            st.session_state.messages.append({"role": "ai", "content": answer})
            st.session_state.user_input = ""
            st.rerun()

        except requests.exceptions.ConnectionError:
            st.error("无法连接API服务。请确保已启动: python app_api.py")
        except Exception as e:
            st.error(f"请求失败: {str(e)}")

# Display chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"""
        <div class="chat-bubble-user">
        <strong>您</strong><br>{msg['content']}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-bubble-ai">
        <strong>AI助手</strong><br>{msg['content']}
        </div>
        """, unsafe_allow_html=True)
