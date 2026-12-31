"""Check the committed web edition and stage only reader-facing files for Pages."""
from pathlib import Path
import shutil
import subprocess
import sys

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

# Pages normally redirects .html URLs. Give Google's verifier a direct response
# at the exact filename it issued, using the same file as the extensionless URL.
verification = sorted(out.glob("google*.html"))
if verification:
    (out / "_redirects").write_text(
        "".join(f"/{file.name} /{file.stem} 200\n" for file in verification),
        encoding="utf-8",
    )

print(f"Staged {len(list(out.rglob('*.html')))} HTML files in tmp/pages.")
