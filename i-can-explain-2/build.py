"""Build the KDP interior PDF: python build.py ART_DIR FONT_DIR OUT_PDF

6x9 trim with bleed, so each page is 6.125 x 9.25 in. Margins mirror for
front/back printing and every page carries its number on the outside edge.
"""
import base64
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
AUTHOR = "Brittany Godwin"
COLORS = ["#e4572e", "#2a9d5c", "#c1272d", "#2b6cb0", "#7b3fa0"]
IMG = {  # key in the manuscript -> page number of the art export
    "cover": 2, "p1": 3, "p2": 4, "p3": 5, "p4": 6, "p5": 7, "coatchain": 11, "eyes": 12, "den": 13, "tickle": 14,
    "sign": 15, "nail": 16, "chair": 17, "frostival": 18, "fort": 19, "garythird": 20, "googly": 21, "lucyspy": 22,
    "waffles": 23, "letter": 24, "firstsnow": 25, "festday": 26, "kafloof": 27, "abominable": 28, "lucytrapped": 29,
    "hammer": 30, "pulldoor": 31, "valve": 32, "shovel": 33, "sorry": 34, "oldphoto": 35, "bentnails": 36,
    "reopening": 45, "snowday": 46, "penny": 47, "m_jonathan": 1, "m_milo": 37, "m_theo": 38, "m_wren": 39,
    "m_brock": 40, "m_brisket": 41, "m_gary": 42, "m_lucy": 43, "m_thornbuckle": 44,
}
MAINS = [
    ("jonathan", "Jonathan Reyes", "Age 12. Not the new kid anymore. Still the one telling you all this.",
     "He has now owned the same cowboy boots for three whole months. The dog is getting impatient.",
     "Lists. Tacos. Thursdays.", "Doors. Saying the hard thing out loud.", "I can explain."),
    ("theo", "Theo Okafor", "Age 12. Inventor. Lives over the back fence.",
     "He once built a machine to match his socks. It quit.",
     "Bananas. Junk. Really big buttons.", "Splinters. Being told \"it's fine.\"", "Statistically, this is safe."),
    ("wren", "Wren", "Age 12. Built half the treehouse. The half that stays up.",
     "She can hammer a nail in two hits. She only needs the second one to make a point.",
     "Kickball. Hammers. Being right.", "Waiting. Crooked nails. Dumb signs.", "That's the worst plan I ever heard. I'm in."),
    ("brock", "Brock \"The Wall\" Dunleavy", "Age 13. Runs the Yard. Writes poems now. Deal with it.",
     "He is writing a very long poem about his hamster. Nobody knows how many parts there are. Brock doesn't, either.",
     "Barbecue. Waffles the hamster. Words that rhyme with Waffles.", "Crying in front of people. (He does it anyway.)", "Huh."),
    ("milo", "Milo", "Age 12. The new new kid. Mostly coat.",
     "He told the whole school he wrestled bears in Alaska. So far, the number of bears is zero.",
     "Granola bars. Dark places. Saying \"wow.\"", "Being asked about the bears.", "Wow."),
    ("lucy", "Lucy Reyes", "Age 6. Jonathan's sister. Knows everything. Now charges for it.",
     "She has a price list. Not telling a secret costs more than telling it.",
     "Facts. Capes. Quarters.", "Being told no without a reason.", "That one's fifty."),
    ("thornbuckle", "Principal Thornbuckle", "Age: Still nobody brave enough to ask.",
     "New things found in her hair: a candy cane, a whistle, and a mitten that isn't hers.",
     "Quiet halls. Loud megaphones.", "Snowballs. Running. Surprises.", "I RUN A TIGHT SHIP."),
    ("gary", "G.A.R.Y.", "Age: Three old laptops and one birthday card. Runs the treehouse.",
     "His list of ways to get hurt is now over 2,000 long. He had to add a whole new section for snow.",
     "Quiet. Lists. Being asked how he is.", "Loud noises. Arguing. Weather.", "I AM NOT NERVOUS. I AM AWARE."),
    ("brisket", "Brisket", "Age 5. A dog. Named after dinner.",
     "This book keeps count of everything he eats. Please do not leave this book near him.",
     "Shoes. Sausages. Evidence.", "Baths. Being asked to move.", "*Crunch.*"),
]


def inline(s):
    """Curly quotes first (while the text is plain), then **bold** and *italic*."""
    s = html.escape(s, quote=False).replace("...", "\u2026").replace("\u2014", "\u2060\u2014")
    s = re.sub(r'(^|[\s(\[])(\**)"', "\\1\\2\u201c", s).replace('"', "\u201d")
    s = re.sub(r"(^|[\s(\[\u201c])(\**)'(?=[\w*])", "\\1\\2\u2018", s).replace("'", "\u2019")
    s = re.sub(r"(?i)\u2018(em|cause|n)\b", "\u2019\\1", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def parse(text):
    """Return a list of (kind, value) blocks."""
    out = []
    for chunk in re.split(r"\n\s*\n|\n(?=[#!])|(?<=\n)(?=[#!])", text.replace("\r", "")):
        chunk = chunk.strip("\n")
        while chunk:
            line, _, rest = chunk.partition("\n")
            if line.startswith("#PART"):
                n, title, tag = [x.strip() for x in line[5:].split("|")]
                out.append(("part", (int(n), title, tag)))
            elif line.startswith("#EXTRA"):
                out.append(("extra", line[6:].strip()))
            elif line.startswith("# "):
                out.append(("chapter", line[2:].strip()))
            elif line.startswith("!"):
                kind, _, val = line[1:].partition(" ")
                out.append((kind, val.strip()))
            else:
                out.append(("p", chunk.strip()))
                break
            chunk = rest.strip("\n")
    return out


def burst(color):
    import math
    pts = []
    for i in range(44):
        a = math.tau * i / 44
        r = 1 if i % 2 else .8 + .05 * (i % 4 == 0)
        pts.append(f"{200 + 196 * r * math.cos(a):.0f},{60 + 57 * r * math.sin(a):.0f}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 120" preserveAspectRatio="none">'
           f'<polygon points="{" ".join(pts)}" fill="{color}" stroke="#111" stroke-width="3"/></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def block(kind, val, art):
    pic = lambda k: (Path(art) / f"{IMG[k]:04d}.jpg").resolve().as_uri()
    if kind == "p":
        return f"<p>{inline(val).replace(chr(10), '<br>')}</p>"
    if kind == "img":
        return f'<div class="pic"><img src="{pic(val)}" alt=""></div>'
    if kind == "note":
        title, _, body = val.partition("::")
        title = title.strip()
        head = f"<h4>{inline(title)}</h4>" if title != "." else ""
        return f'<div class="note"><div class="tape"></div>{head}<p>{inline(body.strip())}</p></div>'
    if kind == "list":
        title, _, body = val.partition("::")
        items = [i.strip() for i in body.split(" | ")]
        tag = "ul" if all(i.startswith("**") for i in items) else "ol"
        rows = "".join(f"<li>{inline(i)}</li>" for i in items)
        keep = " keep" if len(body) < 480 else ""
        return f'<div class="list{keep}"><h4>{inline(title.strip())}</h4><{tag}>{rows}</{tag}></div>'
    if kind == "big":
        size = "s1" if len(val) < 14 else "s2" if len(val) < 24 else "s3"
        return f'<div class="big {size}"><span>{inline(val)}</span></div>'
    if kind == "gary":
        return f'<div class="gary"><b>G.A.R.Y.</b><p>{inline(val)}</p></div>'
    if kind == "chat":
        rows = []
        for m in val.split(" | "):
            who, _, msg = m.partition(":")
            side = "me" if who.strip() == "Me" else "them"
            rows.append(f'<div class="msg {side}"><span>{inline(msg.strip())}</span></div>')
        return f'<div class="chat"><h4>MATEO</h4>{"".join(rows)}</div>'
    if kind == "count":
        return (f'<div class="count"><img src="{pic("m_brisket")}" alt=""><span>Things Brisket has eaten so far: '
                f"<b>{val}</b></span></div>")
    if kind == "poem":
        title, _, body = val.partition(" / ")
        verses = "".join(f"<p>{inline(v.strip()).replace(' / ', '<br>')}</p>" for v in body.split(" // "))
        return f'<div class="poem"><h4>{inline(title)}</h4>{verses}</div>'
    if kind == "draw":
        return f'<div class="draw"><h4>{inline(val)}</h4></div>'
    if kind == "fill":
        return "".join(f'<div class="fill">{inline(f.strip())}</div>' for f in val.split(" | "))
    if kind == "pagebreak":
        return '<div class="pb"></div>'
    raise ValueError(f"unknown block {kind!r}")


def load():
    d = HERE / "manuscript"
    story = []
    for f in ("part1", "part2", "part3", "part45"):
        story += parse((d / f"{f}.txt").read_text())
    return story, parse((d / "back.txt").read_text())


def document(story, back, art, tight=()):
    pic = lambda k: (Path(art) / f"{IMG[k]:04d}.jpg").resolve().as_uri()
    toc, body, n, part, bid = [], [], 0, 0, -1
    opened = False
    for kind, val in story + back:
        if kind in ("part", "chapter", "extra") and opened:
            body.append("</section>")
            opened = False
        if kind == "part":
            part, title, tag = val
            c = COLORS[part - 1]
            toc.append(f'<a class="tp" style="background:{c}" href="#part{part}"><span>Part {part}: {inline(title)}</span></a>')
            body.append(f'<section class="opener" id="part{part}" style="background-image:url({pic(f"p{part}")})">'
                        f'<div class="banner" style="border-color:{c}"><h1 style="color:{c}">PART {part}</h1>'
                        f"<h2>{inline(title)}</h2><p>{inline(tag)}</p></div><div class='pn'></div></section>")
        elif kind == "chapter":
            n += 1
            c = COLORS[part - 1]
            toc.append(f'<a class="tc" href="#ch{n}"><b style="color:{c}">{n}</b><span>{inline(val)}</span></a>')
            body.append(f'<section class="ch{" tight" if n in tight else ""}" id="ch{n}"><div class="chead"><div class="cnum" '
                        f'style="background:{c}">{n}</div><h2>{inline(val)}</h2></div>')
            opened = True
        elif kind == "extra":
            n_x = f"x{len(toc)}"
            if not any("Extra Stuff" in t for t in toc):
                toc.append(f'<a class="tp" style="background:#333" href="#{n_x}"><span>Extra Stuff in the Back</span></a>')
            toc.append(f'<a class="tc" href="#{n_x}"><b>★</b><span>{inline(val)}</span></a>')
            body.append(f'<section class="ch extra" id="{n_x}"><div class="chead"><h2>{inline(val)}</h2></div>')
            opened = True
        else:
            bid += 1
            body.append(re.sub(r"^<(\w+)", rf'<\1 id="b{bid}"', block(kind, val, art)))
    body.append("</section>")

    mains = "".join(
        f'<section class="main"><h2>{inline(name)}</h2><div class="who">{inline(who)}</div>'
        f'<img src="{pic("m_" + key)}" alt=""><div class="fact"><b>FUNNY FACT:</b> {inline(fact)}</div>'
        f'<div class="row"><b>Likes:</b> {inline(likes)}</div><div class="row"><b>Does not like:</b> {inline(nope)}</div>'
        f'<div class="row"><b>Says a lot:</b> {inline(says) if says.startswith("*") else "“" + inline(says) + "”"}</div></section>'
        for key, name, who, fact, likes, nope, says in MAINS)
    front = f"""
<section class="titlepage"><div class="t1">I CAN<br>EXPLAIN!</div>
<div class="t2">No Girls Allowed<br>One Dumb Sign, One Treehouse War,<br>and One Abominable Snow Machine</div>
<img src="{pic('sign')}" alt=""><div class="t3">Book 2</div><div class="t4">{AUTHOR}</div></section>
<section class="copy"><p><b>I Can Explain! No Girls Allowed: One Dumb Sign, One Treehouse War, and One Abominable Snow Machine</b></p>
<p>Copyright © 2026 {AUTHOR}. All rights reserved.</p>
<p>No part of this book may be copied, stored, or shared in any form without written permission from the author,
except for short quotes in a book review.</p>
<p>This is a work of fiction. The people, places, schools, and events come from the author's imagination or are used in a
made-up way. Any match to real people, living or dead, or to real places or events is by chance.</p>
<p>The inventions in this book are pretend. Please do not try to build, ride, or get swallowed by any of them.</p>
<p>No possums were harmed. Thirty-one nails were.</p>
<p>First edition</p></section>
<section class="toc"><h1>What's in Here</h1>{''.join(toc[:0])}<a class="tc" href="#mains"><b>★</b><span>Meet the Mains</span></a>{''.join(toc)}</section>
<div id="mains">{mains.replace('<section class="main">', '<section class="main first"><div class="mt">MEET THE MAINS</div>', 1)}</div>"""
    return front + "".join(body)


def css(fonts):
    f = Path(fonts).resolve()
    face = lambda fam, pkg, w=400, st="normal": (
        f"@font-face{{font-family:{fam};font-weight:{w};font-style:{st};"
        f"src:url({(f / pkg / 'files' / f'{pkg}-latin-{w}-{st}.woff2').as_uri()})}}")
    return "".join([
        face("Bangers", "bangers"), face("Hand", "patrick-hand"), face("GaryMono", "share-tech-mono"), face("Andika", "andika"),
        face("Andika", "andika", 700), face("Andika", "andika", 400, "italic"), face("Andika", "andika", 700, "italic"),
    ]) + (HERE / "book.css").read_text().replace("BURST", burst("#ffd23f"))


def render(story, back, art, fonts, tight=()):
    from weasyprint import CSS, HTML
    from weasyprint.text.fonts import FontConfiguration
    fc = FontConfiguration()
    page = f"<html lang='en'><head><title>I Can Explain! No Girls Allowed</title></head><body>{document(story, back, art, tight)}</body></html>"
    return HTML(string=page).render(stylesheets=[CSS(string=css(fonts), font_config=fc)], font_config=fc)


def bottom(box):
    """Lowest point (px) reached by text or pictures on a page."""
    kids = getattr(box, "children", ())
    if not kids or getattr(box, "element_tag", "") in ("img", "svg"):
        return box.position_y + (box.margin_height() if hasattr(box, "margin_height") else 0)
    return max(bottom(k) for k in kids)


def page_bottom(page):
    return max(bottom(c) for c in page._page_box.children if getattr(c, "element_tag", "") == "html")


def short_endings(doc):
    """Chapters whose last page is nearly empty; those get slightly closer lines to pull it back."""
    starts = {int(a[2:]): i for i, p in enumerate(doc.pages) for a in p.anchors if re.fullmatch(r"ch\d+", a)}
    stops = sorted({i for i, p in enumerate(doc.pages) for a in p.anchors if re.fullmatch(r"ch\d+|part\d|x\d+", a)})
    return {n for n, i in starts.items()
            if page_bottom(doc.pages[min(s for s in stops if s > i) - 1]) < 2.9 * 96}


def tidy(blocks, doc, moved):
    """Slide a picture that jumped to a new page past the next paragraph, so the page before it fills up."""
    index = [i for i, (k, _) in enumerate(blocks) if k not in ("part", "chapter", "extra")]
    chapter, seen = {}, set()
    for i, (k, _) in enumerate(blocks):
        chapter[i] = i if k in ("part", "chapter", "extra") else chapter.get(i - 1)
    swaps = []
    for prev, page in zip(doc.pages, doc.pages[1:]):
        marks = sorted((xy[1], int(a[1:])) for a, xy in page.anchors.items() if re.fullmatch(r"b\d+", a))
        if not marks:
            continue
        i = index[marks[0][1]]
        gap = (9.25 - .92) * 96 - page_bottom(prev)
        if (marks[0][0] < .8 * 96 + 30 and blocks[i][0] == "img" and gap > 80 and i + 1 < len(blocks)
                and blocks[i + 1][0] == "p" and moved.get(blocks[i], 0) < 5 and chapter[i] not in seen):
            seen.add(chapter[i])
            moved[blocks[i]] = moved.get(blocks[i], 0) + 1
            swaps.append(i)
    for i in swaps:
        blocks[i], blocks[i + 1] = blocks[i + 1], blocks[i]
    return len(swaps)


if __name__ == "__main__":
    art, fonts, out = sys.argv[1:4]
    story, back = load()
    blocks, cut, moved = story + back, len(story), {}
    draw = lambda: render(blocks[:cut], blocks[cut:], art, fonts, tight)
    tight = set()
    for _ in range(30):
        doc = draw()
        if tidy(blocks, doc, moved):
            continue
        more = short_endings(doc) - tight
        if not more:
            break
        tight |= more
    print("pictures moved:", sum(moved.values()), "| tightened chapters:", sorted(tight))
    if len(doc.pages) % 2:  # printed front and back, so the count must be even
        blocks += [("pagebreak", ""), ("draw", "DOODLE PAGE (GO NUTS)")]
        doc = draw()
    print("pages:", len(doc.pages))
    doc.write_pdf(out)
