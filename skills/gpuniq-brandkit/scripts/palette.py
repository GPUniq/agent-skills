"""Make a local HTML palette, contrast report and CSS tokens from three colors."""
import argparse
from html import escape
from pathlib import Path
import re


def color(value):
    if not re.fullmatch(r"#[a-fA-F0-9]{6}", value):
        raise ValueError("Expected a six-digit hex color including #")
    return value.upper()


def luminance(value):
    channels = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return sum(c * weight for c, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + 0.05) / (lo + 0.05)


def build(out, name, paper, ink, accent):
    colors = {"paper": color(paper), "ink": color(ink), "accent": color(accent)}
    colors["on-accent"] = max(("#FFFFFF", "#000000"), key=lambda c: contrast(c, accent))
    css = ":root {\n" + "".join(f"  --{key}: {value};\n" for key, value in colors.items()) + "}\n"
    rows = []
    for fg, bg in (("ink", "paper"), ("accent", "paper"), ("on-accent", "accent")):
        ratio = contrast(colors[fg], colors[bg])
        verdict = "Pass" if ratio >= 4.5 else "Review"
        rows.append(f'<section><div style="background:{colors[bg]};color:{colors[fg]}">Aa</div>'
                    f'<h2>{fg} on {bg}</h2><code>{colors[fg]} / {colors[bg]}</code>'
                    f'<p>{ratio:.3f}:1 · {verdict}</p></section>')
    title = escape(name)
    html = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — palette</title><link rel="stylesheet" href="tokens.css">
<style>
body{{margin:6vw auto;padding:0 6vw;max-width:72rem;font:1rem/1.5 system-ui;color:#19232b}}
h1{{font-size:clamp(2rem,7vw,5rem);letter-spacing:-.05em;overflow-wrap:anywhere;margin:0}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1.5rem}}
div{{padding:2rem;font-size:4rem;font-weight:650;border-radius:1rem;border:1px solid #ddd}}
h2{{font-size:1.2rem;margin-bottom:0}}
</style>
<body><h1>{title}</h1><p>Color pairs · AA contrast check for normal text on solid backgrounds (4.5:1).</p>
<main>{''.join(rows)}</main><p>Use the role names in <a href="tokens.css">tokens.css</a>.</p></body></html>
"""
    out.mkdir()
    for filename, data in (("tokens.css", css), ("index.html", html)):
        with (out / filename).open("x", encoding="utf-8") as handle:
            handle.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="New directory for the palette")
    parser.add_argument("--name", required=True)
    for role in ("paper", "ink", "accent"):
        parser.add_argument("--" + role, type=color, required=True)
    try:
        build(**vars(parser.parse_args()))
    except (OSError, ValueError) as error:
        parser.error(str(error))
