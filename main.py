#!/usr/bin/env python3
"""
BookSummarized — Automated Book Summary Business
================================================
Generates professional, sellable book summaries using Claude while you sleep.

COMMANDS:
  generate   — Generate one summary (pick random unprocessed book)
  generate-all — Generate summaries for ALL books in the catalog
  store      — Rebuild the HTML storefront from existing summaries
  schedule   — Start the automated scheduler (runs 24/7)
  status     — Show current progress

MONETIZATION:
  1. Upload store/index.html + summaries/ to any web host (Netlify, GitHub Pages)
  2. Add Gumroad/Payhip buy buttons to each card
  3. Set up scheduled runs on a VPS or GitHub Actions to keep generating content
  4. Promote via Twitter, Reddit r/productivity, newsletters

SETUP:
  pip install -r requirements.txt
  cp .env.example .env
  # Add your ANTHROPIC_API_KEY to .env
  python main.py generate
"""

import json
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

load_dotenv()


@click.group()
def cli():
    """📚 BookSummarized — Passive income through AI-powered book summaries."""
    pass


@cli.command()
def generate():
    """Generate one summary for the next unprocessed book."""
    from src.scheduler import generate_one
    success = generate_one()
    sys.exit(0 if success else 1)


@cli.command("generate-all")
@click.option("--skip-existing", is_flag=True, default=True, show_default=True,
              help="Skip books that already have summaries.")
def generate_all(skip_existing: bool):
    """Generate summaries for ALL books in the catalog."""
    from src.generator import summary_exists
    from src.scheduler import generate_one, _load_books

    books = _load_books()
    if skip_existing:
        pending = [b for b in books if not summary_exists(b["title"])]
    else:
        pending = books

    if not pending:
        click.echo("✅ All books already summarized!")
        return

    click.echo(f"📚 Generating {len(pending)} summaries...")
    for book in pending:
        click.echo(f"\n→ {book['title']}")
        generate_one()

    click.echo("\n🎉 All done! Check store/index.html for your storefront.")


@cli.command()
def store():
    """Rebuild the HTML storefront from existing summaries."""
    from src.generator import load_all_summaries
    from src.store import build_store

    summaries = load_all_summaries()
    if not summaries:
        click.echo("⚠️  No summaries found. Run `python main.py generate` first.")
        return

    build_store(summaries)
    click.echo(f"✅ Store rebuilt with {len(summaries)} summaries → store/index.html")


@cli.command()
@click.option("--interval", default=8.0, show_default=True,
              help="Hours between each summary generation.")
def schedule(interval: float):
    """Start the 24/7 automated scheduler (generates summaries continuously)."""
    from src.scheduler import run_scheduler
    run_scheduler(interval_hours=interval)


@cli.command()
def status():
    """Show current business status: summaries generated, catalog coverage, revenue potential."""
    from src.generator import load_all_summaries, SUMMARIES_DIR

    books_path = Path("books.json")
    total_books = 0
    if books_path.exists():
        with open(books_path) as f:
            total_books = len(json.load(f))

    summaries = load_all_summaries()

    total_revenue = sum(s.get("price_usd", 7) for s in summaries)
    avg_price = total_revenue / len(summaries) if summaries else 0
    categories = {}
    for s in summaries:
        cat = s.get("category", "Other")
        categories[cat] = categories.get(cat, 0) + 1

    click.echo("\n" + "="*50)
    click.echo("📊  BookSummarized — Business Status")
    click.echo("="*50)
    click.echo(f"  Catalog size:      {total_books} books")
    click.echo(f"  Summaries done:    {len(summaries)} / {total_books}")
    click.echo(f"  Remaining:         {total_books - len(summaries)}")
    click.echo(f"  Avg price/summary: ${avg_price:.2f}")
    click.echo(f"  Catalog value:     ${total_revenue:.2f} (if all sold once)")
    click.echo("")
    click.echo("  By category:")
    for cat, count in sorted(categories.items()):
        click.echo(f"    {cat:<20} {count} summaries")
    click.echo("")
    if summaries:
        click.echo("  💰 Revenue scenarios (monthly):")
        click.echo(f"     10 sales/month   → ${total_revenue * 10 / len(summaries) * len(summaries):.0f}")
        click.echo(f"     50 sales/month   → ${total_revenue * 50 / len(summaries) * len(summaries):.0f}")
        click.echo(f"    100 sales/month   → ${total_revenue:.0f}+")
        click.echo("")
        click.echo("  📁 Files:")
        click.echo(f"     Summaries dir:   summaries/")
        click.echo(f"     Storefront:      store/index.html")
        click.echo(f"     Markdown files:  summaries/markdown/")
    click.echo("="*50 + "\n")


if __name__ == "__main__":
    cli()
