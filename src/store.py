"""
Static storefront generator.
Builds a beautiful HTML catalog from generated summaries.
"""

from datetime import datetime
from pathlib import Path
from typing import Any


STORE_DIR = Path("store")

STORE_CSS = """
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         background: #f8f9fa; color: #212529; line-height: 1.6; }
  .hero { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
          color: white; padding: 80px 20px; text-align: center; }
  .hero h1 { font-size: 3em; font-weight: 800; margin-bottom: 16px; }
  .hero p  { font-size: 1.3em; opacity: 0.85; max-width: 600px; margin: 0 auto 32px; }
  .badge { display: inline-block; background: #e94560; color: white;
           padding: 8px 20px; border-radius: 50px; font-size: 0.9em; font-weight: 600; }
  .filters { display: flex; flex-wrap: wrap; gap: 12px; justify-content: center;
             padding: 32px 20px 16px; max-width: 1200px; margin: 0 auto; }
  .filter-btn { background: white; border: 2px solid #dee2e6; color: #495057;
                padding: 8px 20px; border-radius: 50px; cursor: pointer; font-size: 0.9em;
                transition: all 0.2s; }
  .filter-btn:hover, .filter-btn.active { background: #1a1a2e; border-color: #1a1a2e; color: white; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
          gap: 24px; padding: 24px 20px 60px; max-width: 1200px; margin: 0 auto; }
  .card { background: white; border-radius: 16px; overflow: hidden;
          box-shadow: 0 2px 12px rgba(0,0,0,0.08); transition: transform 0.2s, box-shadow 0.2s; }
  .card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.15); }
  .card-header { padding: 24px 24px 16px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
  .card-header h3 { color: white; font-size: 1.2em; font-weight: 700; margin-bottom: 4px; }
  .card-header .author { color: rgba(255,255,255,0.8); font-size: 0.9em; }
  .card-body { padding: 20px 24px; }
  .tagline { font-style: italic; color: #6c757d; font-size: 0.95em; margin-bottom: 16px; }
  .meta { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }
  .tag { background: #f0f0f0; color: #495057; padding: 4px 12px;
         border-radius: 50px; font-size: 0.8em; font-weight: 500; }
  .rating { color: #f4a423; font-weight: 700; }
  .insights-preview { margin: 16px 0; }
  .insights-preview h4 { font-size: 0.85em; text-transform: uppercase; letter-spacing: 0.5px;
                          color: #6c757d; margin-bottom: 8px; }
  .insight-item { font-size: 0.9em; padding: 4px 0; color: #495057;
                  border-left: 3px solid #667eea; padding-left: 10px; margin-bottom: 6px; }
  .card-footer { padding: 16px 24px; border-top: 1px solid #f0f0f0;
                 display: flex; align-items: center; justify-content: space-between; }
  .price { font-size: 1.5em; font-weight: 800; color: #1a1a2e; }
  .buy-btn { background: #e94560; color: white; border: none; padding: 10px 24px;
             border-radius: 50px; font-size: 0.95em; font-weight: 700; cursor: pointer;
             transition: background 0.2s; text-decoration: none; }
  .buy-btn:hover { background: #c73652; }
  .stats { background: white; padding: 40px 20px; text-align: center;
           border-bottom: 1px solid #dee2e6; }
  .stats-grid { display: flex; justify-content: center; gap: 60px; flex-wrap: wrap; }
  .stat-item h3 { font-size: 2.5em; font-weight: 800; color: #1a1a2e; }
  .stat-item p { color: #6c757d; font-size: 0.9em; }
  footer { text-align: center; padding: 40px 20px; color: #6c757d;
           background: #1a1a2e; color: rgba(255,255,255,0.5); font-size: 0.9em; }
"""

CARD_COLORS = [
    "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
    "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
    "linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)",
    "linear-gradient(135deg, #fa709a 0%, #fee140 100%)",
    "linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%)",
    "linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)",
    "linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%)",
]


def _card_color(index: int) -> str:
    return CARD_COLORS[index % len(CARD_COLORS)]


def _render_card(summary: dict[str, Any], index: int) -> str:
    insights_html = ""
    for ins in summary.get("key_insights", [])[:3]:
        insights_html += f'<div class="insight-item">{ins["title"]}</div>'

    stars = "★" * summary.get("rating", 8) + "☆" * (10 - summary.get("rating", 8))
    price = summary.get("price_usd", 7)
    read_time = summary.get("read_time_minutes", 10)
    color = _card_color(index)

    return f"""
    <div class="card" data-category="{summary.get('category','').lower()}">
      <div class="card-header" style="background: {color}">
        <h3>{summary['title']}</h3>
        <div class="author">by {summary['author']}</div>
      </div>
      <div class="card-body">
        <p class="tagline">{summary.get('tagline','')}</p>
        <div class="meta">
          <span class="tag">{summary.get('category','')}</span>
          <span class="tag rating">{stars[:summary.get('rating',8)]} {summary.get('rating',8)}/10</span>
          <span class="tag">⏱ {read_time} min read</span>
        </div>
        <div class="insights-preview">
          <h4>Key Insights Include:</h4>
          {insights_html}
        </div>
      </div>
      <div class="card-footer">
        <span class="price">${price}</span>
        <a href="summaries/markdown/{summary.get('slug','')}.md"
           class="buy-btn" target="_blank">Read Preview</a>
      </div>
    </div>"""


def build_store(summaries: list[dict[str, Any]]) -> Path:
    """Generate the static HTML storefront."""
    STORE_DIR.mkdir(parents=True, exist_ok=True)

    categories = sorted({s.get("category", "Other") for s in summaries})
    total_insights = sum(len(s.get("key_insights", [])) for s in summaries)
    total_actions = sum(len(s.get("action_items", [])) for s in summaries)

    filter_btns = '<button class="filter-btn active" onclick="filterCards(\'all\')">All Books</button>'
    for cat in categories:
        filter_btns += f'<button class="filter-btn" onclick="filterCards(\'{cat.lower()}\')">{cat}</button>'

    cards_html = "\n".join(_render_card(s, i) for i, s in enumerate(summaries))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>BookSummarized — Premium Book Summaries</title>
  <style>{STORE_CSS}</style>
</head>
<body>

<section class="hero">
  <h1>📚 BookSummarized</h1>
  <p>Get the key ideas from the world's best books in 10 minutes or less.
     Each summary gives you insights, quotes, and actions you can use today.</p>
  <span class="badge">✨ {len(summaries)} Summaries Available</span>
</section>

<section class="stats">
  <div class="stats-grid">
    <div class="stat-item"><h3>{len(summaries)}</h3><p>Books Summarized</p></div>
    <div class="stat-item"><h3>{total_insights}</h3><p>Key Insights</p></div>
    <div class="stat-item"><h3>{total_actions}</h3><p>Action Items</p></div>
    <div class="stat-item"><h3>10 min</h3><p>Average Read Time</p></div>
  </div>
</section>

<div class="filters">{filter_btns}</div>

<div class="grid" id="book-grid">
  {cards_html}
</div>

<footer>
  <p>BookSummarized · Premium Book Summaries · Updated {datetime.now().strftime('%B %Y')}</p>
</footer>

<script>
function filterCards(category) {{
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  event.target.classList.add('active');
  document.querySelectorAll('.card').forEach(card => {{
    if (category === 'all' || card.dataset.category === category) {{
      card.style.display = '';
    }} else {{
      card.style.display = 'none';
    }}
  }});
}}
</script>

</body>
</html>"""

    index_path = STORE_DIR / "index.html"
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"  Store built  → {index_path}")
    return index_path
