
import anthropic

client = anthropic.Anthropic()

system = [
    {
        "type": "text",
        "text": "あなたは親切なPython講師です。",
        "cache_control": {"type": "ephemeral"}
    }
]

# トークン消費を表示する関数
def show_usage(response):
    usage = response.usage

    print("入力トークン:", usage.input_tokens)
    print("出力トークン:", usage.output_tokens)
    print("キャッシュ作成:", usage.cache_creation_input_tokens)
    print("キャッシュ読取:", usage.cache_read_input_tokens)

    total = (
        usage.input_tokens
        + usage.output_tokens
        + (usage.cache_creation_input_tokens or 0)
        + (usage.cache_read_input_tokens or 0)
    )
    print("合計トークン:", total)


# 1回目
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system=system,
    messages=[
        {"role": "user", "content": "Pythonとは？"}
    ]
)

print("1回目:", response.content[0].text)
show_usage(response)


# 2回目
response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=100,
    system=system,
    messages=[
        {"role": "user", "content": "Javaとは？"}
    ]
)

print("\n2回目:", response.content[0].text)
show_usage(response)
