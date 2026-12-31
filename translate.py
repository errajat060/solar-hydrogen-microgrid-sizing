"""Makes the German and Italian versions of the reading page from the English one. Standard library only.

languages.json holds each English text with its translation. A # stands for a number: all numbers are taken
from the English page, so the three languages can never show different results. The English page is the original.
"""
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
}
NUMBER = re.compile(r"(?<![\w#])-?\d+(?:[.,]\d+)*")
STYLE = """<style>.lang{display:flex;flex-wrap:wrap;align-items:center;gap:4px;max-width:1160px;margin:0 auto 18px;font:600 16px/1.4 Arial,Helvetica,sans-serif}.lang a{display:flex;align-items:center;min-height:44px;padding:0 8px;color:#1f5fa8;text-decoration:none;border-radius:999px}.lang a:hover{background:#eef3fa}.lang a[aria-current]{color:#1d2733;box-shadow:inset 0 -3px #d9730d;border-radius:0}.lang button{margin:0 0 0 auto;min-height:44px;padding:8px 15px;border:1px solid #9db8d9;border-radius:999px;background:#fff;color:#174a85;font:inherit;cursor:pointer}.lang button[hidden]{display:none}.hero+.content,.lang.bar{box-sizing:border-box}.lang.bar{margin:0 auto;padding:8px 20px}@media(max-width:380px){.dock a{padding:0 8px!important;font-size:12.5px!important}}@media print{.lang{display:none}}</style>"""
# reads the page aloud with the voice of the device; nothing is sent to a server by this script
SPEAK = """<script>(()=>{const b=document.getElementById('say'),s=window.speechSynthesis;if(!b||!s||!window.SpeechSynthesisUtterance)return;b.hidden=false;let on=0;const end=()=>{on=0;b.textContent=b.dataset.a;b.setAttribute('aria-pressed','false')};
b.onclick=()=>{s.cancel();if(on)return end();on=1;b.textContent=b.dataset.b;b.setAttribute('aria-pressed','true');const L=[...document.querySelectorAll('main h1,main h2,main h3,main p,main summary')].filter(e=>!e.closest('nav')&&!(e.tagName==='P'&&e.querySelectorAll('a').length>2)).map(e=>e.textContent.trim()).filter(Boolean),v=s.getVoices().find(v=>v.lang.replace('_','-').startsWith(b.dataset.l.slice(0,2)));let k=0;(function next(){if(!on)return;if(k>=L.length)return end();const u=new SpeechSynthesisUtterance(L[k++]);u.lang=b.dataset.l;if(v)u.voice=v;u.onend=next;u.onerror=end;s.speak(u)})()};addEventListener('pagehide',()=>s.cancel())})()</script>"""

# copied text takes its source with it; short selections stay as they are
COPY = """<script>document.addEventListener('copy',e=>{const s=String(getSelection()).trim();if(s.length<40||!e.clipboardData)return;e.clipboardData.setData('text/plain',s+'\\n\\n@WORD: Rajat Kumar, "'+document.querySelector('h1').textContent.trim()+'", '+document.querySelector('link[rel=canonical]').href);e.preventDefault()})</script>"""


def key(text):
    """The text without its numbers: 'At 35 bar' becomes 'At # bar'."""
    return NUMBER.sub("#", " ".join(text.split()))


def local(number):
    """English number to German and Italian writing: 10,500.5 becomes 10.500,5."""
    return number.translate(str.maketrans(",.", ".,"))


class Table:
    def __init__(self, words, code):
        self.words, self.at, self.missing = words, ("de", "it").index(code), set()

    def text(self, text):
        flat = " ".join(text.split())
        numbers = NUMBER.findall(flat)
        found = self.words.get(key(flat))
        if found is None:
            if re.search(r"[A-Za-z]{2}", re.sub(r"https?://\S+", "", flat)):
                self.missing.add(key(flat))
            return NUMBER.sub(lambda m: local(m[0]), text)
        out, count = found[self.at], iter(numbers)
        out = re.sub(r"[#§]", lambda m: next(count) if m[0] == "§" else local(next(count)), key(flat) if out == "=" else out)
        if next(count, None) is not None:
            raise ValueError("a number is missing in the translation of: " + flat)
        return text[:len(text) - len(text.lstrip())] + out + text[len(text.rstrip()):]


def version(page, words, code):
    """One translated page, and the list of texts that have no translation."""
    t = Table(words, code)

    def label(m):
        chart = re.fullmatch(r"(Chart(?: of your slider choice)?|3D chart of all slider combinations)(?:(: |\. )(.*?)(?:\. ([^.]+))?\.)?", m[2])
        if chart:
            name = {"Chart": ("Diagramm", "Grafico"), "Chart of your slider choice": ("Diagramm zu Ihrer Wahl", "Grafico della vostra scelta"),
                    "3D chart of all slider combinations": ("3D-Diagramm aller Kombinationen", "Grafico 3D di tutte le combinazioni")}[chart[1]][t.at]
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
            return q[1] + words[name][t.at].replace("'", "’") + q[1] if name in words and "#" not in name and words[name][t.at] != "=" else q[0]
        code_text = re.sub(r"""(['"])((?:(?!\1)[^\\\n])*)\1""", quoted, code_text)
        month = ("Jan Feb Mär Apr Mai Jun Jul Aug Sep Okt Nov Dez", "gen feb mar apr mag giu lug ago set ott nov dic")[t.at].split()
        code_text = re.sub(r'"(\d\d) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"',
                           lambda d: f'"{d[1]} {month["Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(d[2])]}"', code_text)
        hour = ("Grundfall: Stunde ", "Caso base: ora ")[t.at]
        code_text = code_text.replace("Baseline dispatch: hour ", hour)
        for old, new in (("{height:400,", "{separators:',.',height:400,"), ("{height:520,", "{separators:',.',height:520,"), ("T.s[n].v[v]+", "String(T.s[n].v[v]).replace('.',',')+"),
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


def finish(page, code, repo):
    """Adds the language links, the button that reads aloud and the addresses for search engines."""
    base, w = SITE + repo + "/", WORDS[code]
    here = base + ("" if code == "en" else code + "/")
    link = lambda c: ("./" if c == code else ("" if code == "en" else "../") + ("" if c == "en" else c + "/"))
    nav = "".join(f'<a href="{link(c) or "./"}" lang="{c}" hreflang="{c}"{" aria-current=page" if c == code else ""}>{q["name"]}</a>' for c, q in WORDS.items())
    wide = ' bar' if 'class="hero"' in page else ''
    nav = f'<nav class="lang{wide}" aria-label="{w["nav"]}">{nav}<button type="button" id="say" hidden aria-pressed="false" data-l="{w["voice"]}" data-a="{w["listen"]}" data-b="{w["stop"]}">{w["listen"]}</button></nav>'
    others = "".join(f'<link rel="alternate" hreflang="{c}" href="{base}{"" if c == "en" else c + "/"}">' for c in WORDS) + f'<link rel="alternate" hreflang="x-default" href="{base}">'
    page = page.replace(f'rel="canonical" href="{base}"', f'rel="canonical" href="{here}"').replace(f'property="og:url" content="{base}"', f'property="og:url" content="{here}"')
    if code != "en":
        page = page.replace('src="plotly.min.js"', 'src="../plotly.min.js"')
        page = page.replace(f'href="{SITE}energy-modelling-projects/"', f'href="{SITE}energy-modelling-projects/{code}/"')
        page = page.replace("</main>", f'<p style="max-width:1160px;margin:14px auto;padding:0 {"20px" if wide else "0"}"><small>{w["note"]}</small></p></main>', 1)
    for old, new in (("</head>", others + STYLE + "</head>"), ("<main>", "<main>" + nav), ("</body>", SPEAK + COPY.replace("@WORD", w["source"]) + "</body>")):
        if page.count(old) != 1:
            raise ValueError(f"expected {old} once")
        page = page.replace(old, new)
    return page


def pages(page, repo, words):
    """All three languages. Fails when a text has no translation."""
    out = {"": finish(page, "en", repo)}
    for code in ("de", "it"):
        text, missing = version(page, words, code)
        if missing:
            raise ValueError(f"no {code} translation for: " + " | ".join(sorted(missing)))
        out[code] = finish(text, code, repo)
    return out


def write(page, repo, folder):
    """Writes index.html, de/index.html and it/index.html into the folder."""
    words = json.loads((Path(__file__).resolve().parent / "languages.json").read_text(encoding="utf-8"))
    for code, text in pages(page, repo, words).items():
        target = Path(folder) / code
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(text, encoding="utf-8")
