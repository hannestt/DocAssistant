import json
from openai import OpenAI

MODEL = "gpt-4o-mini"

EXTRACTION_PROMPT = """\
Extract entities and relationships from the following document chunk.

Return ONLY a JSON object with this exact structure:
{{
  "entities": [
    {{"name": "<entity name>", "type": "<Organization|Person|Location|Metric|Product|Concept>"}}
  ],
  "relationships": [
    {{"source": "<entity name>", "relation": "<RELATION_TYPE>", "target": "<entity name>"}}
  ]
}}

Rules:
- Only include entities explicitly mentioned in the text
- Relation types must be UPPER_SNAKE_CASE (e.g. OPERATES_IN, REPORTED_REVENUE, SIGNED_PARTNERSHIP)
- Both source and target of a relationship must appear in the entities list
- Return empty lists if nothing relevant is found
- Return only the JSON, no explanation

Document chunk:
{text}
"""


class EntityExtractor:
    """
    Uses OpenAI to extract entities and relationships from document chunks.

    Usage:
        extractor = EntityExtractor()
        extraction = extractor.extract(chunk)
        # extraction = { 'entities': [...], 'relationships': [...],
        #                'source': '...', 'chunk_index': 0 }
    """

    def __init__(self, model: str = MODEL) -> None:
        self.client = OpenAI()
        self.model = model

    def extract(self, chunk: dict) -> dict:
        """
        Extract entities and relationships from a single chunk.

        Args:
            chunk: A chunk dict with at least 'text', 'source', 'chunk_index'.

        Returns:
            {
                'entities': [{'name': str, 'type': str}],
                'relationships': [
                    {'source': str, 'relation': str, 'target': str}
                ],
                'source': str,
                'chunk_index': int,
            }
        """
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": EXTRACTION_PROMPT.format(text=chunk["text"]),
                }
            ],
        )

        raw = response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        extracted = json.loads(raw.strip())
        extracted["source"] = chunk["source"]
        extracted["chunk_index"] = chunk["chunk_index"]
        return extracted

    def extract_all(self, chunks: list[dict]) -> list[dict]:
        """
        Extract entities from a list of chunks.

        Args:
            chunks: List of chunk dicts from chunk_document().

        Returns:
            List of extraction dicts, one per chunk.
        """
        return [self.extract(chunk) for chunk in chunks]
