
import asyncio
import json
from anthropic import AsyncAnthropic

client = AsyncAnthropic()

# True: 並列許可 / False: 並列禁止
PARALLEL = False

MODEL = "claude-haiku-4-5-20251001"

# ① Claudeに渡すツール定義
tools = [
    {
        "name": "get_weather",
        "description": "指定された日本の都市の気温を取得する",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string"}
            },
            "required": ["city"]
        }
    }
]

# ② Python側で実行するツール（ダミーデータ）
async def get_weather(city):
    print(f"[開始] {city}")
    await asyncio.sleep(2)  # 外部APIの待ち時間を再現

    temperatures = {
        "東京": 20,
        "大阪": 22,
        "名古屋": 21
    }
    result = {
        "city": city,
        "temperature": temperatures.get(city, 18)
    }
    print(f"[終了] {city}")
    return result


# ③ tool_useを実行し、tool_resultを作る
async def execute_tool(block):
    try:
        if block.name != "get_weather":
            raise ValueError(f"未対応のツール: {block.name}")

        result = await get_weather(block.input["city"])
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": json.dumps(result, ensure_ascii=False)
        }
    except Exception as e:
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": str(e),
            "is_error": True
        }


async def main():
    print("=== Claudeのツール並列実行テスト ===")
    messages = [
        {
            "role": "user",
            "content": "東京、大阪、名古屋の気温をすべて調べて比較して"
        }
    ]

    while True:
        # ④ Claude APIを呼び出す
        response = await client.messages.create(
            model=MODEL,
            max_tokens=1024,
            tools=tools,
            tool_choice={
                "type": "auto",
                "disable_parallel_tool_use": not PARALLEL
            },
            messages=messages
        )

        print(f"\nstop_reason: {response.stop_reason}")

        # ⑤ Claudeの回答全体を履歴に保存
        messages.append({
            "role": "assistant",
            "content": [
                block.model_dump(exclude_none=True)
                for block in response.content
            ]
        })

        if response.stop_reason == "end_turn":
            print("\n[最終回答]")
            for block in response.content:
                if block.type == "text":
                    print(block.text)
            break

        if response.stop_reason != "tool_use":
            print("その他の停止理由:", response.stop_reason)
            break

        # ⑥ tool_useブロックを抽出
        tool_calls = [
            block for block in response.content
            if block.type == "tool_use"
        ]

        print(f"tool_useの数: {len(tool_calls)}")

        # ⑦ Python側でツールを実行
        if PARALLEL:
            # 同時実行
            tool_results = await asyncio.gather(
                *(execute_tool(block) for block in tool_calls)
            )
        else:
            # 順番に実行
            tool_results = []
            for block in tool_calls:
                result = await execute_tool(block)
                tool_results.append(result)

        # ⑧ すべての結果を1つのuserメッセージで返す
        messages.append({
            "role": "user",
            "content": tool_results
        })

        print(f"返却するtool_resultの数: {len(tool_results)}")


if __name__ == "__main__":
    asyncio.run(main())
