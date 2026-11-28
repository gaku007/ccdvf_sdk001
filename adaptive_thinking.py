
import json
from anthropic import Anthropic

client = Anthropic()
model = "claude-sonnet-4-6"

# --- TOOL DEFINITIONS ---
tools = [
    {
        "name": "get_customer_data",
        "description": (
            "顧客IDから顧客情報を取得します。"
            "顧客情報を尋ねられたときに使用してください。"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"}
            },
            "required": ["id"]
        }
    }
]

# テスト用の顧客データ
customers = {
    "C001": {"name": "山田太郎", "address": "東京都"},
    "C002": {"name": "佐藤花子", "address": "神奈川県"}
}

def execute_tool(name, arguments):
    if name == "get_customer_data":
        return customers.get(
            arguments["id"],
            {"error": "顧客が見つかりません"}
        )
    raise ValueError(f"Unknown tool: {name}")


# --- AGENT LOOP ---
def run_agent(user_request, session_history):
    messages = session_history + [
        {"role": "user", "content": user_request}
    ]

    while True:
        with client.messages.stream(
            model=model,
            max_tokens=4096,
            tools=tools,
            messages=messages,
            thinking={"type": "adaptive"}
        ) as stream:
            response = stream.get_final_message()

        # thinkingも削除せず全ブロックを保持
        messages.append({
            "role": "assistant",
            "content": [
                b.model_dump(exclude_none=True)
                for b in response.content
            ]
        })

        if response.stop_reason == "end_turn":
            answer = "\n".join(
                b.text for b in response.content
                if b.type == "text"
            )
            return answer, messages

        if response.stop_reason != "tool_use":
            raise RuntimeError(response.stop_reason)

        results = []

        for block in response.content:
            if block.type == "tool_use":
                print("[TOOL]", block.name, block.input)

                try:
                    data = execute_tool(block.name, block.input)
                    result = {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(
                            data, ensure_ascii=False
                        )
                    }
                except Exception as e:
                    result = {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(e),
                        "is_error": True
                    }

                results.append(result)

        messages.append({
            "role": "user",
            "content": results
        })


# --- MAIN ---
if __name__ == "__main__":
    history = []

    while True:
        question = input("あなた> ")

        if question == "exit":
            break

        answer, history = run_agent(question, history)
        print("Claude>", answer)
