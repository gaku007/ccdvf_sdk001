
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

# Claude API呼び出し
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system=system,
    messages=[
        {"role": "user", "content": "Pythonとは？"}
    ]
)

# 停止理由を確認
print("停止理由:", response.stop_reason)

if response.stop_reason == "end_turn":
    print("Claude:", response.content[0].text)

elif response.stop_reason == "tool_use":
    print("Claudeがツールを要求しました")

elif response.stop_reason == "max_tokens":
    print("出力トークンの上限に達しました")
