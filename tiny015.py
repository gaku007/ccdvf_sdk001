
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=300,
    stream=True,
    messages=[
        {"role": "user", "content": "Pythonとは？"}
    ]
)

for event in response:

    # ① イベントの種類を表示
    print("イベント:", event.type)

    # ② 生成された文章
    if event.type == "content_block_delta":
        if event.delta.type == "text_delta":
            print("  文章:", event.delta.text)

    # ③ 回答の停止理由
    elif event.type == "message_delta":
        print("  停止理由:", event.delta.stop_reason)

    # ④ 終了
    elif event.type == "message_stop":
        print("ストリーミング終了")
