"""Standalone HTML reporter (self-contained, inline CSS — no assets needed)."""

from __future__ import annotations

import html
from datetime import UTC
from datetime import datetime

from django_pytest.analysis.models import Report
from django_pytest.analysis.models import Severity


# Text and background pairs keep a contrast of 4.5:1 or more in both themes; printing uses the light one.
_STYLE = """
:root { color-scheme: light dark; --bg: #ffffff; --fg: #1a1d23; --muted: #5b6270; --soft: #3f4754; --line: #d5d9e0;
        --high: #b42318; --medium: #8a4b08; --low: #1d5fb8; --info: #5b6270; --ok: #1a7f37; --pill-fg: #ffffff; }
@media screen and (prefers-color-scheme: dark) {
  :root { --bg: #0f1115; --fg: #e6e6e6; --muted: #8a8f98; --soft: #b6c2cf; --line: #262a31;
          --high: #f2555a; --medium: #f5a623; --low: #5a9ded; --info: #8a8f98; --ok: #3fb950; --pill-fg: #0f1115; }
}
body { font-family: ui-monospace, "SF Mono", Menlo, monospace; margin: 0; padding: clamp(1rem, 4vw, 2rem);
       background: var(--bg); color: var(--fg); }
h1 { font-size: 1.3rem; margin: 0 0 .25rem; overflow-wrap: anywhere; }
.sub { color: var(--muted); margin-bottom: 1.5rem; font-size: .85rem; }
.summary { display: flex; gap: .5rem; flex-wrap: wrap; margin-bottom: 1.5rem; }
.pill { padding: .25rem .7rem; border-radius: 999px; font-size: .8rem; font-weight: 600; color: var(--pill-fg);
        background: var(--sev); print-color-adjust: exact; }
.scroll { overflow-x: auto; }
.scroll:focus-visible { outline: 2px solid var(--low); outline-offset: 2px; }
table { width: 100%; border-collapse: collapse; font-size: .85rem; }
caption { text-align: left; color: var(--muted); padding: 0 .6rem .5rem; }
th { text-align: left; color: var(--muted); font-weight: 600; padding: .5rem .6rem;
     border-bottom: 1px solid var(--line); }
td { padding: .6rem; border-bottom: 1px solid var(--line); vertical-align: top; }
td:last-child { overflow-wrap: anywhere; min-width: 12rem; }
.sev { font-weight: 700; white-space: nowrap; color: var(--sev); }
.high { --sev: var(--high); } .medium { --sev: var(--medium); }
.low { --sev: var(--low); } .info { --sev: var(--info); }
.loc { color: var(--muted); font-size: .78rem; }
.suggestion { color: var(--soft); }
.empty { color: var(--ok); padding: 2rem 0; }
"""


def _pill(severity: Severity, count: int) -> str:
    return f'<span class="pill {severity.label}">{count} {severity.label}</span>'


def render_html(report: Report, *, title: str = "django-pytest · test analysis") -> str:
    counts = report.counts()
    generated = datetime.now(tz=UTC).strftime("%Y-%m-%d %H:%M UTC")

    pills = "".join(_pill(sev, counts[sev]) for sev in reversed(Severity) if counts[sev])
    summary = pills or '<span class="loc">no findings</span>'

    if not report.findings:
        body = '<p class="empty">Nothing to flag. Tests look healthy.</p>'
    else:
        rows = []
        for f in report.by_severity():
            loc = f'<div class="loc">{html.escape(f.location)}</div>' if f.location else ""
            test = f'<div class="loc">{html.escape(f.test_id)}</div>' if f.test_id else ""
            suggestion = f'<div class="suggestion">→ {html.escape(f.suggestion)}</div>' if f.suggestion else ""
            rows.append(
                f"<tr>"
                f'<td class="sev {f.severity.label}">{f.severity.label.upper()}</td>'
                f"<td>{html.escape(f.check_id)}</td>"
                f"<td>{html.escape(f.message)}{loc}{test}{suggestion}</td>"
                f"</tr>"
            )
        body = (
            '<div class="scroll" role="region" aria-label="Findings" tabindex="0">'
            f"<table><caption>Most severe first ({len(rows)})</caption>"
            "<thead><tr>"
            '<th scope="col">Severity</th><th scope="col">Check</th><th scope="col">Finding</th></tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div>"
        )

    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>{html.escape(title)}</title><style>{_STYLE}</style></head><body><main>"
        f"<h1>{html.escape(title)}</h1>"
        f'<div class="sub">Generated {generated}</div>'
        f'<div class="summary">{summary}</div>'
        f"{body}</main></body></html>"
    )
