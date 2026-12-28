"""Build the wraparound KDP cover: python cover.py ART_DIR FONT_DIR INTERIOR_PDF OUT_PDF"""
import math
import subprocess
import sys
from pathlib import Path

from build import AUTHOR, IMG, css, inline

BLEED, W, H = .125, 6, 9
PER_PAGE = .002252  # inches per page, KDP standard color on white paper


def spine(pages):
    return pages * PER_PAGE


def outlined(text, size, fill, width, top, r=5):
    """Comic lettering: black copies in a ring behind one colored copy."""
    ring = [(r * math.cos(math.tau * i / 24), r * math.sin(math.tau * i / 24)) for i in range(24)] + [(r + 3, r + 4), (r, r + 6)]
    layer = lambda x, y, c: (f'<div style="position:absolute;left:{x:.2f}pt;top:{y:.2f}pt;width:{width}in;text-align:center;'
                             f'font:{size}pt/1 Bangers;color:{c}">{text}</div>')
    return (f'<div style="position:absolute;left:0;top:{top}in;width:{width}in">'
            + "".join(layer(x, y, "#111") for x, y in ring) + layer(0, 0, fill) + "</div>")


def build(art, fonts, pages, out):
    from weasyprint import CSS, HTML
    from weasyprint.text.fonts import FontConfiguration
    pic = lambda k: (Path(art) / f"{IMG[k]:04d}.jpg").resolve().as_uri()
    sp, fw = spine(pages), W + BLEED
    total, height = 2 * fw + sp, H + 2 * BLEED
    style = f"""@page {{ size: {total}in {height}in; margin: 0 }} body {{ margin: 0 }}
    div {{ box-sizing: border-box }} .a {{ position: absolute }}
    .front {{ left: {fw + sp}in; top: 0; width: {fw}in; height: {height}in; background: url({pic('cover')}) center / cover; overflow: hidden }}
    .spine {{ left: {fw}in; top: 0; width: {sp}in; height: {height}in; background: #e4572e; overflow: hidden }}
    .back {{ left: 0; top: 0; width: {fw}in; height: {height}in; background: #17456e; color: #fff }}
    .sub {{ left: .6in; right: .725in; bottom: .95in; background: #ffd23f; border: 3.5pt solid #111; border-radius: .12in; text-align: center;
      font: 19.5pt/1.12 Bangers; color: #111; padding: .08in .1in }}
    .auth {{ left: 0; width: {W}in; bottom: .48in; text-align: center }}
    .auth span {{ font: 19pt/1 Bangers; background: #111; color: #fff; padding: .05in .2in; border-radius: .1in }}
    .badge {{ right: .5in; top: 6.15in; width: .95in; height: .95in; border-radius: 50%; background: #c1272d; border: 3pt solid #111; color: #fff;
      font: 17pt/1 Bangers; text-align: center; padding-top: .24in; transform: rotate(9deg) }}
    .st {{ transform: rotate(90deg); transform-origin: 0 0; left: {sp / 2 + .155}in; top: .6in; width: 8in; height: .31in; line-height: .31in;
      font: 19pt/.31in Bangers; color: #fff; white-space: nowrap }}
    .st span {{ float: right; font-size: 14pt }}
    .hook {{ font: 31pt/1.05 Bangers; color: #ffd23f; left: .65in; top: .65in; width: 4.95in }}
    .blurb {{ font: 13.2pt/1.42 Andika; left: .65in; top: 1.75in; width: 4.95in }} .blurb p {{ margin: 0 0 .1in }}
    .pal {{ height: 1.55in; width: 1.55in; border: 3pt solid #111; border-radius: .1in; background: #fff }}
    .tag {{ font: 14pt/1.2 Hand; color: #ffd23f; left: .65in; top: 7.95in; width: 2.5in }}"""
    blurb = ["Jonathan Reyes just moved from Austin, Texas, to Possum Creek, North Carolina. It's his first day of school. The dog ate his "
             "sneakers. All he has left are cowboy boots.",
             "So when the biggest kid on the playground asks about the boots, Jonathan panics. He says he's a **champion bull rider.**",
             "He has been on a pony. Once. He screamed.",
             "Now the whole school wants to see him ride, and he has three weeks, two new friends, one top-secret treehouse, and a robot bull "
             "made out of a washing machine.",
             "What could go wrong? *(There's a list.)*"]
    page = f"""<html lang="en"><head><title>I Can Explain! Cover</title></head><body>
    <div class="a back"><div class="a hook">I only told ONE lie.<br>It got a little big.</div>
      <div class="a blurb">{''.join(f'<p>{inline(p)}</p>' for p in blurb)}</div>
      <img class="a pal" style="left:.65in;top:6.1in" src="{pic('m_brisket')}"><img class="a pal" style="left:2.35in;top:6.1in" src="{pic('m_gary')}">
      <img class="a pal" style="left:4.05in;top:6.1in" src="{pic('m_lucy')}">
      <div class="a tag">Full-color comic pictures!<br>For kids 11 to 13 who have ever said something dumb.</div></div>
    <div class="a spine"><div class="a st"><span>{AUTHOR}</span>I CAN EXPLAIN!</div></div>
    <div class="a front">{outlined("I CAN EXPLAIN!", 74, "#ffffff", W, .36)}
      <div class="a badge">BOOK<br>ONE</div>
      <div class="a sub">One New Kid, One Giant Lie,<br>and One Runaway Robot Bull</div><div class="a auth"><span>{AUTHOR}</span></div></div>
    </body></html>"""
    fc = FontConfiguration()
    faces = "".join(p + "}" for p in css(fonts).split("}") if p.startswith("@font-face"))
    HTML(string=page).write_pdf(out, stylesheets=[CSS(string=faces + style, font_config=fc)], font_config=fc)
    print(f"cover {total:.3f} x {height} in, spine {sp:.3f} in for {pages} pages")


if __name__ == "__main__":
    info = subprocess.run(["pdfinfo", sys.argv[3]], capture_output=True, text=True, check=True).stdout
    build(sys.argv[1], sys.argv[2], int(info.split("Pages:")[1].split()[0]), sys.argv[4])
