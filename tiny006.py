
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

# ① 足し算ツールの定義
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

# ② Claude API呼び出し
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system=system,
    tools=tools,
    tool_choice={"type": "tool", "name": "add"},
    messages=[
        {"role": "user", "content": "10と20を足して"}
    ]
)

# ③ 停止理由
print("response:", response)
print("停止理由:", response.stop_reason)

# ④ tool_useの内容を表示
for block in response.content:
    print("ブロックタイプ:", block.type)
    if block.type == "tool_use":
        print("ツール名:", block.name)  
        print("ツールID:", block.id)
        print("引数:", block.input)
