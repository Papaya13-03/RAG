import json
from openai import OpenAI

client = OpenAI()

with open("backend/results/QnAs.json", "r", encoding="utf-8") as f:
    data = json.load(f)

embeddings = []
for item in data:
    text_to_embed = f"Question: {item['question']}\nAnswer: {item['answer']}\nURL: {item['url']}"
    emb = client.embeddings.create(
        input=text_to_embed,
        model="text-embedding-3-small"
    )
    vector = emb.data[0].embedding
    embeddings.append({
        "vector": vector,
        "metadata": item
    })

print("Tạo xong embeddings cho tất cả items!")
