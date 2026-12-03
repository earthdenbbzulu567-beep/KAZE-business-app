"""
remove_dead_features.py — Hard deletes the Snippets and Reorder features.
Removes HTML templates, Python routes, database table creation, and navigation links.
"""
import ast, re, shutil, sys
from pathlib import Path
from datetime import datetime

APP = Path("app.py")
if not APP.exists():
    sys.exit("FAIL: app.py not found.")

text = APP.read_text(encoding="utf-8")
orig_text = text

# 1. Remove specific snippets table and constants
text = re.sub(r"    cur\.execute\('''\n        CREATE TABLE IF NOT EXISTS code_snippets.*?'''\)\n", "", text, flags=re.DOTALL)
text = re.sub(r"    cur\.execute\('CREATE INDEX IF NOT EXISTS idx_snippets_user.*?\)\n", "", text)
text = re.sub(r"SNIPPET_LANGS = \(.*?\)\n", "", text, flags=re.DOTALL)
text = re.sub(r"STARTER_SNIPPETS = \(.*?\)\n", "", text, flags=re.DOTALL)

# 2. Remove _bind_module line for snippets
text = text.replace("_bind_module('workspace', 'snippets', 'add_snippet', 'update_snippet', 'delete_snippet', 'snippet_starters')\n", "")

# 3. Remove the commented out decorator
text = text.replace("# DELETED FEATURE: @app.route('/snippets')\n", "")

# 4. Remove NAV_GROUPS entries for snippets and reorder
text = text.replace("        ('Snippets', 'snippets', 'code', 'workspace', ('snippets', 'add_snippet', 'update_snippet', 'delete_snippet')),\n", "")
text = text.replace("        ('Reorder', 'stock_reorder_optimizer', 'shopping-cart', 'stock', ('stock_reorder_optimizer',)),\n", "")
text = text.replace("        ('Reorder', 'reorder_low_stock', 'shopping-cart', 'stock', ('reorder_low_stock',)),\n", "")
text = text.replace("        ('Low stock count', 'low_stock_count', 'alert-circle', 'stock', ('low_stock_count',)),\n", "")


# 5. Use AST to safely remove the Python functions
FUNCS_TO_REMOVE = {
    'snippets', 'add_snippet', 'update_snippet', 'delete_snippet', 'snippet_starters',
    'reorder_low_stock', 'stock_reorder_optimizer'
}

lines = text.splitlines(keepends=True)
tree = ast.parse(text)
ranges = []

for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name in FUNCS_TO_REMOVE:
        start_line = node.lineno - 1
        if node.decorator_list:
            start_line = min(d.lineno for d in node.decorator_list) - 1
        
        # Include preceding comments
        while start_line > 0 and lines[start_line-1].strip().startswith(('#', '@')):
            start_line -= 1
            
        ranges.append((start_line, node.end_lineno))

# Sort and merge ranges
ranges.sort()
merged = []
for start, end in ranges:
    if not merged or merged[-1][1] < start:
        merged.append([start, end])
    else:
        merged[-1][1] = max(merged[-1][1], end)

# Delete backwards
for start, end in reversed(merged):
    del lines[start:end]

text = ''.join(lines)

# 6. Remove any remaining redirects to deleted features
text = text.replace("return redirect(url_for('snippets'))", "return redirect(url_for('dashboard'))")
text = text.replace("return redirect(url_for('stock_reorder_optimizer'), code=301)", "return redirect(url_for('stock'), code=301)")

# Write app.py
if text != orig_text:
    shutil.copy2(APP, APP.with_name(APP.name + f".bak.{datetime.now():%Y%m%d_%H%M%S}"))
    APP.write_text(text, encoding="utf-8")
    print("✅ Purged Snippets and Reorder from app.py")
else:
    print("⚠️ No changes needed in app.py (already clean).")

# 7. Delete the HTML templates
TEMPLATES_TO_DELETE = [
    "snippets.html",
    "stock_reorder.html",
    "reorder.html",
    "low_stock_count.html"
]

for t in TEMPLATES_TO_DELETE:
    p = Path("templates") / t
    if p.exists():
        p.unlink()
        print(f"🗑️ Deleted {p}")

# 8. Sweep all other templates to remove links to /snippets
for f in Path("templates").glob("*.html"):
    t_text = f.read_text(encoding="utf-8")
    if "url_for('snippets')" in t_text or "url_for('stock_reorder_optimizer')" in t_text or "url_for('reorder')" in t_text:
        t_text = t_text.replace("url_for('snippets')", "url_for('dashboard')")
        t_text = t_text.replace("url_for('stock_reorder_optimizer')", "url_for('stock')")
        t_text = t_text.replace("url_for('reorder')", "url_for('stock')")
        f.write_text(t_text, encoding="utf-8")
        print(f"🔗 Removed broken links from {f.name}")

print("\nDONE. Restart Flask (Ctrl+C, then python app.py) and hard-reload.")