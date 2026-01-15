#!/usr/bin/env python3
"""
Anthropic Responses API テストサンプル

このスクリプトはAnthropic Python SDKを使用した様々なAPIコールのサンプルです。

使用方法:
    1. pip install anthropic
    2. 環境変数 ANTHROPIC_API_KEY を設定
    3. python responses-api-test.py

参考: https://github.com/anthropics/anthropic-sdk-python
"""

import os
import json
import asyncio
from typing import Any


def check_api_key() -> bool:
    """APIキーが設定されているか確認"""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("エラー: ANTHROPIC_API_KEY 環境変数を設定してください")
        print("  export ANTHROPIC_API_KEY='your-api-key'")
        return False
    return True


# =============================================================================
# 1. 基本的なメッセージAPI
# =============================================================================
def basic_message_example():
    """基本的なメッセージAPIの例"""
    print("\n" + "=" * 60)
    print("1. 基本的なメッセージAPI")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": "こんにちは！あなたの名前と得意なことを教えてください。"
            }
        ]
    )

    print(f"\nモデル: {message.model}")
    print(f"停止理由: {message.stop_reason}")
    print(f"使用トークン: 入力={message.usage.input_tokens}, 出力={message.usage.output_tokens}")
    print(f"\n応答:\n{message.content[0].text}")


# =============================================================================
# 2. システムプロンプト付きメッセージ
# =============================================================================
def system_prompt_example():
    """システムプロンプトを使用した例"""
    print("\n" + "=" * 60)
    print("2. システムプロンプト付きメッセージ")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        system="あなたは関西弁を話すフレンドリーなアシスタントです。",
        messages=[
            {
                "role": "user",
                "content": "今日の気分はどう？"
            }
        ]
    )

    print(f"\n応答:\n{message.content[0].text}")


# =============================================================================
# 3. マルチターン会話
# =============================================================================
def multi_turn_example():
    """複数ターンの会話の例"""
    print("\n" + "=" * 60)
    print("3. マルチターン会話")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    messages = [
        {"role": "user", "content": "私の名前は田中です。覚えてください。"},
        {"role": "assistant", "content": "はい、田中さんですね。お名前を覚えました。よろしくお願いします！"},
        {"role": "user", "content": "私の名前を覚えていますか？"}
    ]

    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        messages=messages
    )

    print(f"\n会話履歴:")
    for msg in messages:
        print(f"  [{msg['role']}]: {msg['content']}")
    print(f"\n応答:\n{response.content[0].text}")


# =============================================================================
# 4. ストリーミングレスポンス
# =============================================================================
def streaming_example():
    """ストリーミングレスポンスの例"""
    print("\n" + "=" * 60)
    print("4. ストリーミングレスポンス")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    print("\nストリーミング出力:")
    with client.messages.stream(
        model="claude-sonnet-4-5-20250929",
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": "1から5まで数えて、それぞれの数字について一言コメントしてください。"
            }
        ]
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
    print()


# =============================================================================
# 5. 非同期ストリーミング
# =============================================================================
async def async_streaming_example():
    """非同期ストリーミングの例"""
    print("\n" + "=" * 60)
    print("5. 非同期ストリーミング")
    print("=" * 60)

    from anthropic import AsyncAnthropic

    client = AsyncAnthropic()

    print("\n非同期ストリーミング出力:")
    async with client.messages.stream(
        model="claude-sonnet-4-5-20250929",
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": "短い俳句を3つ詠んでください。"
            }
        ]
    ) as stream:
        async for text in stream.text_stream:
            print(text, end="", flush=True)
    print()

    # 最終メッセージを取得
    message = await stream.get_final_message()
    print(f"\n使用トークン: 入力={message.usage.input_tokens}, 出力={message.usage.output_tokens}")


# =============================================================================
# 6. ツール使用（Function Calling）
# =============================================================================
def tool_use_example():
    """ツール使用（関数呼び出し）の例"""
    print("\n" + "=" * 60)
    print("6. ツール使用（Function Calling）")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    # ツールの定義
    tools = [
        {
            "name": "get_weather",
            "description": "指定された都市の現在の天気を取得します",
            "input_schema": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "天気を取得する都市名（例: 東京、大阪）"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "温度の単位"
                    }
                },
                "required": ["city"]
            }
        },
        {
            "name": "calculate",
            "description": "数学的な計算を実行します",
            "input_schema": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "計算する数式（例: 2 + 2, 10 * 5）"
                    }
                },
                "required": ["expression"]
            }
        }
    ]

    # ツール呼び出しを含むメッセージを送信
    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        tools=tools,
        messages=[
            {
                "role": "user",
                "content": "東京の天気を教えてください。また、15 * 8 を計算してください。"
            }
        ]
    )

    print(f"\n停止理由: {response.stop_reason}")
    print("\n応答内容:")
    for block in response.content:
        if block.type == "text":
            print(f"  テキスト: {block.text}")
        elif block.type == "tool_use":
            print(f"  ツール呼び出し:")
            print(f"    名前: {block.name}")
            print(f"    ID: {block.id}")
            print(f"    入力: {json.dumps(block.input, ensure_ascii=False)}")


# =============================================================================
# 7. ツール使用の完全なフロー
# =============================================================================
def tool_use_complete_flow():
    """ツール使用の完全なフロー（呼び出し→結果返却→最終応答）"""
    print("\n" + "=" * 60)
    print("7. ツール使用の完全なフロー")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    # 模擬的な天気データを返す関数
    def get_weather(city: str, unit: str = "celsius") -> dict[str, Any]:
        """模擬的な天気データを返す"""
        weather_data = {
            "東京": {"temp": 22, "condition": "晴れ", "humidity": 45},
            "大阪": {"temp": 24, "condition": "曇り", "humidity": 55},
            "札幌": {"temp": 15, "condition": "雨", "humidity": 70},
        }
        data = weather_data.get(city, {"temp": 20, "condition": "不明", "humidity": 50})
        if unit == "fahrenheit":
            data["temp"] = data["temp"] * 9 / 5 + 32
        data["unit"] = "°F" if unit == "fahrenheit" else "°C"
        data["city"] = city
        return data

    tools = [
        {
            "name": "get_weather",
            "description": "指定された都市の現在の天気を取得します",
            "input_schema": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "都市名"},
                    "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
                },
                "required": ["city"]
            }
        }
    ]

    messages = [
        {"role": "user", "content": "東京と大阪の天気を比較して教えてください。"}
    ]

    print("\n[Step 1] ユーザーメッセージを送信...")
    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        tools=tools,
        messages=messages
    )

    # ツール呼び出しがある場合は処理
    while response.stop_reason == "tool_use":
        print(f"\n[Step 2] ツール呼び出しを検出 (stop_reason: {response.stop_reason})")

        # アシスタントの応答をメッセージ履歴に追加
        messages.append({"role": "assistant", "content": response.content})

        # ツール結果を収集
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  ツール実行: {block.name}({json.dumps(block.input, ensure_ascii=False)})")

                # ツールを実行
                if block.name == "get_weather":
                    result = get_weather(**block.input)
                else:
                    result = {"error": "Unknown tool"}

                print(f"  結果: {json.dumps(result, ensure_ascii=False)}")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, ensure_ascii=False)
                })

        # ツール結果をメッセージ履歴に追加
        messages.append({"role": "user", "content": tool_results})

        print("\n[Step 3] ツール結果を送信...")
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1024,
            tools=tools,
            messages=messages
        )

    print(f"\n[Step 4] 最終応答 (stop_reason: {response.stop_reason})")
    for block in response.content:
        if block.type == "text":
            print(f"\n{block.text}")


# =============================================================================
# 8. トークンカウント
# =============================================================================
def token_count_example():
    """トークンカウントの例"""
    print("\n" + "=" * 60)
    print("8. トークンカウント")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    messages = [
        {"role": "user", "content": "こんにちは、世界！これは日本語のテストメッセージです。"}
    ]

    # 事前にトークン数を確認
    count = client.messages.count_tokens(
        model="claude-sonnet-4-5-20250929",
        messages=messages
    )
    print(f"\n入力トークン数（事前計算）: {count.input_tokens}")

    # 実際のリクエスト
    response = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=100,
        messages=messages
    )

    print(f"実際の使用量:")
    print(f"  入力トークン: {response.usage.input_tokens}")
    print(f"  出力トークン: {response.usage.output_tokens}")


# =============================================================================
# 9. 画像入力（Vision）
# =============================================================================
def vision_example():
    """画像入力（Vision）の例"""
    print("\n" + "=" * 60)
    print("9. 画像入力（Vision）")
    print("=" * 60)

    from anthropic import Anthropic

    client = Anthropic()

    # Base64エンコードされた画像またはURLを使用
    # この例ではURL形式を使用
    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "url",
                            "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/300px-PNG_transparency_demonstration_1.png"
                        }
                    },
                    {
                        "type": "text",
                        "text": "この画像に何が写っていますか？日本語で説明してください。"
                    }
                ]
            }
        ]
    )

    print(f"\n応答:\n{message.content[0].text}")


# =============================================================================
# 10. エラーハンドリング
# =============================================================================
def error_handling_example():
    """エラーハンドリングの例"""
    print("\n" + "=" * 60)
    print("10. エラーハンドリング")
    print("=" * 60)

    from anthropic import Anthropic, APIError, RateLimitError, APIConnectionError

    client = Anthropic()

    try:
        # 無効なモデル名でエラーを発生させる（コメントアウト）
        # client.messages.create(
        #     model="invalid-model",
        #     max_tokens=100,
        #     messages=[{"role": "user", "content": "test"}]
        # )

        # 正常なリクエスト
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=50,
            messages=[{"role": "user", "content": "エラーハンドリングのテスト"}]
        )
        print(f"\n成功: {response.content[0].text}")

    except RateLimitError as e:
        print(f"レート制限エラー: {e}")
        print("→ しばらく待ってから再試行してください")

    except APIConnectionError as e:
        print(f"接続エラー: {e}")
        print("→ ネットワーク接続を確認してください")

    except APIError as e:
        print(f"APIエラー: {e}")
        print(f"ステータスコード: {e.status_code}")


# =============================================================================
# メイン実行
# =============================================================================
def main():
    """メイン実行関数"""
    print("=" * 60)
    print("Anthropic Responses API テストサンプル")
    print("=" * 60)

    if not check_api_key():
        return

    # 実行したいサンプルを選択
    examples = {
        "1": ("基本的なメッセージAPI", basic_message_example),
        "2": ("システムプロンプト付き", system_prompt_example),
        "3": ("マルチターン会話", multi_turn_example),
        "4": ("ストリーミング", streaming_example),
        "5": ("非同期ストリーミング", lambda: asyncio.run(async_streaming_example())),
        "6": ("ツール使用", tool_use_example),
        "7": ("ツール完全フロー", tool_use_complete_flow),
        "8": ("トークンカウント", token_count_example),
        "9": ("画像入力（Vision）", vision_example),
        "10": ("エラーハンドリング", error_handling_example),
        "all": ("全て実行", None),
    }

    print("\n実行するサンプルを選択してください:")
    for key, (name, _) in examples.items():
        print(f"  {key}: {name}")

    choice = input("\n選択 (デフォルト: all): ").strip() or "all"

    if choice == "all":
        # 全てのサンプルを実行
        for key, (name, func) in examples.items():
            if key != "all" and func:
                try:
                    func()
                except Exception as e:
                    print(f"\nエラー ({name}): {e}")
    elif choice in examples and examples[choice][1]:
        examples[choice][1]()
    else:
        print(f"無効な選択: {choice}")


if __name__ == "__main__":
    main()
