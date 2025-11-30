import json
import faiss
import numpy as np
from openai import OpenAI

class RAGPipeLine:
    def __init__(self, json_path: str, embedding_model: str = "text-embedding-3-small", llm_model: str = "gpt-4"):
        """
        json_path: đường dẫn file JSON chứa mảng {url, question, answer}
        embedding_model: model dùng để tạo vector embeddings
        llm_model: model dùng để sinh câu trả lời
        """
        self.json_path = json_path
        self.embedding_model = embedding_model
        self.llm_model = llm_model
        self.client = OpenAI()
        self.data = []           # chứa các item gốc
        self.vectors = []        # embedding vectors
        self.index = None        # FAISS index

    # ======================
    # Load JSON data
    # ======================
    def load_data(self):
        with open(self.json_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)
        print(f"Loaded {len(self.data)} items from {self.json_path}")

    # ======================
    # Build embeddings
    # ======================
    def build_embeddings(self):
        self.vectors = []
        for item in self.data:
            text_to_embed = f"Question: {item['question']}\nAnswer: {item['answer']}\nURL: {item['url']}"
            emb = self.client.embeddings.create(
                input=text_to_embed,
                model=self.embedding_model
            )
            vector = emb.data[0].embedding
            self.vectors.append(vector)
        self.vectors = np.array(self.vectors, dtype='float32')
        print(f"Created embeddings for {len(self.vectors)} items.")

    # ======================
    # Build FAISS index
    # ======================
    def build_index(self):
        dim = len(self.vectors[0])
        self.index = faiss.IndexFlatL2(dim)
        self.index.add(self.vectors)
        print(f"FAISS index built with {self.index.ntotal} vectors.")

    # ======================
    # Retrieve top k items
    # ======================
    def retrieve(self, query: str, k: int = 3):
        query_emb = self.client.embeddings.create(
            input=query,
            model=self.embedding_model
        ).data[0].embedding
        query_vec = np.array([query_emb], dtype='float32')
        D, I = self.index.search(query_vec, k)
        retrieved_items = [self.data[i] for i in I[0]]
        return retrieved_items

    # ======================
    # Generate answer using LLM
    # ======================
    def generate_answer(self, query: str, k: int = 3):
        retrieved = self.retrieve(query, k)
        context = ""
        for item in retrieved:
            context += f"Question: {item['question']}\nAnswer: {item['answer']}\nURL: {item['url']}\n\n"
        prompt = f"Use the following context to answer the question.\n\n{context}\nQuestion: {query}\nAnswer:"
        response = self.client.chat.completions.create(
            model=self.llm_model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

# ======================
# Example usage
# ======================
if __name__ == "__main__":
    rag = RAGPipeLine("data.json")
    rag.load_data()
    rag.build_embeddings()
    rag.build_index()

    query = "Thủ đô của Việt Nam là gì?"
    answer = rag.generate_answer(query)
    print("Answer:", answer)
