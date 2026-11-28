
import anthropic
import json

client = anthropic.Anthropic()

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

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    stream=True,
    tools=tools,
    tool_choice={"type": "tool", "name": "add"},
    messages=[
        {"role": "user", "content": "10と20を足して"}
    ]
)

# ツール引数を蓄積
json_buffer = ""

for event in response:

    if event.type == "content_block_start":
        if event.content_block.type == "tool_use":
            print("ツール名:", event.content_block.name)
            print("ツールID:", event.content_block.id)

    elif event.type == "content_block_delta":
        if event.delta.type == "input_json_delta":
            print("受信:", repr(event.delta.partial_json))
            json_buffer += event.delta.partial_json

    elif event.type == "content_block_stop":
        if json_buffer:
            arguments = json.loads(json_buffer)
            print("完成した引数:", arguments)
            json_buffer = ""

    elif event.type == "message_delta":
        print("停止理由:", event.delta.stop_reason)
