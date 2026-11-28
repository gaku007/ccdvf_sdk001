
import anthropic

client = anthropic.Anthropic()

# キャッシュ定義
system = [
    {
        "type": "text",
        "text": "あなたは親切なPython講師です。",
        "cache_control": {"type": "ephemeral"}
    }
]

# ツール定義
tools = [
    {
        "name": "add",
        "description": "2つの整数を足し算する",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "integer"},
                "b": {"type": "integer"}
            },
            "required": ["a", "b"]
        }
    }
]

messages = [
    {
        "role": "user",
        "content": "10と20を足して、その結果に5を足して"
    }
]

# エージェントループ
while True:

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        system=system,
        tools=tools,
        tool_choice={
            "type": "auto",
            "disable_parallel_tool_use": True
        },
        messages=messages
    )

    print("停止理由:", response.stop_reason)

    # Claudeの応答を履歴に追加
    messages.append({
        "role": "assistant",
        "content": response.content
    })

    # 回答完了なら終了
    if response.stop_reason == "end_turn":
        for block in response.content:
            if block.type == "text":
                print("Claude:", block.text)
        break

    # ツール実行要求
    if response.stop_reason == "tool_use":

        for block in response.content:
            if block.type == "tool_use":

                a = block.input["a"]
                b = block.input["b"]
                result = a + b

                print(f"ツール実行: {a} + {b} = {result}")

                messages.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": str(result)
                        }
                    ]
                })

        continue

    # その他の停止理由
    print("処理終了:", response.stop_reason)
    break
