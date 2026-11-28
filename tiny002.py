import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system="あなたは親切なPython講師です。初心者向けに短く説明してください。",
    messages=[
        {"role": "user", "content": "Pythonとは？"}
    ]
)

print(response.content[0].text)