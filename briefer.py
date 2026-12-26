import numpy as np
import os


def embed_findings(client, findings: list[str], embedding_model: str = "openai/text-embedding-3-small") -> np.ndarray:
    response = client.embeddings.generate(
        model=embedding_model,
        input=findings,
        encoding_format="float"
    )
    return np.array([item.embedding for item in response.data])


def semantic_search(client, query: str, embeddings: np.ndarray, documents: list[str], top_k: int = 3):
    query_embedding = np.array(client.embeddings.generate(
        model="openai/text-embedding-3-small",
        input=query,
        encoding_format="float"
    ).data[0].embedding)

    similarities = embeddings @ query_embedding

    indices = np.argsort(-similarities)[:top_k]

    return [
        {
            "document": documents[i],
            "score": float(similarities[i])
        }
        for i in indices
    ]

import requests
import json

def generate_text_response(client, prompt: str, embeddings: np.ndarray, documents: list[str], embedding_model: str = "openai/text-embedding-3-small") -> str:
    url = "https://openrouter.ai/api/v1/responses"

    semantic_results = semantic_search(client, prompt, embeddings, documents, top_k=3)
    context = "\n".join([result["document"] for result in semantic_results])

    headers = {
        "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "openai/gpt-4o",
        "input": f"Context:\n{context}\n\nQuestion:\n{prompt}",
        "stream": True
    }

    full_response = ""

    with requests.post(url, headers=headers, json=payload, stream=True) as r:
        r.raise_for_status()

        for line in r.iter_lines():
            if not line.startswith(b"data:"):
                continue

            data = line[5:].strip()

            if data == b"[DONE]":
                break

            event = json.loads(data)

            if event["type"] == "response.output_text.delta":
                content = event["delta"]
                full_response += content

            elif event["type"] in ("response.failed", "response.incomplete", "error"):
                raise RuntimeError(event)

    print()
    return full_response


if __name__ == "__main__":
    from openrouter import OpenRouter
    from dotenv import load_dotenv
    load_dotenv()
    client = OpenRouter(api_key=os.environ["OPENROUTER_API_KEY"])

    documents = [
        "Periscope is a research platform for managing and coordinating research agents.",
        "It allows agents to share findings and collaborate effectively.",
        "It is meant to be a better parser than traditional research management tools.",
        "It aims to improve research efficiency and collaboration among agents."
    ]

    embeddings = embed_findings(client, documents, embedding_model="openai/text-embedding-3-small")

    response = generate_text_response(client, "What is periscope? summarize in 1 sentence", embeddings, documents)

    # It also saved the full response after the streaming was complete
    print(response)
