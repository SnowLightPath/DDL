"""What each page holds for a phone, from phone/: the rules, the script that makes the screens and, for the guide and the
ideas page, their figures as the phone shows them.

The screens read what they say from the page itself, so nothing is written twice but the figures: a wide drawing cannot
be read on a narrow screen, so phone/figures.json says each one again as tabs, lists and flows. A figure there is
{"page", "n": its place among the page's figures, "tabs", "foot": the caption, "left_out": the words of the drawing the
phone does without, each with its reason}, and every text is a pair, Japanese and English. `gaps` names each word of a
drawing that the phone's figure neither says nor leaves out, so a drawing cannot change alone.
"""
import html
import json
import pathlib
import re

PARTS = pathlib.Path(__file__).resolve().parent / "phone"
FIGURES = "tools/pages/phone/figures.json"
READER = "reader.js"
SCREENS = {"index": "workflow.js", "benchmark": "bench.js", "guide": READER, "philosophy": READER}
# Drawn by the reader itself from the page's own data: the map of the research and the paths of the ideas.
OWN = {("philosophy", 1), ("philosophy", 26)}
FIGURE = re.compile(r'<figure class="fig.*?</figure>', re.S)
DRAWING = re.compile(r'<svg[^>]*\blang="(ja|en)"[^>]*>(.*?)</svg>', re.S)
WORDS = re.compile(r"<text[^>]*>(.*?)</text>", re.S)


def name_of(path):
    return path.rpartition("/")[2].removesuffix(".html")


def read(name):
    return (PARTS / name).read_text(encoding="utf-8")


def figures(page):
    return [figure for figure in json.loads(read("figures.json")) if figure["page"] == page]


def blocks(path):
    """{block of the page: its content} for the page at `path`."""
    page = name_of(path)
    found = {"dd-phone": "\n" + read("workflow.css") + read("kit.css"),
             "dd-phone-script": "\n" + read("kit.js") + read(SCREENS[page])}
    if SCREENS[page] == READER:
        shown = [{key: value for key, value in figure.items() if key != "left_out"} for figure in figures(page)]
        found["dd-phone-figures"] = json.dumps(shown, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return found


def squash(words):
    return re.sub(r"[\s　|/·・:：→←↑↓]+", "", words).lower()


def said(part, place):
    """Every text of a figure in one language, by its place in the pair."""
    if isinstance(part, list) and len(part) == 2 and all(isinstance(text, str) for text in part):
        yield part[place]
    elif isinstance(part, list):
        for inner in part:
            yield from said(inner, place)
    elif isinstance(part, dict):
        for key, inner in part.items():
            if key not in ("left_out", "page", "as", "who"):
                yield from said(inner, place)


def gaps(path, text):
    """One line for each figure of the page the phone cannot show whole."""
    page, found = name_of(path), []
    if SCREENS[page] != READER:
        return found
    drawn = {figure["n"]: figure for figure in figures(page)}
    drawings = FIGURE.findall(text)
    for place, drawing in enumerate(drawings, 1):
        figure = drawn.pop(place, None)
        if figure is None:
            if (page, place) not in OWN:
                found.append(f"{FIGURES}: {page} figure {place} is missing")
            continue
        left = squash(" ".join(figure.get("left_out", [])))
        for lang, inner in DRAWING.findall(drawing):
            have = squash("".join(said(figure, ("ja", "en").index(lang))))
            for words in WORDS.findall(inner):
                words = html.unescape(re.sub(r"<[^>]+>", "", words)).strip()
                if squash(words) not in have and squash(words) not in left:
                    found.append(f"{FIGURES}: {page} figure {place} does not say {words!r} ({lang}), which the drawing does")
    return found + [f"{FIGURES}: {page} has no figure {place}" for place in drawn]
