"""Gera o README.md do perfil a partir do profile.toml.

Uso:  python scripts/gerar_readme.py
Requer Python 3.11+ (usa tomllib, que já vem com o Python).
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = RAIZ / "profile.toml"
SAIDA = RAIZ / "README.md"


# ---------------------------------------------------------------- helpers
def selo(nome: str, cor: str, estilo: str, logo: str | None = None,
         cor_logo: str = "white") -> str:
    """Monta a URL de um selo do shields.io."""
    # No shields, "-" e "_" são separadores: precisam ser duplicados.
    rotulo = quote(nome.replace("-", "--").replace("_", "__"))
    url = f"https://img.shields.io/badge/{rotulo}-{cor}?style={estilo}"
    if logo:
        url += f"&logo={logo}&logoColor={cor_logo}"
    return url


def img(src: str, alt: str, **attrs: str) -> str:
    extra = "".join(f' {k}="{v}"' for k, v in attrs.items())
    return f'<img src="{src}" alt="{alt}"{extra}/>'


def banner(cfg: dict, secao: str) -> str:
    p, t = cfg["perfil"], cfg["tema"]
    base = "https://capsule-render.vercel.app/api"

    def url(c1: str, c2: str, fonte: str) -> str:
        if secao == "header":
            return (f"{base}?type={t['formato_banner']}&color=0:{c1},100:{c2}"
                    f"&height=220&section=header&text={quote(p['nome'])}"
                    f"&fontSize=44&fontColor={fonte}&animation=fadeIn"
                    f"&fontAlignY=36&desc={quote(p['titulo'])}"
                    f"&descAlignY=56&descSize=18")
        return (f"{base}?type={t['formato_banner']}&color=0:{c2},100:{c1}"
                f"&height=110&section=footer")

    escuro = url(t["cor_escura"], t["cor_media"], "ffffff")
    claro = url(t["cor_clara"], t["cor_destaque"], t["cor_escura"])
    # <picture> troca a imagem conforme o tema (claro/escuro) do visitante.
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{escuro}"/>\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{claro}"/>\n'
        f'  {img(escuro, p["nome"] if secao == "header" else "", width="100%")}\n'
        "</picture>"
    )


# --------------------------------------------------------------- secoes
def cabecalho(cfg: dict) -> str:
    p, t = cfg["perfil"], cfg["tema"]
    linhas = ";".join(quote(f).replace("%20", "+") for f in p["frases"])
    digitando = (
        "https://readme-typing-svg.demolab.com/?font="
        f"{quote(t['fonte_digitando']).replace('%20', '+')}&weight=500&size=22"
        f"&duration=3000&pause=900&color={t.get('cor_digitando', t['cor_media'])}&center=true"
        f"&vCenter=true&width=600&lines={linhas}"
    )
    links = "\n".join(
        f'<a href="{l["url"]}">'
        f'{img(selo(l["nome"], l["cor"], t["estilo_selo"], l.get("logo"), l.get("cor_logo", "white")), l["nome"])}'
        "</a>"
        for l in cfg["links"]
    )
    return f"""<div align="center">

{banner(cfg, "header")}

{img(digitando, " | ".join(p["frases"]))}

{links}

</div>"""


def sobre(cfg: dict) -> str:
    s = cfg["sobre"]
    ficha = "\n".join(f"| **{f['rotulo']}** | {f['valor']} |" for f in s.get("ficha", []))
    return f"""## Sobre mim

{s["texto"].strip()}

| | |
|:--|:--|
{ficha}"""


def ferramentas(cfg: dict) -> str:
    estilo = cfg["tema"]["estilo_selo"]
    linhas = []
    for grupo in cfg["ferramentas"]:
        selos = " ".join(
            img(selo(i["nome"], i.get("cor", cfg["tema"]["cor_media"]), estilo,
                     i.get("logo"), i.get("cor_logo", "white")), i["nome"])
            for i in grupo["itens"]
        )
        linhas.append(f"<tr>\n<td><b>{grupo['categoria']}</b></td>\n<td>{selos}</td>\n</tr>")
    return "## Ferramentas\n\n<table>\n" + "\n".join(linhas) + "\n</table>"


def _card(cfg: dict, pr: dict) -> str:
    usuario = cfg["perfil"]["usuario_github"]
    url = f"https://github.com/{usuario}/{pr['repo']}"
    tags = " ".join(f"`{t}`" for t in pr.get("tags", []))
    resultado = f"\n\n**Resultado:** {pr['resultado']}" if pr.get("resultado") else ""
    return (f"\n\n### [{pr['titulo']}]({url})\n\n{pr['descricao']}{resultado}"
            f"\n\n{tags}\n\n<a href=\"{url}\">Ver repositório</a>\n\n")


def projetos(cfg: dict) -> str:
    lista = cfg.get("projetos", [])
    destaque = [p for p in lista if p.get("destaque")]
    demais = [p for p in lista if not p.get("destaque")]
    partes = ["## Projetos em destaque"]
    for p in destaque:
        partes.append(f"<table>\n<tr>\n<td width=\"100%\">{_card(cfg, p)}</td>\n</tr>\n</table>")
    if demais:
        linhas = []
        for i in range(0, len(demais), 2):
            par = demais[i:i + 2]
            celulas = "\n".join(f'<td width="50%" valign="top">{_card(cfg, p)}</td>' for p in par)
            linhas.append(f"<tr>\n{celulas}\n</tr>")
        partes.append("<table>\n" + "\n".join(linhas) + "\n</table>")
    usuario = cfg["perfil"]["usuario_github"]
    partes.append(f'<p align="right"><a href="https://github.com/{usuario}?tab=repositories">'
                  "Todos os repositórios</a></p>")
    return "\n\n".join(partes)


def atividade(cfg: dict) -> str:
    a, t = cfg.get("atividade", {}), cfg["tema"]
    usuario = cfg["perfil"]["usuario_github"]
    blocos = []
    if a.get("mostrar_streak", True):
        streak = (f"https://github-readme-streak-stats.herokuapp.com/?user={usuario}"
                  f"&hide_border=true&background={t['cor_escura']}&stroke={t['cor_media']}"
                  f"&ring={t['cor_destaque']}&fire={t['cor_destaque']}&currStreakNum=ffffff"
                  f"&sideNums=ffffff&currStreakLabel={t['cor_destaque']}&sideLabels=ffffff"
                  f"&dates=a0b4b8&locale=pt_BR")
        blocos.append(img(streak, "Sequência de contribuições", width="70%"))
    if a.get("mostrar_contador_visitas", False):
        visitas = (f"https://komarev.com/ghpvc/?username={usuario}"
                   f"&label=visitas&color={t['cor_media']}&style=flat-square")
        blocos.append(img(visitas, "Visitas ao perfil"))
    if not blocos:
        return ""
    return "## Atividade\n\n" + "\n".join(f'<p align="center">{b}</p>' for b in blocos)


def rodape(cfg: dict) -> str:
    frase = cfg.get("rodape", {}).get("frase", "")
    return f'<div align="center">\n\n**{frase}**\n\n{banner(cfg, "footer")}\n\n</div>'


# ------------------------------------------------------------------ main
def gerar() -> str:
    cfg = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    aviso = ("<!--\n  ARQUIVO GERADO AUTOMATICAMENTE. Não edite aqui.\n"
             "  Edite profile.toml e o README é refeito pelo GitHub Actions\n"
             "  (ou rode: python scripts/gerar_readme.py)\n-->")
    secoes = [aviso, cabecalho(cfg), sobre(cfg), ferramentas(cfg),
              projetos(cfg), atividade(cfg), rodape(cfg)]
    return "\n\n<br/>\n\n".join(s for s in secoes[1:] if s).join([aviso + "\n\n", "\n"])


if __name__ == "__main__":
    SAIDA.write_text(gerar(), encoding="utf-8")
    print(f"README gerado em {SAIDA}")
