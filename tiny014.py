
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

    if event.type == "message_start":
        print("\n【message_start】")
        print(event.message.model_dump_json(indent=2))

    elif event.type == "content_block_delta":
        if event.delta.type == "text_delta":
            print(event.delta.text, end="", flush=True)

    elif event.type == "message_stop":
        print("\n【message_stop：終了】")
