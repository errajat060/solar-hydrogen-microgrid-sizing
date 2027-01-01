"""Makes the German, Italian and Punjabi versions of the reading page from the English one. Standard library only.

languages.json holds each English text with its translation. A # stands for a number: all numbers are taken
from the English page, so the languages can never show different results. The English page is the original.
The Punjabi page is for readers who are not engineers: it leaves out the table of inputs and the list of programs.
"""
import html
import json
import re
from pathlib import Path

SITE = "https://errajat060.github.io/"
WORDS = {
    "en": dict(name="English", nav="Language", listen="Listen", stop="Stop", source="Source", voice="en-GB", note=""),
    "de": dict(name="Deutsch", nav="Sprache", listen="Vorlesen", stop="Stopp", source="Quelle", voice="de-DE",
               note="Deutsche Fassung, mit Hilfe von KI übersetzt. Im Zweifel gilt die englische Seite."),
    "it": dict(name="Italiano", nav="Lingua", listen="Ascolta", stop="Ferma", source="Fonte", voice="it-IT",
               note="Versione italiana, tradotta con l'aiuto dell'IA. In caso di dubbio vale la pagina inglese."),
    "pa": dict(name="ਪੰਜਾਬੀ", nav="ਭਾਸ਼ਾ", listen="ਸੁਣੋ", stop="ਰੋਕੋ", source="ਸਰੋਤ", voice="pa-IN",
               note="ਪੰਜਾਬੀ ਲਿਖਤ AI ਦੀ ਮਦਦ ਨਾਲ ਬਣੀ ਆ। ਫ਼ਰਕ ਹੋਵੇ ਤਾਂ ਅੰਗਰੇਜ਼ੀ ਸਫ਼ਾ ਸਹੀ ਮੰਨਿਆ ਜਾਵੇ। ਅੰਕੜਿਆਂ ਦੇ ਸਰੋਤ ਅੰਗਰੇਜ਼ੀ ਸਫ਼ੇ ’ਤੇ ਨੇ।"),
}
# parts of the English page that the Punjabi page leaves out
LEFT_OUT = [r"<section><h2>Input values and where they come from</h2>.*?</section>", r"<h2>One question, many programs</h2>.*?</div>",
            r'<section class="methods".*?</section>', r'<div class="status-list".*?</div>', r'<a href="#methods">Methods</a>']
NUMBER = re.compile(r"(?<![\w#])-?\d+(?:[.,]\d+)*")
STYLE = """<style>.lang{display:flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:1160px;margin:0 auto 18px;font:600 16px/1.4 Arial,Helvetica,sans-serif}.lang a{display:flex;align-items:center;min-height:44px;padding:0 8px;color:#1f5fa8;text-decoration:none;border-radius:999px}.lang a:hover{background:#eef3fa}.lang a[aria-current]{color:#1d2733;box-shadow:inset 0 -3px #d9730d;border-radius:0}.lang button{margin:0 0 0 auto;min-height:44px;padding:8px 15px;border:1px solid #9db8d9;border-radius:999px;background:#fff;color:#174a85;font:inherit;cursor:pointer}[hidden]{display:none!important}.reading .dock{display:none!important}main .rd-now{background:#fff1cc!important;box-shadow:0 0 0 8px #fff1cc!important;color:#1d2733!important}.hero+.content,.lang.bar{box-sizing:border-box}.lang.bar{margin:0 auto;padding:8px 20px}@media(max-width:380px){.dock a{padding:0 8px!important;font-size:12.5px!important}}@media print{.lang,.rd-bar{display:none}}</style>"""
FONT = """<style>@font-face{font-family:Gurmukhi;src:url(/energy-modelling-projects/fonts/gurmukhi.woff2) format("woff2");font-display:swap;unicode-range:U+0964-0965,U+0A00-0A7F}body,button,input,.lang,.rd-bar button{font-family:Gurmukhi,Arial,Helvetica,sans-serif!important}body{line-height:1.75}h1,h2{line-height:1.4!important;letter-spacing:0!important}</style>"""
# The reader reads the page aloud with the voice of the device; nothing is sent to a server by this script.
READER = json.loads((Path(__file__).resolve().parent / "reader.json").read_text(encoding="utf-8"))

# copied text takes its source with it; short selections stay as they are
COPY = """<script>document.addEventListener('copy',e=>{const s=String(getSelection()).trim();if(s.length<40||!e.clipboardData)return;e.clipboardData.setData('text/plain',s+'\\n\\n@WORD: Rajat Kumar, "'+document.querySelector('h1').textContent.trim()+'", '+document.querySelector('link[rel=canonical]').href);e.preventDefault()})</script>"""


def key(text):
    """The text without its numbers: 'At 35 bar' becomes 'At # bar'."""
    return NUMBER.sub("#", " ".join(text.split()))


def local(number):
    """English number to German and Italian writing: 10,500.5 becomes 10.500,5. Punjabi writes numbers like English."""
    return number.translate(str.maketrans(",.", ".,"))


class Table:
    def __init__(self, words, code):
        self.words, self.at, self.missing = words, ("de", "it", "pa").index(code), set()
        self.local = str if code == "pa" else local

    def text(self, text):
        flat = " ".join(text.split())
        numbers = NUMBER.findall(flat)
        found = self.words.get(key(flat))
        if found is not None and len(found) <= self.at:
            found = found if found[0] == "=" else None
        if found is None:
            if re.search(r"[A-Za-z]{2}", re.sub(r"https?://\S+", "", flat)):
                self.missing.add(key(flat))
            return NUMBER.sub(lambda m: self.local(m[0]), text)
        out, count = found[min(self.at, len(found) - 1)], iter(numbers)
        out = re.sub(r"[#§]", lambda m: next(count) if m[0] == "§" else self.local(next(count)), key(flat) if out == "=" else out)
        if next(count, None) is not None:
            raise ValueError("a number is missing in the translation of: " + flat)
        return text[:len(text) - len(text.lstrip())] + out + text[len(text.rstrip()):]


def version(page, words, code):
    """One translated page, and the list of texts that have no translation."""
    t = Table(words, code)
    if code == "pa":
        for part in LEFT_OUT:
            page = re.sub(part, "", page, flags=re.S)

    def label(m):
        chart = re.fullmatch(r"(Chart(?: of your slider choice)?|3D chart of all slider combinations)(?:(: |\. )(.*?)(?:\. ([^.]+))?\.)?", m[2])
        if chart:
            name = {"Chart": ("Diagramm", "Grafico", "ਤਸਵੀਰ"), "Chart of your slider choice": ("Diagramm zu Ihrer Wahl", "Grafico della vostra scelta", "ਤੁਹਾਡੀ ਚੋਣ ਦੀ ਤਸਵੀਰ"),
                    "3D chart of all slider combinations": ("3D-Diagramm aller Kombinationen", "Grafico 3D di tutte le combinazioni", "ਸਾਰੇ ਨਤੀਜਿਆਂ ਦੀ 3D ਤਸਵੀਰ")}[chart[1]][t.at]
            return m[1] + name + (chart[2] or "") + ". ".join(t.text(q) for q in chart.groups()[2:] if q) + ("." if chart[2] else "") + m[3]
        return m[1] + t.text(m[2]) + m[3]

    def data(value):
        if isinstance(value, dict):
            return {k: v if k == "dash" else data(v) for k, v in value.items()}
        if isinstance(value, list):
            return [data(v) for v in value]
        return t.text(value) if isinstance(value, str) and not re.fullmatch(r"[-\d.,:]*", value) else value

    def script(m):
        code_text = m[2]
        if len(code_text) > 1_000_000:
            return m[0]
        if code_text.startswith("const S="):
            values, end = json.JSONDecoder().raw_decode(code_text[8:])
            code_text = "const S=" + json.dumps(data(values), separators=(",", ":"), ensure_ascii=False) + code_text[8 + end:]
        def quoted(q):
            name = q[2] if q[2] in words else key(q[2])
            new = (words[name] + ["="])[t.at] if name in words and "#" not in name else "="
            return q[0] if new == "=" else q[1] + new.replace("'", "’") + q[1]
        code_text = re.sub(r"""(['"])((?:(?!\1)[^\\\n])*)\1""", quoted, code_text)
        month = ("Jan Feb Mär Apr Mai Jun Jul Aug Sep Okt Nov Dez", "gen feb mar apr mag giu lug ago set ott nov dic", "ਜਨਵਰੀ ਫ਼ਰਵਰੀ ਮਾਰਚ ਅਪ੍ਰੈਲ ਮਈ ਜੂਨ ਜੁਲਾਈ ਅਗਸਤ ਸਤੰਬਰ ਅਕਤੂਬਰ ਨਵੰਬਰ ਦਸੰਬਰ")[t.at].split()
        code_text = re.sub(r'"(\d\d) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"',
                           lambda d: f'"{d[1]} {month["Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(d[2])]}"', code_text)
        hour = ("Grundfall: Stunde ", "Caso base: ora ", "ਆਮ ਦਿਨ: ਘੰਟਾ ")[t.at]
        code_text = code_text.replace("Baseline dispatch: hour ", hour)
        for old, new in () if code == "pa" else (("{height:400,", "{separators:',.',height:400,"), ("{height:520,", "{separators:',.',height:520,"), ("T.s[n].v[v]+", "String(T.s[n].v[v]).replace('.',',')+"),
                         ("toFixed(c.dec??2)", "toFixed(c.dec??2).replace('.',',')"), ("toFixed(2)", "toFixed(2).replace('.',',')"), ("textContent=r+", "textContent=String(r).replace('.',',')+")):
            code_text = code_text.replace(old, new)
        return m[1] + code_text + m[3]

    parts = re.split(r"(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)", page, flags=re.S)
    for i, part in enumerate(parts):
        if i % 2:
            parts[i] = re.sub(r"(<script\b[^>]*>)(.*?)(</script>)", script, part, flags=re.S)
            continue
        part = re.sub(r'((?:<meta name="description"|<meta property="og:(?:title|description)") content=")([^"]*)(")', label, part)
        part = re.sub(r'(\saria-label=")([^"]*)(")', label, part)
        parts[i] = re.sub(r">([^<>]+)<", lambda m: ">" + t.text(m[1]) + "<" if m[1].strip() else m[0], ">" + part + "<")[1:-1]
    return "".join(parts).replace('<html lang="en">', f'<html lang="{code}">'), t.missing


def record(page, code, repo, here):
    """What search engines and Google Scholar read. The date comes from CITATION.cff. No DOI is claimed, because none is registered."""
    place = Path(__file__).resolve().parent
    cff = next(p / "CITATION.cff" for p in (place, place.parent) if (p / "CITATION.cff").exists()).read_text(encoding="utf-8")
    date = re.search(r"^date-released: *\"?([\d-]+)", cff, re.M)[1]
    title, text, image = (html.unescape(re.search(p, page)[1]).strip() for p in (r"<h1[^>]*>([^<]*)", r'name="description" content="([^"]*)"', r'property="og:image" content="([^"]*)"'))
    me = {"@type": "Person", "name": "Rajat Kumar", "url": SITE + "energy-modelling-projects/", "affiliation": {"@type": "CollegeOrUniversity", "name": "BTU Cottbus-Senftenberg"}, "sameAs": ["https://orcid.org/0009-0009-8115-8099", "https://github.com/errajat060"]}
    code_url = "https://github.com/errajat060/" + repo
    data = {"@context": "https://schema.org", "@type": "Report", "name": title, "headline": title[:110], "description": text, "url": here, "image": image, "inLanguage": code, "datePublished": date, "author": me,
            "creativeWorkStatus": "Working paper, not peer reviewed", "isAccessibleForFree": True, "license": code_url + "/blob/HEAD/LICENSE", "isBasedOn": {"@type": "SoftwareSourceCode", "name": repo, "codeRepository": code_url}}
    tags = {"title": title, "author": "Kumar, Rajat", "author_institution": "BTU Cottbus-Senftenberg", "author_orcid": "0009-0009-8115-8099", "publication_date": date.replace("-", "/"), "language": code, "fulltext_html_url": here}
    return ('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
            + "".join(f'<meta name="citation_{k}" content="{html.escape(v, quote=True)}">' for k, v in tags.items()))


def finish(page, code, repo):
    """Adds the language links, the button that reads aloud and the addresses for search engines."""
    base, w = SITE + repo + "/", WORDS[code]
    here = base + ("" if code == "en" else code + "/")
    link = lambda c: ("./" if c == code else ("" if code == "en" else "../") + ("" if c == "en" else c + "/"))
    nav = "".join(f'<a href="{link(c) or "./"}" lang="{c}" hreflang="{c}"{" aria-current=page" if c == code else ""}>{q["name"]}</a>' for c, q in WORDS.items())
    wide = ' bar' if 'class="hero"' in page else ''
    nav = f'<nav class="lang{wide}" aria-label="{w["nav"]}">{nav}<button type="button" class="rd-say" id="rd-say" hidden><span>{w["listen"]}</span></button></nav>'
    others = "".join(f'<link rel="alternate" hreflang="{c}" href="{base}{"" if c == "en" else c + "/"}">' for c in WORDS) + f'<link rel="alternate" hreflang="x-default" href="{base}">'
    page = page.replace(f'rel="canonical" href="{base}"', f'rel="canonical" href="{here}"').replace(f'property="og:url" content="{base}"', f'property="og:url" content="{here}"')
    if code != "en":
        page = page.replace('src="plotly.min.js"', 'src="../plotly.min.js"')
        page = page.replace(f'href="{SITE}energy-modelling-projects/"', f'href="{SITE}energy-modelling-projects/{code}/"')
        page = page.replace("</main>", f'<p style="max-width:1160px;margin:14px auto;padding:0 {"20px" if wide else "0"}"><small>{w["note"]}</small></p></main>', 1)
    for old, new in (("</head>", others + STYLE + (FONT if code == "pa" else "") + record(page, code, repo, here) + "</head>"), ("<main>", "<main>" + nav), ("</body>", READER[code] + COPY.replace("@WORD", w["source"]) + "</body>")):
        if page.count(old) != 1:
            raise ValueError(f"expected {old} once")
        page = page.replace(old, new)
    return page


def pages(page, repo, words):
    """All languages. Fails when a text has no translation."""
    for title in ("Try it yourself", "Try your own plant"):  # other pages link to the live model
        page = page.replace(f"<h2>{title}</h2>", f'<h2 id="try">{title}</h2>')
    out = {"": finish(page, "en", repo)}
    for code in ("de", "it", "pa"):
        text, missing = version(page, words, code)
        if missing:
            raise ValueError(f"no {code} translation for: " + " | ".join(sorted(missing)))
        out[code] = finish(text, code, repo)
    return out


def write(page, repo, folder):
    """Writes index.html, de/index.html, it/index.html and pa/index.html into the folder."""
    words = json.loads((Path(__file__).resolve().parent / "languages.json").read_text(encoding="utf-8"))
    for code, text in pages(page, repo, words).items():
        target = Path(folder) / code
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(text, encoding="utf-8")
