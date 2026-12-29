from openai import OpenAI
from app.core.database import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

EMBEDDING_MODEL = "text-embedding-3-small"

def generate_embedding(text: str) -> list[float]:
    """Generate a vector embedding for a single text chunk."""
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )
    return response.data[0].embedding

def generate_embeddings(
        texts : list[str],
        batch_size: int = 100,
) -> list[list[float]]:
        """Generate embeddings for multiple text chunks in batches."""
        if batch_size <=0:
              raise ValueError("batch_size must be grater than zero")
        if not texts:
              return[]

        all_embeddings = []

        for start in range(0, len(texts), batch_size):
              batch = texts[start:start+batch_size]

              response = client.embeddings.create(
                    model= EMBEDDING_MODEL,
                    input=batch,
              )
              # Preserve the original order of input texts.
              batch_embeddings = [None]*len(batch)

              for item in response.data:
                    batch_embeddings[item.index] = item.embedding
              all_embeddings.extend(batch_embeddings)
        return all_embeddings