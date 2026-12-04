"""Daily revision log: pick today's problem and record it in the repo.

Runs in GitHub Actions (see .github/workflows/daily.yml) once a day.
Reuses the wallpaper's own picker, then:
  - rewrites the "Today's revision" block in README.md
  - appends a line to docs/revision-log.md
No wallpaper is rendered here; that still happens on the desktop.
"""
import re
import sys
from datetime import date

import wallpaper

README = wallpaper.HERE / "README.md"
LOG = wallpaper.HERE / "docs" / "revision-log.md"
START_MARK = "<!-- TODAY:START -->"
END_MARK = "<!-- TODAY:END -->"


def main():
    picked = wallpaper.pick_revision()
    if not picked:
        print("No revision card available.")
        return 1
    card, _, total, footer, _ = picked
    today = date.today().isoformat()
    slug = wallpaper.normalize(card["title"])
    repo_url = f"https://github.com/{wallpaper.GITHUB_REPO}"

    lines = [
        START_MARK,
        f"### Today's revision ({today})",
        "",
        f"**{card['title']}**, {card['category']}",
        "",
    ]
    if card.get("signal"):
        lines.append(f"- **When you see:** {card['signal']}")
    lines.append(f"- **Approach:** {card['body']}")
    if card.get("complexity"):
        lines.append(f"- **Complexity:** {card['complexity']}")
    lines += [
        "",
        f"<sub>{footer.lower()} · picked from {total} carded problems in "
        f"[{wallpaper.GITHUB_REPO}]({repo_url}) · "
        f"[full history](docs/revision-log.md)</sub>",
        END_MARK,
    ]
    block = "\n".join(lines)

    readme = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START_MARK) + r".*?" + re.escape(END_MARK), re.S)
    if pattern.search(readme):
        readme = pattern.sub(lambda _: block, readme)
    else:  # first run: insert after the opening image
        head, sep, rest = readme.partition("\n\n")
        readme = head + sep + block + "\n\n" + rest
    README.write_text(readme, encoding="utf-8")

    LOG.parent.mkdir(exist_ok=True)
    if not LOG.exists():
        LOG.write_text("# Revision log\n\nOne problem a day, picked by "
                       "[daily.py](../daily.py).\n\n| Date | Problem | Category |\n"
                       "|---|---|---|\n", encoding="utf-8")
    log = LOG.read_text(encoding="utf-8")
    if f"| {today} |" not in log:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"| {today} | {card['title']} | {card['category']} |\n")

    print(f"Today's revision: {card['title']} ({slug})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
