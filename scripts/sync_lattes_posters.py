#!/usr/bin/env python3
"""
Traz para o site os pôsteres cadastrados no Currículo Lattes.

Fontes, na ordem:
  1. _data/lattes/curriculo.xml, se existir: o XML que o próprio Lattes
     exporta (no Lattes, "Exportar" > "XML"). É a fonte mais confiável.
  2. A página pública do currículo, aberta num Chromium sem janela
     (Playwright), porque o Lattes atual monta a página com JavaScript.

Um item vira pôster quando o seu texto ou os seus atributos mencionam
"pôster", "poster" ou "painel". Para cada pôster novo o script cria
_talks/<ano>-poster-<titulo>.md com `type: Poster`, que aparece na seção
"Posters" da página Talks and posters.

Regras:
  * Nada é apagado nem sobrescrito. Um pôster cujo título já existe em
    _talks/ é ignorado, então você pode editar à vontade os arquivos criados.
  * Para impedir que um pôster volte, ponha o título em
    _data/lattes_ignore.yml (um por linha, como "- Título").
  * O Lattes só informa o ano, então a data fica 1º de janeiro desse ano,
    com `date_precision: year` (o site mostra só o ano). Se souber o dia,
    corrija `date` e apague `date_precision`.
  * Se a página não carregar o currículo (bloqueio, captcha, mudança no
    site), o script termina com erro e salva lattes-debug.html e
    lattes-debug.png para diagnóstico.

Uso:
  python scripts/sync_lattes_posters.py            # aplica as mudanças
  python scripts/sync_lattes_posters.py --dry-run  # só mostra o que faria
Variáveis: LATTES_ID (padrão: o ID abaixo).
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TALKS = ROOT / "_talks"
XML_PATH = ROOT / "_data" / "lattes" / "curriculo.xml"
IGNORE_PATH = ROOT / "_data" / "lattes_ignore.yml"
LATTES_ID = os.environ.get("LATTES_ID", "9941863744577525")
URLS = [
    f"https://busca-cv-lattes.cnpq.br/curriculo/{LATTES_ID}",
    f"http://lattes.cnpq.br/{LATTES_ID}",
]

POSTER_RE = re.compile(r"p[oô]ster|painel", re.I)
YEAR_RE = re.compile(r"\b(19[89]\d|20\d\d)\b")


# ---------------------------------------------------------------- utilidades

def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def slugify(s: str, words: int = 8) -> str:
    return "-".join(norm(s).split()[:words]) or "poster"


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def existing_titles() -> set[str]:
    titles = set()
    for f in TALKS.glob("*.md"):
        m = re.search(r"^title:\s*(.+)$", f.read_text(encoding="utf-8"), re.M)
        if m:
            titles.add(norm(m.group(1).strip().strip("'\"")))
    if IGNORE_PATH.exists():
        for line in IGNORE_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("- "):
                titles.add(norm(line[2:].strip().strip("'\"")))
    return titles


# --------------------------------------------------------- fonte 1: o XML

def from_xml(path: Path) -> list[dict]:
    """Lê APRESENTACAO-DE-TRABALHO e PARTICIPACAO-EM-* do XML do Lattes."""
    out = []
    root = ET.parse(path).getroot()
    for el in root.iter():
        tag = el.tag
        if not (tag == "APRESENTACAO-DE-TRABALHO" or tag.startswith("PARTICIPACAO-EM-")):
            continue
        attrs = {}
        for child in el:
            attrs.update(child.attrib)
        if not any(POSTER_RE.search(str(v)) for v in attrs.values()):
            continue
        title = attrs.get("TITULO") or attrs.get("TITULO-DO-TRABALHO") or attrs.get("TITULO-DA-APRESENTACAO") or ""
        year = attrs.get("ANO") or attrs.get("ANO-DO-TRABALHO") or ""
        event = attrs.get("NOME-DO-EVENTO") or attrs.get("NOME-DA-INSTITUICAO-PROMOTORA") or ""
        city = attrs.get("CIDADE-DA-APRESENTACAO") or attrs.get("CIDADE-DO-EVENTO") or attrs.get("LOCAL-DO-EVENTO") or ""
        country = attrs.get("PAIS") or ""
        if title and YEAR_RE.fullmatch(year or ""):
            out.append({"title": title.strip(), "year": year, "event": event.strip(),
                        "location": ", ".join(x for x in (city.strip(), country.strip()) if x),
                        "raw": f"{title}. {event}. {year}."})
    return out


# ------------------------------------------------- fonte 2: a página pública

def fetch_page_text() -> str:
    from playwright.sync_api import sync_playwright

    last_html, text = "", ""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(locale="pt-BR", viewport={"width": 1280, "height": 2000})
        for url in URLS:
            try:
                page.goto(url, wait_until="networkidle", timeout=90_000)
                page.wait_for_timeout(4_000)
                text = page.inner_text("body")
                last_html = page.content()
                if LATTES_ID in text or "Linck" in text or "Apresenta" in text:
                    break
            except Exception as exc:  # tenta a próxima URL
                print(f"Falha ao abrir {url}: {exc}", file=sys.stderr)
        try:
            page.screenshot(path=str(ROOT / "lattes-debug.png"), full_page=True)
        except Exception:
            pass
        browser.close()
    (ROOT / "lattes-debug.html").write_text(last_html, encoding="utf-8")
    return text


def from_text(text: str) -> list[dict]:
    """Extrai pôsteres das linhas do currículo renderizado.

    O Lattes escreve cada item numa linha, por exemplo:
      "Apresentação de Poster / Painel no(a) Encontro X, 2025. (Encontro).
       Título do trabalho."
    ou, em Apresentações de Trabalho:
      "LINCK, P.. Título do trabalho. 2025. (Apresentação de Trabalho/Outra)."
    """
    out = []
    lines = [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
    for i, line in enumerate(lines):
        if not POSTER_RE.search(line):
            continue
        # junta a linha seguinte quando o título vem nela
        block = line if len(line) > 60 or i + 1 >= len(lines) else f"{line} {lines[i + 1]}"
        years = YEAR_RE.findall(block)
        if not years:
            continue
        year = years[0]
        event, title = "", ""
        m = re.search(r"no\(a\)\s+(.+?),\s*(?:19|20)\d\d\.\s*\([^)]*\)\.?\s*(.+)$", block, re.I)
        if m:
            event, title = m.group(1).strip(), m.group(2).strip()
        else:
            # "AUTORES. Título. Ano. (Tipo)."
            parts = [x.strip() for x in re.split(r"\.\s+", block) if x.strip()]
            for k, part in enumerate(parts):
                if YEAR_RE.fullmatch(part.rstrip(".")) and k > 0:
                    title = parts[k - 1]
                    break
        title = title.rstrip(". ")
        if len(title) < 8 or POSTER_RE.fullmatch(title):
            continue
        out.append({"title": title, "year": year, "event": event.rstrip(". "), "location": "", "raw": block})
    return out


# ------------------------------------------------------------------ escrita

def write_poster(item: dict, dry: bool) -> Path | None:
    slug = f"{item['year']}-poster-{slugify(item['title'])}"
    path = TALKS / f"{slug}.md"
    if path.exists():
        return None
    body = "\n".join([
        "---",
        f"title: {yaml_str(item['title'])}",
        "collection: talks",
        "type: Poster",
        f"permalink: /talks/{slug}",
        f"venue: {yaml_str(item['event'] or 'Conference poster')}",
        f"date: {item['year']}-01-01",
        "date_precision: year",
        f"location: {yaml_str(item['location'])}",
        "source: lattes",
        f"lattes_text: {yaml_str(item['raw'][:400])}",
        "---",
        "",
    ])
    if not dry:
        path.write_text(body, encoding="utf-8")
    return path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if XML_PATH.exists():
        items = from_xml(XML_PATH)
        print(f"XML do Lattes: {len(items)} pôster(es).")
    else:
        text = fetch_page_text()
        if not ("Apresenta" in text or "Produ" in text):
            print("A página do Lattes não trouxe o currículo (veja lattes-debug.png). "
                  "Alternativa: exporte o XML do Lattes para _data/lattes/curriculo.xml.", file=sys.stderr)
            return 1
        items = from_text(text)
        print(f"Página do Lattes: {len(items)} pôster(es).")

    seen = existing_titles()
    created = 0
    for it in items:
        key = norm(it["title"])
        if key in seen:
            continue
        seen.add(key)
        path = write_poster(it, args.dry_run)
        if path:
            created += 1
            print(("[dry-run] " if args.dry_run else "") + f"novo: {path.relative_to(ROOT)}")
    print(f"{created} pôster(es) novo(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
