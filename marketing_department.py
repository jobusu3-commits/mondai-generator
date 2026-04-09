"""
マーケティング部 - 類似問題ジェネレーターのマーケティング担当AIエージェント群
"""

import anthropic
import json
import os
import tomllib

# Streamlit secrets.toml からAPIキーを読み込む
_secrets_path = os.path.join(os.path.dirname(__file__), ".streamlit", "secrets.toml")
if os.path.exists(_secrets_path):
    with open(_secrets_path, "rb") as f:
        _secrets = tomllib.load(f)
    os.environ.setdefault("ANTHROPIC_API_KEY", _secrets.get("ANTHROPIC_API_KEY", ""))

client = anthropic.Anthropic()

TOOL_INFO = """
【ツール名】類似問題ジェネレーター

【概要】
問題文や問題画像を入力するだけで、AIが自動で類似問題を生成するWebアプリ。
教師・講師・受験生が問題作成の手間を大幅に削減できる。

【主な機能】
- 問題をテキストで貼り付け or 画像でアップロード
- 生成数を選択（1問・3問・5問）
- 難易度を選択（同じ難易度 / 少し難しく）
- Claude AIによる高品質な類似問題生成
- 問題文・解答・解説をセットで出力

【ターゲット候補】
- 学校の先生・塾講師（問題作成の効率化）
- 受験生（類題演習）
- 教材制作会社
- 家庭教師
"""


def call_agent(role: str, system: str, task: str) -> str:
    """エージェントを呼び出す共通関数"""
    print(f"\n{'='*60}")
    print(f"[{role}] 作業中...")
    print('='*60)

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": task}]
    )

    # テキストブロックを取得
    result = next(
        (block.text for block in response.content if block.type == "text"),
        ""
    )
    print(result)
    return result


def marketing_manager() -> dict:
    """マーケティングマネージャー：戦略立案"""
    system = """あなたは教育テック分野に精通したベテランのマーケティングマネージャーです。
データドリブンな戦略立案と、ターゲットの心理を掴むメッセージ設計が得意です。"""

    task = f"""以下のツールのマーケティング戦略を立案してください。

{TOOL_INFO}

以下をJSON形式で出力してください（コードブロックなし、JSONのみ）：
{{
  "target_audiences": [
    {{"persona": "ペルソナ名", "pain_point": "課題", "appeal": "訴求ポイント"}},
    {{"persona": "ペルソナ名", "pain_point": "課題", "appeal": "訴求ポイント"}},
    {{"persona": "ペルソナ名", "pain_point": "課題", "appeal": "訴求ポイント"}}
  ],
  "key_messages": ["メッセージ1", "メッセージ2", "メッセージ3"],
  "channels": ["チャネル1", "チャネル2", "チャネル3"],
  "campaign_theme": "キャンペーンテーマ"
}}"""

    result = call_agent("マーケティングマネージャー", system, task)

    try:
        # JSON部分を抽出してパース
        start = result.find("{")
        end = result.rfind("}") + 1
        if start != -1 and end > start:
            return json.loads(result[start:end])
    except json.JSONDecodeError:
        pass

    return {"key_messages": [], "campaign_theme": "AIで問題作成を革新する", "target_audiences": [], "channels": []}


def copywriter(strategy: dict) -> str:
    """コピーライター：キャッチコピー作成"""
    system = """あなたはプロのコピーライターです。
教育分野のプロダクトを数多く手がけており、刺さる言葉で心を動かすコピーが得意です。
短くて力強く、ターゲットの痛みと希望を的確に突くコピーを書きます。"""

    task = f"""以下のツールとマーケティング戦略に基づき、コピーを作成してください。

【ツール情報】
{TOOL_INFO}

【戦略】
キャンペーンテーマ：{strategy.get('campaign_theme', '')}
主要メッセージ：{json.dumps(strategy.get('key_messages', []), ensure_ascii=False)}

以下を作成してください：

■ メインキャッチコピー（15〜20文字、インパクト重視）

■ サブコピー（40〜60文字、ベネフィットを伝える）

■ LPファーストビュー用ヘッドライン（30〜50文字）

■ ターゲット別バリエーション（各15文字以内）
- 先生・講師向け：
- 受験生向け：
- 教材制作者向け："""

    return call_agent("コピーライター", system, task)


def sns_manager(strategy: dict) -> str:
    """SNS担当：投稿文作成"""
    system = """あなたはSNSマーケティングの専門家です。
教育・学習系コンテンツのバズらせ方を熟知しており、
ターゲットの心に刺さるSNS投稿を書くのが得意です。
絵文字の使い方、ハッシュタグ戦略、投稿タイミングにも精通しています。"""

    task = f"""以下のツールのSNS投稿文を作成してください。

【ツール情報】
{TOOL_INFO}

【戦略】
キャンペーンテーマ：{strategy.get('campaign_theme', '')}

以下を作成してください：

■ X（Twitter）投稿文 ×3パターン（各140文字以内）
パターン1（問題提起型）：
パターン2（ベネフィット訴求型）：
パターン3（ストーリー型）：

■ Instagram投稿キャプション（300文字以内）

■ 推奨ハッシュタグ（10個）"""

    return call_agent("SNS担当", system, task)


def content_writer(strategy: dict) -> str:
    """コンテンツライター：ブログ記事企画"""
    system = """あなたはコンテンツマーケティングの専門家です。
SEOと読者への価値提供を両立させた、読まれる・シェアされる記事を書きます。
教育分野のキーワード戦略にも精通しています。"""

    task = f"""以下のツールのブログ記事企画を立案してください。

【ツール情報】
{TOOL_INFO}

【戦略】
ターゲット：{json.dumps([a.get('persona','') for a in strategy.get('target_audiences', [])], ensure_ascii=False)}

以下を作成してください：

■ SEO記事タイトル案（5本）
※検索意図を意識したタイトルで

■ 最も効果的な記事1本の詳細アウトライン
- 記事タイトル：
- 想定キーワード：
- 導入文（200文字）：
- H2見出し構成（5〜7個）と各セクションの内容（2〜3行）：
- CTA（行動喚起）："""

    return call_agent("コンテンツライター", system, task)


def run_marketing_department():
    print("\n" + "="*60)
    print("[START] マーケティング部 始動")
    print("        対象ツール：類似問題ジェネレーター")
    print("="*60)

    # Step 1: マーケティングマネージャーが戦略立案
    strategy = marketing_manager()

    # Step 2: コピーライターがキャッチコピー作成
    copywriter(strategy)

    # Step 3: SNS担当が投稿文作成
    sns_manager(strategy)

    # Step 4: コンテンツライターがブログ記事企画
    content_writer(strategy)

    print("\n" + "="*60)
    print("[DONE] マーケティング部 作業完了！")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_marketing_department()
