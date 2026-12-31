"""Check the committed web edition and stage only reader-facing files for Pages."""
from pathlib import Path
import shutil
import subprocess
import sys
from search_metadata import polish

root = Path(__file__).resolve().parents[1]
out = root / "tmp" / "pages"
if out.exists():
    raise SystemExit("Use a clean build directory. tmp/pages already exists.")

subprocess.run([sys.executable, "-B", "scripts/check_webzine.py"], cwd=root, check=True)
paths = subprocess.check_output(
    ["git", "ls-files", "-z", "--", "assets", "issues", "statistics", "forecasts",
     "*.css", "*.js", "index.html", "404.html", "google*.html", "sitemap.xml", "robots.txt"],
    cwd=root,
).decode().strip("\0").split("\0")

for path in paths:
    src = root / path
    if src.name == "README.md":
        continue
    if src.is_symlink() or src.suffix.lower() == ".pdf" or src.stat().st_size > 25 * 1024**2:
        raise SystemExit(f"Check asset before deployment: {path}")
    target = out / path
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)

polish(out)

# Pages normally redirects .html URLs. Give Google's verifier a direct response
# at the exact filename it issued, using the same file as the extensionless URL.
verification = sorted(out.glob("google*.html"))
rules = [f"/{file.name} /{file.stem} 200" for file in verification]
# Serve the existing icon to crawlers and browsers probing the default URL.
if not (out / "assets/favicon.svg").is_file():
    raise FileNotFoundError("Missing site icon")
rules.append("/favicon.ico /assets/favicon.svg 200")

# Replace the two draft JavaScript redirects with permanent HTTP redirects.
for old, new in [('october-the-trail-so-far', 'october-in-brief'),
                 ('november-december', 'november-in-brief')]:
    base = 'issues/2026-q4/'
    if not (out/base/new/'index.html').is_file():
        raise ValueError(new)
    rules.append(f"/{base}{old}/ /{base}{new}/ 301")
(out / "_redirects").write_text("\n".join(rules)+"\n", encoding="utf-8")

print(f"Staged {len(list(out.rglob('*.html')))} HTML files in tmp/pages.")
