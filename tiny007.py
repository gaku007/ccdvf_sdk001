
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
        "description": "2つの整数を足し算するツール",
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
    {"role": "user", "content": "10と20を足して"}
]

# ① Claude API呼び出し
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    system=system,
    tools=tools,
    tool_choice={"type": "tool", "name": "add"},
    messages=messages
)

print("停止理由:", response.stop_reason)

# ② Claudeの応答を履歴に追加
messages.append({
    "role": "assistant",
    "content": response.content
})

# ③ Pythonでツールを実行
for block in response.content:
    if block.type == "tool_use":
        result = block.input["a"] + block.input["b"]
        print("Pythonの計算結果:", result)

        # ④ tool_resultを履歴に追加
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

# ⑤ 結果をClaudeに返す
final = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    system=system,
    tools=tools,
    tool_choice={"type": "auto"},
    messages=messages
)

# ⑥ 最終回答
print("最終停止理由:", final.stop_reason)

for block in final.content:
    if block.type == "text":
        print("Claude:", block.text)
