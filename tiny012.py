
import anthropic
import time

client = anthropic.Anthropic(max_retries=0)

for attempt in range(3):
    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=100,
            messages=[
                {"role": "user", "content": "こんにちは"}
            ]
        )

        print("Claude:", response.content[0].text)
        break

    except (
        anthropic.RateLimitError,
        anthropic.InternalServerError,
        anthropic.APIConnectionError
    ) as e:
        print(f"エラー発生: {type(e).__name__}")

        if attempt == 2:
            print("リトライ上限に到達")
            raise

        wait = 2 ** attempt
        print(f"{wait}秒後にリトライ")
        time.sleep(wait)
