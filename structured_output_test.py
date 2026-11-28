
import anthropic
import json

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            "content": "田中太郎さんは30歳で、東京都在住です。"
        }
    ],
    output_config={
        "format": {
            "type": "json_schema",
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"},
                    "address": {"type": "string"}
                },
                "required": ["name", "age", "address"],
                "additionalProperties": False
            }
        }
    }
)

# Claudeの最終回答を取得
text = next(
    block.text
    for block in response.content
    if block.type == "text"
)

# JSON文字列をPythonの辞書に変換
result = json.loads(text)

print(json.dumps(result, ensure_ascii=False, indent=2))
print("名前:", result["name"])
print("年齢:", result["age"])
