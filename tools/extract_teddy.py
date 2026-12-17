"""Extrait le contenu des 7 pages prestations de Teddy-ets (même entreprise, SOS RENOV) vers data/services-teddy.json."""
import re, html, json, sys
from pathlib import Path
SRC = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent.parent / "data/services-teddy.json"
SLUGS = ["recherche-de-fuite","debouchage-canalisation","chauffe-eau","installation-sanitaire","degat-des-eaux","renovation-salle-de-bain","assainissement"]
def txt(s): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",s))).strip().replace("Teddy-ets","Plombi Express")
res = {}
for slug in SLUGS:
    s = (SRC/slug/"index.html").read_text()
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",s,flags=re.S)
    main = re.search(r"<main.*?</main>",s,re.S).group(0)
    d = {"h1": txt(re.search(r"<h1[^>]*>(.*?)</h1>",main,re.S).group(1))}
    d["lead"] = txt(re.search(r"</h1>.*?<p[^>]*>(.*?)</p>",main,re.S).group(1))
    parts = re.split(r"<h2[^>]*>",main)[1:]
    secs = []
    for p in parts:
        h, body = p.split("</h2>",1)
        body = re.split(r"<h3", body)[0]
        secs.append({"h2": txt(h),
                     "p": [txt(x) for x in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S) if txt(x)],
                     "li": [txt(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", body, re.S) if txt(x)],
                     "faq": [(txt(q), txt(a)) for q, a in re.findall(r"<summary[^>]*>(.*?)</summary>.*?<p[^>]*>(.*?)</p>", body, re.S)]})
    d["sections"] = secs
    res[slug] = d
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1))
for k,v in res.items():
    print("##",k,"|",v["h1"]); [print("  -",x["h2"],len(x["p"]),len(x["li"]),len(x["faq"])) for x in v["sections"]]

# pages accueil, faq et entreprise : sections h2 avec h3/p/li/faq
def page_secs(rel):
    s = (SRC/rel).read_text()
    s = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",s,flags=re.S)
    main = re.search(r"<main.*?</main>",s,re.S).group(0)
    out = []
    for p in re.split(r"<h2[^>]*>",main)[1:]:
        h, body = p.split("</h2>",1)
        cards = [(txt(a), txt(b)) for a, b in re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", body, re.S)]
        out.append({"h2": txt(h), "p": [txt(x) for x in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S) if txt(x)],
                    "li": [txt(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", body, re.S) if txt(x)],
                    "h3": cards,
                    "faq": [(txt(q), txt(a)) for q, a in re.findall(r"<summary[^>]*>(.*?)</summary>.*?<p[^>]*>(.*?)</p>", body, re.S)]})
    return out
pages = {k: page_secs(v) for k, v in {"home": "index.html", "faq": "faq/index.html", "entreprise": "notre-entreprise/index.html", "urgence": "urgence-plombier/index.html"}.items()}
(OUT.parent/"pages-teddy.json").write_text(json.dumps(pages, ensure_ascii=False, indent=1))
for k, v in pages.items():
    print("##", k); [print("  -", x["h2"], len(x["p"]), len(x["li"]), len(x["h3"]), len(x["faq"])) for x in v]
