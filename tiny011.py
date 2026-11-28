
import asyncio
import anthropic

client = anthropic.AsyncAnthropic()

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

# ① 非同期ツール
async def add(block):
    try:
        a = block.input["a"]
        b = block.input["b"]

        # エラーを意図的に発生させる
        if a == 10:
            raise ValueError("計算できません")

        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": str(a + b)
        }

    except Exception as e:
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": str(e),
            "is_error": True
        }


async def main():
    messages = [
        {
            "role": "user",
            "content": "10+20と30+40をそれぞれaddツールで計算して"
        }
    ]

    while True:
        # ② 非同期API呼び出し
        response = await client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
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

        if response.stop_reason != "tool_use":
            break

        # ③ ツール要求を取り出す
        calls = [
            block for block in response.content
            if block.type == "tool_use"
        ]

        print("ツール呼び出し数:", len(calls))

        # ④ Python側で並列実行
        results = await asyncio.gather(
            *(add(block) for block in calls)
        )

        # ⑤ 結果をまとめて返す
        messages.append({
            "role": "user",
            "content": results
        })


asyncio.run(main())


