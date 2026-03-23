"""
Automated scheduler: generates new summaries on a recurring schedule.
Run this process and let it work while you sleep.
"""

import json
import random
import time
from pathlib import Path

import schedule

from .generator import load_all_summaries, render_markdown, save_summary, summary_exists
from .store import build_store
from .summarizer import generate_summary


def _load_books() -> list[dict]:
    books_path = Path("books.json")
    if not books_path.exists():
        return []
    with open(books_path, encoding="utf-8") as f:
        return json.load(f)


def _next_book(books: list[dict]) -> dict | None:
    """Return the next book that hasn't been summarized yet, in random order."""
    pending = [b for b in books if not summary_exists(b["title"])]
    if not pending:
        return None
    return random.choice(pending)


def generate_one() -> bool:
    """Generate a summary for one pending book. Returns True if successful."""
    books = _load_books()
    book = _next_book(books)

    if book is None:
        print("✅ All books in the catalog have been summarized!")
        return False

    print(f"\n📖 Starting job: '{book['title']}' by {book['author']}")
    try:
        summary = generate_summary(book)
        save_summary(summary)
        render_markdown(summary)

        # Rebuild store after every new summary
        all_summaries = load_all_summaries()
        build_store(all_summaries)

        print(f"✅ Done: '{book['title']}' — ready to sell at ${summary.get('price_usd', 7)}")
        return True
    except Exception as exc:
        print(f"❌ Failed to generate '{book['title']}': {exc}")
        return False


def run_scheduler(interval_hours: float = 8.0) -> None:
    """
    Start the automated scheduler.
    Generates one new summary every `interval_hours` hours (default: 3/day).
    """
    print(f"🚀 Scheduler started — generating 1 summary every {interval_hours}h")
    print("   Press Ctrl+C to stop.\n")

    # Generate one immediately on startup
    generate_one()

    # Schedule recurring generations
    schedule.every(interval_hours).hours.do(generate_one)

    while True:
        schedule.run_pending()
        time.sleep(60)
