
import anthropic

client = anthropic.Anthropic()

system = [
    {
        "type": "text",
        "text": "あなたは親切なPython講師です。",
        "cache_control": {"type": "ephemeral"}
    }
]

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
        "content": "10+20と30+40を、それぞれaddツールで計算して"
    }
]

while True:
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        system=system,
        tools=tools,
        tool_choice={
            "type": "auto",
            "disable_parallel_tool_use": False
        },
        messages=messages
    )

    print("停止理由:", response.stop_reason)

    messages.append({
        "role": "assistant",
        "content": response.content
    })

    if response.stop_reason == "end_turn":
        for block in response.content:
            if block.type == "text":
                print("Claude:", block.text)
        break

    if response.stop_reason == "tool_use":

        # 複数のtool_resultをまとめる
        results = []

        for block in response.content:
            if block.type == "tool_use":
                a = block.input["a"]
                b = block.input["b"]
                result = a + b

                print(f"ツール実行: {a} + {b} = {result}")

                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result)
                })

        # まとめて1つのuserメッセージで返す
        messages.append({
            "role": "user",
            "content": results
        })

        continue

    print("処理終了:", response.stop_reason)
    break
