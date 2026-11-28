
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    stream=True,
    messages=[
        {
            "role": "user",
            "content": "Pythonの特徴を3つ説明して"
        }
    ]
)

# ストリーミングイベントを受信
for event in response:
    if event.type == "content_block_delta":
        if event.delta.type == "text_delta":
            print(event.delta.text, end="", flush=True)

print()
