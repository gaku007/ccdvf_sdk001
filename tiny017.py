
import anthropic
import json

client = anthropic.Anthropic()

# ① ツール定義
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
    {"role": "user", "content": "10と20を足して"}
]

# ② ストリーミングでツール引数を受信
tool_id = None
tool_name = None
json_buffer = ""

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    tools=tools,
    tool_choice={"type": "tool", "name": "add"},
    stream=True,
    messages=messages
)

for event in response:

    if event.type == "content_block_start":
        if event.content_block.type == "tool_use":
            tool_id = event.content_block.id
            tool_name = event.content_block.name
            print("ツール名:", tool_name)

    elif event.type == "content_block_delta":
        if event.delta.type == "input_json_delta":
            json_buffer += event.delta.partial_json
            print("受信:", repr(event.delta.partial_json))

    elif event.type == "message_delta":
        print("停止理由:", event.delta.stop_reason)

# ③ JSONを完成させる
args = json.loads(json_buffer)
print("完成した引数:", args)

# ④ Pythonで足し算を実行
result = args["a"] + args["b"]
print("計算結果:", result)

# ⑤ tool_useを履歴に追加
messages.append({
    "role": "assistant",
    "content": [
        {
            "type": "tool_use",
            "id": tool_id,
            "name": tool_name,
            "input": args
        }
    ]
})

# ⑥ tool_resultを履歴に追加
messages.append({
    "role": "user",
    "content": [
        {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "content": str(result)
        }
    ]
})

# ⑦ Claudeに結果を返して最終回答
final = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    tools=tools,
    messages=messages
)

for block in final.content:
    if block.type == "text":
        print("Claude:", block.text)
