"""Generate the all-time Wakapi language card used in the profile README."""

import base64
import json
import os
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

STATS_URL = (
    "https://webapi.tom-mendy.com/api/compat/wakatime/v1/users/current/stats/all_time"
)
OUTPUT = Path("profile/wakapi.svg")
LANGUAGE_LIMIT = 8


def duration(seconds):
    hours, minutes = divmod(int(seconds) // 60, 60)
    if not hours and not minutes:
        return "<1m"
    return f"{hours:,}h {minutes:02d}m" if hours else f"{minutes}m"


def main():
    key = os.environ["WAKAPI_READ_ONLY_KEY"].strip()
    token = base64.b64encode(key.encode()).decode()
    request = Request(STATS_URL, headers={"Authorization": f"Basic {token}"})
    with urlopen(request, timeout=40) as response:
        stats = json.load(response)["data"]

    if stats["range"] != "all_time" or not stats["languages"]:
        raise SystemExit("Expected all-time Wakapi language statistics")

    languages = sorted(
        ((item["name"], item["total_seconds"]) for item in stats["languages"]),
        key=lambda item: (-item[1], item[0]),
    )
    entries = languages[:LANGUAGE_LIMIT]
    if len(languages) > LANGUAGE_LIMIT:
        entries.append(("Other languages", sum(seconds for _, seconds in languages[LANGUAGE_LIMIT:])))

    height = 85 + ((len(entries) + 1) // 2) * 25
    rows = []
    for index, (name, seconds) in enumerate(entries):
        x = 24 + (index % 2) * 230
        y = 91 + (index // 2) * 25
        label = name if len(name) <= 22 else name[:21] + "…"
        rows.append(
            f'  <g><title>{escape(name)}</title>'
            f'<text x="{x}" y="{y}">{escape(label)}</text>'
            f'<text class="duration" x="{x + 204}" y="{y}">{escape(duration(seconds))}</text></g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="{height}" viewBox="0 0 500 {height}" role="img" aria-labelledby="title">
  <title id="title">Wakapi coding time by language, all time</title>
  <style>
    svg {{ color: #24292f; }}
    text {{ fill: currentColor; font: 13px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
    .heading {{ font-size: 17px; font-weight: 600; }}
    .subtitle, .duration {{ opacity: .8; }}
    .duration {{ text-anchor: end; font-variant-numeric: tabular-nums; }}
    @media (prefers-color-scheme: dark) {{ svg {{ color: #e6edf3; }} }}
  </style>
  <rect x="1" y="1" width="498" height="{height - 2}" rx="6" fill="none" stroke="currentColor" stroke-opacity=".22"/>
  <text class="heading" x="24" y="31">Wakapi · All-time coding activity</text>
  <text class="subtitle" x="24" y="55">{escape(duration(stats["total_seconds"]))} total</text>
{chr(10).join(rows)}
</svg>
"""
    OUTPUT.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
