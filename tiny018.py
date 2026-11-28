
import anthropic
import json

client = anthropic.Anthropic()

tools = [{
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
}]

messages = [
    {"role": "user", "content": "10と20を足して"}
]

# テスト用：Trueで途中切断を再現
TEST_DISCONNECT = True

for attempt in range(3):
    tool_id = None
    tool_name = None
    json_buffer = ""
    completed = False
    stop_reason = None

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            tools=tools,
            tool_choice={"type": "tool", "name": "add"},
            stream=True,
            messages=messages
        )

        with response:
            for event in response:

                if event.type == "content_block_start":
                    if event.content_block.type == "tool_use":
                        tool_id = event.content_block.id
                        tool_name = event.content_block.name

                elif event.type == "content_block_delta":
                    if event.delta.type == "input_json_delta":
                        json_buffer += event.delta.partial_json

                        # 最初の試行だけ人工的に切断
                        if TEST_DISCONNECT and attempt == 0:
                            raise ConnectionError("テスト用の切断")

                elif event.type == "message_delta":
                    stop_reason = event.delta.stop_reason

                elif event.type == "message_stop":
                    completed = True

        if not completed:
            raise RuntimeError("message_stopを受信できませんでした")

        if stop_reason != "tool_use" or not tool_id:
            raise RuntimeError("正常なtool_useが得られませんでした")

        args = json.loads(json_buffer)
        result = args["a"] + args["b"]

        print("計算結果:", result)

        # 完成したtool_useだけ履歴に追加
        messages.append({
            "role": "assistant",
            "content": [{
                "type": "tool_use",
                "id": tool_id,
                "name": tool_name,
                "input": args
            }]
        })

        messages.append({
            "role": "user",
            "content": [{
                "type": "tool_result",
                "tool_use_id": tool_id,
                "content": str(result)
            }]
        })

        break

    except (
        anthropic.APIError,
        ConnectionError,
        RuntimeError,
        json.JSONDecodeError
    ) as e:
        print(f"{attempt + 1}回目失敗:", e)

        if attempt == 2:
            raise

# 完成した履歴でClaudeに結果を返す
final = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    tools=tools,
    messages=messages
)

for block in final.content:
    if block.type == "text":
        print("Claude:", block.text)
