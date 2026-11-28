
import anthropic
import json

client = anthropic.Anthropic()

messages = [
    {"role": "user", "content": "私の名前は太郎です"}
]

# ① 1回目のAPI呼び出し
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    messages=messages
)

print("1回目:", response.content[0].text)

# ② 会話履歴を追加
messages.append({
    "role": "assistant",
    "content": response.content[0].text
})

messages.append({
    "role": "user",
    "content": "私の名前は何ですか？"
})

#print("messages:", messages)
print("messages:",json.dumps(messages, indent=2, ensure_ascii=False))

# ③ 2回目のAPI呼び出し
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    messages=messages
)

print("2回目:", response.content[0].text)
