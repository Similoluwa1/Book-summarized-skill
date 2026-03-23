"""
Claude-powered book summarizer.
Generates professional, sellable book summaries using Claude Opus 4.6.
"""

import json
import re
from typing import Any
import anthropic


SUMMARY_PROMPT = """You are a world-class book summarizer who creates comprehensive, insightful, and
highly readable book summaries that people genuinely want to buy. Your summaries distill the most
valuable wisdom from books into actionable content.

Create a complete, professional book summary for "{title}" by {author}.

Return your response as a JSON object with EXACTLY this structure (no markdown, pure JSON):
{{
  "title": "{title}",
  "author": "{author}",
  "category": "{category}",
  "tagline": "A compelling one-sentence hook that makes people want to read this summary",
  "executive_summary": "3 rich paragraphs (separated by \\n\\n) that capture the book's core thesis, main argument, and why it matters. Be specific, insightful, and engaging.",
  "key_insights": [
    {{
      "number": 1,
      "title": "Insight title",
      "explanation": "2-3 sentence explanation of this insight with specific examples from the book"
    }}
  ],
  "memorable_quotes": [
    {{
      "quote": "Exact or paraphrased quote from the book",
      "context": "1-2 sentences explaining why this quote is significant"
    }}
  ],
  "action_items": [
    {{
      "number": 1,
      "action": "Specific, concrete action the reader can take today based on the book's lessons",
      "why": "Brief explanation of why this action matters"
    }}
  ],
  "who_should_read": "2-3 sentences describing who will benefit most from this book",
  "similar_books": ["Book 1 by Author", "Book 2 by Author", "Book 3 by Author"],
  "rating": 9,
  "read_time_minutes": 12,
  "price_usd": 7
}}

Requirements:
- key_insights: exactly 10 items
- memorable_quotes: exactly 5 items
- action_items: exactly 10 items
- similar_books: exactly 3 items
- rating: integer from 1-10
- read_time_minutes: estimated minutes to read this summary (8-15)
- price_usd: suggested selling price (5-15)

Be specific, insightful, and write content that is genuinely worth paying for."""


def generate_summary(book: dict[str, Any]) -> dict[str, Any]:
    """Generate a comprehensive book summary using Claude."""
    client = anthropic.Anthropic()

    print(f"  Generating summary for: {book['title']} by {book['author']}")

    prompt = SUMMARY_PROMPT.format(
        title=book["title"],
        author=book["author"],
        category=book["category"],
    )

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=8000,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    raw_text = ""
    for block in response.content:
        if block.type == "text":
            raw_text = block.text
            break

    # Strip markdown code fences if present
    raw_text = raw_text.strip()
    if raw_text.startswith("```"):
        raw_text = re.sub(r"^```(?:json)?\n?", "", raw_text)
        raw_text = re.sub(r"\n?```$", "", raw_text)

    try:
        summary = json.loads(raw_text)
    except json.JSONDecodeError:
        # Try to extract JSON object from the text
        match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if match:
            summary = json.loads(match.group())
        else:
            raise ValueError(f"Could not parse JSON from response for {book['title']}")

    # Merge in original book metadata as fallback
    summary.setdefault("description", book.get("description", ""))

    return summary
