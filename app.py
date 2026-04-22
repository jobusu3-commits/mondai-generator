import streamlit as st
import anthropic
import base64

st.set_page_config(page_title="類似問題ジェネレーター", layout="centered")
st.title("📝 類似問題ジェネレーター")
st.caption("問題を入力するだけで、AIが類似問題を自動生成します。")

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])

EXAM_PRESETS = {
    "指定なし": "",
    "日経テスト": "日経テスト（日本経済新聞社主催のビジネス経済知識テスト）",
    "FP2級": "FP技能検定2級（ファイナンシャルプランニング）",
    "宅建": "宅地建物取引士試験",
    "簿記3級": "日商簿記検定3級",
    "TOEIC": "TOEIC L&R TEST",
}

st.subheader("① 試験の種類")
exam_type = st.selectbox("試験を選ぶ（任意）", list(EXAM_PRESETS.keys()))

st.subheader("② 問題を入力")
input_type = st.radio("入力方法", ["テキストで貼り付け", "画像をアップロード"], horizontal=True)

problem_text = ""
image_data = None
image_media_type = "image/jpeg"

if input_type == "テキストで貼り付け":
    problem_text = st.text_area("問題文をここに貼り付けてください", height=200)
else:
    uploaded_file = st.file_uploader("問題の画像をアップロード", type=["png", "jpg", "jpeg"])
    if uploaded_file:
        image_data = base64.standard_b64encode(uploaded_file.read()).decode("utf-8")
        if uploaded_file.type == "image/png":
            image_media_type = "image/png"
        st.image(uploaded_file, caption="アップロードされた問題", use_column_width=True)

source_text = st.text_input("出典（任意）", placeholder="例：日経TEST 2023年度版 問題23")

st.subheader("③ 生成する問題数")
num_questions = st.radio("", [1, 3, 5, 10])

st.subheader("④ 難易度")
difficulty = st.radio("", ["同じ難易度", "少し難しく"])

if st.button("類似問題を生成する", type="primary", use_container_width=True):
    if not problem_text and not image_data:
        st.warning("問題を入力または画像をアップロードしてください。")
    else:
        difficulty_instruction = "同じ難易度" if difficulty == "同じ難易度" else "少し難しい"
        exam_instruction = f"この問題は{EXAM_PRESETS[exam_type]}の問題です。その試験の出題傾向・形式に合わせてください。\n\n" if EXAM_PRESETS[exam_type] else ""
        source_instruction = f"\n\n各問題の末尾に「【出典】{source_text}を参考に作成」と表記してください。" if source_text else ""

        prompt = f"""{exam_instruction}以下の問題を参考に、同じ形式・同じ分野の類似問題を{num_questions}問作成してください。
難易度は元の問題と{difficulty_instruction}にしてください。

重要：数値・選択肢・条件・固有名詞は必ず変更してください。元の問題をそのままコピーしないでください。

各問題は以下の形式で出力してください（選択肢は必ず1行ずつ改行すること）：
【問題X】
（問題文）

A. （選択肢A）
B. （選択肢B）
C. （選択肢C）
D. （選択肢D）

【答え】
（解答）

【解説】
（簡単な解説）{source_instruction}

---
"""
        if problem_text:
            prompt += f"参考にする問題：\n{problem_text}"
            messages = [{"role": "user", "content": prompt}]
        else:
            messages = [{
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": image_media_type, "data": image_data}},
                    {"type": "text", "text": prompt + "上の画像の問題を参考にしてください。"}
                ]
            }]

        st.subheader("生成された類似問題")
        result_placeholder = st.empty()
        full_text = ""

        with client.messages.stream(
            model="claude-sonnet-4-6",
            max_tokens=4000,
            messages=messages
        ) as stream:
            for text in stream.text_stream:
                full_text += text
                result_placeholder.markdown(full_text + "▌")

        result_placeholder.markdown(full_text)

        st.divider()
        st.caption("コピー用（右上のアイコンでコピー）")
        st.code(full_text, language=None)

        st.warning("⚠️ AIが生成した問題です。数値・順位・統計データは必ず原典や公式資料で確認してください。")
