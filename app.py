import streamlit as st
import anthropic
import base64

st.set_page_config(page_title="類似問題ジェネレーター", layout="centered")
st.title("📝 類似問題ジェネレーター")
st.caption("問題を入力するだけで、AIが類似問題を自動生成します。")

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

st.subheader("① 問題を入力")
input_type = st.radio("入力方法", ["テキストで貼り付け", "画像をアップロード"], horizontal=True)

problem_text = ""
image_data = None

if input_type == "テキストで貼り付け":
    problem_text = st.text_area("問題文をここに貼り付けてください", height=200)
else:
    uploaded_file = st.file_uploader("問題の画像をアップロード", type=["png", "jpg", "jpeg"])
    if uploaded_file:
        image_data = base64.standard_b64encode(uploaded_file.read()).decode("utf-8")
        st.image(uploaded_file, caption="アップロードされた問題", use_column_width=True)

st.subheader("② 生成する問題数")
num_questions = st.radio("", [1, 3, 5], horizontal=True)

st.subheader("③ 難易度")
difficulty = st.radio("", ["同じ難易度", "少し難しく"], horizontal=True)

if st.button("類似問題を生成する", type="primary", use_container_width=True):
    if not problem_text and not image_data:
        st.warning("問題を入力または画像をアップロードしてください。")
    else:
        with st.spinner("生成中..."):
            difficulty_instruction = "同じ難易度" if difficulty == "同じ難易度" else "少し難しい"
            prompt = f"""以下の問題を参考に、同じ形式・同じ分野の類似問題を{num_questions}問作成してください。
難易度は元の問題と{difficulty_instruction}にしてください。

各問題は以下の形式で出力してください：
【問題X】
（問題文）

【答え】
（解答）

【解説】
（簡単な解説）

---
"""
            if problem_text:
                prompt += f"参考にする問題：\n{problem_text}"
                messages = [{"role": "user", "content": prompt}]
            else:
                messages = [{
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": image_data}},
                        {"type": "text", "text": prompt + "上の画像の問題を参考にしてください。"}
                    ]
                }]

            response = client.messages.create(
                model="claude-opus-4-6",
                max_tokens=2000,
                messages=messages
            )
            st.subheader("生成された類似問題")
            st.markdown(response.content[0].text)
