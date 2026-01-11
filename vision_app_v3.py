import streamlit as st
import base64
from PIL import Image
import io
from zhipuai import ZhipuAI # 专门的国产库
import os

st.set_page_config(page_title="真理之眼 V3.3 (智谱版)", page_icon="👁️", layout="wide")
st.title("👁️ 真理之眼 V3.3 (智谱 GLM-4V 版)")
st.caption("基于 GLM-4V-Plus | 国产最强视觉模型 | 物理/生物识别")

# --- 侧边栏 ---
with st.sidebar:
    st.header("⚙️ 核心配置")
    # 这里填智谱的 API Key
    api_key = st.text_input("智谱 API Key", type="password", help="请从 bigmodel.cn 获取")
    st.markdown("---")
    mode = st.radio("🔮 选择能力", ["🐱 AI 铲屎官", "📝 物理作业粉碎机", "🔍 万物识别"])

# --- 修复后的图像编码函数 ---
def encode_image(image):
    buffered = io.BytesIO()
    
    # 核心修复：如果图片有透明通道 (RGBA)，强制转为 RGB
    if image.mode in ("RGBA", "P"):
        image = image.convert("RGB")
        
    image.save(buffered, format="JPEG") # 现在可以安全保存为 JPEG 了
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# --- 核心分析 ---
def analyze_image_zhipu(base64_img, prompt):
    client = ZhipuAI(api_key=api_key)  # 使用智谱原生客户端
    
    try:
        response = client.chat.completions.create(
            model="glm-4v-plus",  # 智谱最强的视觉模型
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": base64_img
                            }
                        }
                    ]
                }
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ 智谱 API 报错: {e}"

# --- 主界面 ---
col1, col2 = st.columns([1, 1])
with col1:
    st.info("📸 上传/拍摄图片")
    cam = st.camera_input("拍照")
    up = st.file_uploader("上传", type=['jpg', 'png', 'jpeg'])
    real_img = cam if cam else up

if real_img:
    image = Image.open(real_img)
    with col1: st.image(image, use_container_width=True)
    
    with col2:
        st.markdown(f"### 🧠 分析报告 ({mode})")
        if st.button("🚀 启动 GLM-4V"):
            if not api_key: st.error("请先填入 Key")
            else:
                with st.spinner("GLM-4V 正在观察..."):
                    b64 = encode_image(image)
                    
                    if mode == "🐱 AI 铲屎官":
                        p = "你是一位资深猫类专家。请分析：1.品种 2.外貌特征 3.情绪状态 4.护理建议。用中文。"
                    elif mode == "📝 物理作业粉碎机":
                        p = "你是一位物理老师。请分析这张电路图或装置：1.识别元件 2.分析连接关系(串并联) 3.解析原理 4.列出相关公式。支持LaTeX。"
                    else:
                        p = "详细描述图片内容。"
                        
                    res = analyze_image_zhipu(b64, p)
                    st.markdown(res)