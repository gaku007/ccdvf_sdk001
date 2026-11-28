
import anthropic
import json

client = anthropic.Anthropic()

# ① Claudeにツールを教える
tools = [
    {
        "name": "add",
        "description": "2つの数値を足し算する",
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

# ② Claude APIを呼び出す
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    tools=tools,
    tool_choice={
        "type": "auto",
        "disable_parallel_tool_use": True
    },
    messages=[
        {"role": "user", "content": "10と20を足して"}
    ]
)

# ③ Claudeからtool_useを受け取る
for block in response.content:
    if block.type == "tool_use":
        print("ツール名:", block.name)
        print("引数:", block.input)

        # ④ Python側で計算する
        result = block.input["a"] + block.input["b"]

        # ⑤ tool_resultをClaudeに返す
        final = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            tools=tools,
            messages=[
                {"role": "user", "content": "10と20を足して"},
                {
                    "role": "assistant",
                    "content": response.content
                },
                {
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result)
                    }]
                }
            ]
        )

        # ⑥ 最終回答
        for item in final.content:
            if item.type == "text":
                print("Claude:", item.text)
