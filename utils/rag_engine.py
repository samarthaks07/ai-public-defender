import os
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from glob import glob
from groq import Groq
from rank_bm25 import BM25Okapi
from dotenv import load_dotenv

load_dotenv()

class LegalRAG:
    def __init__(self, docs_folder="legal_docs"):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.chunks = self._load_and_chunk(docs_folder)
        self.index = self._build_index()
        self.bm25 = self._build_bm25()
    
    def _load_and_chunk(self, folder):
        files = glob(f"{folder}/*.txt")
        chunks = []
        for f in files:
            with open(f, "r", encoding="utf-8") as file:
                text = file.read()
                paragraphs = text.split("\n\n")
                for p in paragraphs:
                    if len(p.strip()) > 50:
                        chunks.append(p.strip())
        return chunks
    
    def _build_index(self):
        embeddings = self.model.encode(self.chunks)
        dim = embeddings.shape[1]
        index = faiss.IndexFlatL2(dim)
        index.add(np.array(embeddings).astype('float32'))
        return index
    
    def _build_bm25(self):
        tokenized = [chunk.split() for chunk in self.chunks]
        return BM25Okapi(tokenized)
    
    def _retrieve_hybrid(self, query, top_k=3):
        q_emb = self.model.encode([query])
        distances, faiss_idx = self.index.search(q_emb.astype('float32'), top_k*2)
        faiss_scores = 1/(1+distances[0])
        tok_q = query.split()
        bm25_scores = self.bm25.get_scores(tok_q)
        bm25_idx = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:top_k*2]
        bm25_norm = [bm25_scores[i]/max(bm25_scores) for i in bm25_idx] if max(bm25_scores)>0 else [0]*len(bm25_idx)
        combined = {}
        for i, idx in enumerate(faiss_idx[0][:top_k*2]):
            combined[idx] = combined.get(idx, 0) + 0.5 * faiss_scores[i]
        for i, idx in enumerate(bm25_idx):
            combined[idx] = combined.get(idx, 0) + 0.5 * bm25_norm[i]
        sorted_idx = sorted(combined.keys(), key=lambda i: combined[i], reverse=True)[:top_k]
        return [self.chunks[i] for i in sorted_idx]
    
    def ask(self, query):
        sources = self._retrieve_hybrid(query)
        context = "\n\n".join(sources)
        prompt = f"""You are a legal assistant for Indian citizens. Answer using ONLY the excerpts below.
If not in excerpts, say: "I don't have enough information. Call 15100."

EXCERPTS:
{context}

QUESTION: {query}

ANSWER (plain English, step by step):
"""
        try:
            resp = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=600
            )
            answer = resp.choices[0].message.content
        except:
            answer = "⚠️ Error. Please check your Groq API key."
        return {"answer": answer, "sources": sources}