"""Baixa as fontes (licença SIL OFL — uso comercial permitido) do Google Fonts
e gera assets/fonts/fonts.css apontando para arquivos locais."""
import re, urllib.request, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1] / "assets" / "fonts"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
URL = ("https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;0,9..144,800;1,9..144,500"
       "&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap")
css = urllib.request.urlopen(urllib.request.Request(URL, headers=UA)).read().decode()
out = []
for subset, block in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", css, re.S):
    if subset not in ("latin", "latin-ext"):
        continue
    fam = re.search(r"font-family: '([^']+)'", block).group(1)
    wt = re.search(r"font-weight: ([\d ]+);", block).group(1).replace(" ", "-")
    st = re.search(r"font-style: (\w+);", block).group(1)
    url = re.search(r"url\((.*?)\)", block).group(1)
    name = f"{fam.replace(' ', '')}-{wt}-{st}-{subset}.woff2"
    p = ROOT / name
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read())
    out.append(f"/* {subset} */\n" + block.replace(url, name))
(ROOT / "fonts.css").write_text("\n".join(out) + "\n")
print(len(out), "faces")
