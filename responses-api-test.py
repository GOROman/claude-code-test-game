#!/usr/bin/env python3
"""
OpenAI Responses API テストサンプル

このスクリプトはOpenAI Python SDKのResponses APIを使用した様々なサンプルです。
Responses APIはChat Completions APIの進化版で、エージェント機能が強化されています。

使用方法:
    1. pip install openai
    2. 環境変数 OPENAI_API_KEY を設定
    3. python responses-api-test.py

参考:
    - https://platform.openai.com/docs/api-reference/responses
    - https://platform.openai.com/docs/guides/responses
"""

import os
import json
import asyncio
from typing import Any


def check_api_key() -> bool:
    """APIキーが設定されているか確認"""
    if not os.environ.get("OPENAI_API_KEY"):
        print("エラー: OPENAI_API_KEY 環境変数を設定してください")
        print("  export OPENAI_API_KEY='your-api-key'")
        return False
    return True


# =============================================================================
# 1. 基本的なResponses API
# =============================================================================
def basic_response_example():
    """基本的なResponses APIの例"""
    print("\n" + "=" * 60)
    print("1. 基本的なResponses API")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    response = client.responses.create(
        model="gpt-4.1",
        input="こんにちは！あなたの名前と得意なことを教えてください。"
    )

    print(f"\nレスポンスID: {response.id}")
    print(f"モデル: {response.model}")
    print(f"ステータス: {response.status}")
    print(f"\n応答:\n{response.output_text}")


# =============================================================================
# 2. システムプロンプト付きメッセージ
# =============================================================================
def system_prompt_example():
    """システムプロンプトを使用した例"""
    print("\n" + "=" * 60)
    print("2. システムプロンプト付きメッセージ")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    response = client.responses.create(
        model="gpt-4.1",
        instructions="あなたは関西弁を話すフレンドリーなアシスタントです。",
        input="今日の気分はどう？"
    )

    print(f"\n応答:\n{response.output_text}")


# =============================================================================
# 3. マルチターン会話（previous_response_id使用）
# =============================================================================
def multi_turn_example():
    """複数ターンの会話の例（previous_response_idを使用）"""
    print("\n" + "=" * 60)
    print("3. マルチターン会話（previous_response_id）")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    # 最初のメッセージ
    print("\n[Turn 1] ユーザー: 私の名前は田中です。覚えてください。")
    response1 = client.responses.create(
        model="gpt-4.1",
        input="私の名前は田中です。覚えてください。"
    )
    print(f"アシスタント: {response1.output_text}")

    # 2回目のメッセージ（previous_response_idで会話を継続）
    print("\n[Turn 2] ユーザー: 私の名前を覚えていますか？")
    response2 = client.responses.create(
        model="gpt-4.1",
        input="私の名前を覚えていますか？",
        previous_response_id=response1.id
    )
    print(f"アシスタント: {response2.output_text}")


# =============================================================================
# 4. ストリーミングレスポンス
# =============================================================================
def streaming_example():
    """ストリーミングレスポンスの例"""
    print("\n" + "=" * 60)
    print("4. ストリーミングレスポンス")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    print("\nストリーミング出力:")
    stream = client.responses.create(
        model="gpt-4.1",
        input="1から5まで数えて、それぞれの数字について一言コメントしてください。",
        stream=True
    )

    for event in stream:
        # テキストデルタイベントを処理
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type == "response.completed":
            print(f"\n\n[完了] ステータス: {event.response.status}")


# =============================================================================
# 5. 非同期ストリーミング
# =============================================================================
async def async_streaming_example():
    """非同期ストリーミングの例"""
    print("\n" + "=" * 60)
    print("5. 非同期ストリーミング")
    print("=" * 60)

    from openai import AsyncOpenAI

    client = AsyncOpenAI()

    print("\n非同期ストリーミング出力:")
    stream = await client.responses.create(
        model="gpt-4.1",
        input="短い俳句を3つ詠んでください。",
        stream=True
    )

    async for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type == "response.completed":
            print(f"\n\n[完了]")


# =============================================================================
# 6. Web検索ツール
# =============================================================================
def web_search_example():
    """Web検索ツールの例"""
    print("\n" + "=" * 60)
    print("6. Web検索ツール")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    response = client.responses.create(
        model="gpt-4.1",
        tools=[{"type": "web_search"}],
        input="今日の東京の天気はどうですか？最新の情報を教えてください。"
    )

    print(f"\n応答:\n{response.output_text}")

    # 検索結果の詳細を表示
    print("\n--- 出力アイテム ---")
    for item in response.output:
        print(f"タイプ: {item.type}")
        if hasattr(item, "content"):
            print(f"内容: {item.content[:100]}..." if len(str(item.content)) > 100 else f"内容: {item.content}")


# =============================================================================
# 7. カスタム関数呼び出し（Function Calling）
# =============================================================================
def function_calling_example():
    """カスタム関数呼び出しの例"""
    print("\n" + "=" * 60)
    print("7. カスタム関数呼び出し（Function Calling）")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    # カスタム関数の定義
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "指定された都市の現在の天気を取得します",
                "parameters": {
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
            }
        },
        {
            "type": "function",
            "function": {
                "name": "calculate",
                "description": "数学的な計算を実行します",
                "parameters": {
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
        }
    ]

    response = client.responses.create(
        model="gpt-4.1",
        tools=tools,
        input="東京の天気を教えてください。また、15 * 8 を計算してください。"
    )

    print(f"\nステータス: {response.status}")
    print("\n出力アイテム:")
    for item in response.output:
        print(f"  タイプ: {item.type}")
        if item.type == "function_call":
            print(f"    関数名: {item.name}")
            print(f"    引数: {item.arguments}")


# =============================================================================
# 8. 関数呼び出しの完全フロー
# =============================================================================
def function_calling_complete_flow():
    """関数呼び出しの完全なフロー"""
    print("\n" + "=" * 60)
    print("8. 関数呼び出しの完全フロー")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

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
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "指定された都市の現在の天気を取得します",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "都市名"},
                        "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
                    },
                    "required": ["city"]
                }
            }
        }
    ]

    print("\n[Step 1] ユーザーメッセージを送信...")
    response = client.responses.create(
        model="gpt-4.1",
        tools=tools,
        input="東京と大阪の天気を比較して教えてください。"
    )

    # 関数呼び出しがある場合は処理
    function_calls = [item for item in response.output if item.type == "function_call"]

    if function_calls:
        print(f"\n[Step 2] {len(function_calls)}個の関数呼び出しを検出")

        # 関数を実行して結果を収集
        tool_outputs = []
        for call in function_calls:
            print(f"  関数実行: {call.name}({call.arguments})")
            args = json.loads(call.arguments)

            if call.name == "get_weather":
                result = get_weather(**args)
            else:
                result = {"error": "Unknown function"}

            print(f"  結果: {json.dumps(result, ensure_ascii=False)}")
            tool_outputs.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(result, ensure_ascii=False)
            })

        print("\n[Step 3] 関数結果を送信...")
        final_response = client.responses.create(
            model="gpt-4.1",
            previous_response_id=response.id,
            input=tool_outputs
        )

        print(f"\n[Step 4] 最終応答:")
        print(final_response.output_text)
    else:
        print(f"\n応答:\n{response.output_text}")


# =============================================================================
# 9. コードインタープリタ
# =============================================================================
def code_interpreter_example():
    """コードインタープリタツールの例"""
    print("\n" + "=" * 60)
    print("9. コードインタープリタ")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    response = client.responses.create(
        model="gpt-4.1",
        tools=[{"type": "code_interpreter"}],
        input="フィボナッチ数列の最初の20項を計算して、グラフで可視化してください。"
    )

    print(f"\n応答:\n{response.output_text}")

    # コード実行結果の詳細
    print("\n--- 出力アイテム ---")
    for item in response.output:
        print(f"タイプ: {item.type}")


# =============================================================================
# 10. 画像入力（Vision）
# =============================================================================
def vision_example():
    """画像入力（Vision）の例"""
    print("\n" + "=" * 60)
    print("10. 画像入力（Vision）")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    response = client.responses.create(
        model="gpt-4.1",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_image",
                        "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/300px-PNG_transparency_demonstration_1.png"
                    },
                    {
                        "type": "input_text",
                        "text": "この画像に何が写っていますか？日本語で説明してください。"
                    }
                ]
            }
        ]
    )

    print(f"\n応答:\n{response.output_text}")


# =============================================================================
# 11. ステートフルな会話（store: true）
# =============================================================================
def stateful_conversation_example():
    """ステートフルな会話の例"""
    print("\n" + "=" * 60)
    print("11. ステートフルな会話（store: true）")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    # ステートを保存する会話
    response1 = client.responses.create(
        model="gpt-4.1",
        input="私は数学が好きです。特に微分積分に興味があります。",
        store=True  # 状態を保存
    )
    print(f"\n[Turn 1] {response1.output_text}")

    # 前の会話を参照して継続
    response2 = client.responses.create(
        model="gpt-4.1",
        input="私の興味について何か提案はありますか？",
        previous_response_id=response1.id,
        store=True
    )
    print(f"\n[Turn 2] {response2.output_text}")


# =============================================================================
# 12. 構造化出力（Structured Outputs）
# =============================================================================
def structured_output_example():
    """構造化出力の例"""
    print("\n" + "=" * 60)
    print("12. 構造化出力（Structured Outputs）")
    print("=" * 60)

    from openai import OpenAI

    client = OpenAI()

    # JSON Schemaで出力形式を指定
    response = client.responses.create(
        model="gpt-4.1",
        input="東京、大阪、名古屋の3都市について、人口と特徴を教えてください。",
        text={
            "format": {
                "type": "json_schema",
                "name": "cities_info",
                "schema": {
                    "type": "object",
                    "properties": {
                        "cities": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "population": {"type": "string"},
                                    "features": {
                                        "type": "array",
                                        "items": {"type": "string"}
                                    }
                                },
                                "required": ["name", "population", "features"]
                            }
                        }
                    },
                    "required": ["cities"]
                }
            }
        }
    )

    print(f"\n応答（JSON）:")
    # JSONとしてパースして整形表示
    try:
        data = json.loads(response.output_text)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    except json.JSONDecodeError:
        print(response.output_text)


# =============================================================================
# 13. エラーハンドリング
# =============================================================================
def error_handling_example():
    """エラーハンドリングの例"""
    print("\n" + "=" * 60)
    print("13. エラーハンドリング")
    print("=" * 60)

    from openai import OpenAI, APIError, RateLimitError, APIConnectionError

    client = OpenAI()

    try:
        response = client.responses.create(
            model="gpt-4.1",
            input="エラーハンドリングのテスト"
        )
        print(f"\n成功: {response.output_text}")

    except RateLimitError as e:
        print(f"レート制限エラー: {e}")
        print("→ しばらく待ってから再試行してください")

    except APIConnectionError as e:
        print(f"接続エラー: {e}")
        print("→ ネットワーク接続を確認してください")

    except APIError as e:
        print(f"APIエラー: {e}")


# =============================================================================
# メイン実行
# =============================================================================
def main():
    """メイン実行関数"""
    print("=" * 60)
    print("OpenAI Responses API テストサンプル")
    print("=" * 60)

    if not check_api_key():
        return

    # 実行したいサンプルを選択
    examples = {
        "1": ("基本的なResponses API", basic_response_example),
        "2": ("システムプロンプト付き", system_prompt_example),
        "3": ("マルチターン会話", multi_turn_example),
        "4": ("ストリーミング", streaming_example),
        "5": ("非同期ストリーミング", lambda: asyncio.run(async_streaming_example())),
        "6": ("Web検索ツール", web_search_example),
        "7": ("関数呼び出し", function_calling_example),
        "8": ("関数呼び出し完全フロー", function_calling_complete_flow),
        "9": ("コードインタープリタ", code_interpreter_example),
        "10": ("画像入力（Vision）", vision_example),
        "11": ("ステートフル会話", stateful_conversation_example),
        "12": ("構造化出力", structured_output_example),
        "13": ("エラーハンドリング", error_handling_example),
        "all": ("全て実行", None),
    }

    print("\n実行するサンプルを選択してください:")
    for key, (name, _) in examples.items():
        print(f"  {key}: {name}")

    choice = input("\n選択 (デフォルト: 1): ").strip() or "1"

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
