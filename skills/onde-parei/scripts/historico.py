#!/usr/bin/env python3
"""Lê os registros locais do Computer History, sem alterar nada."""

import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

GRUPO = "Library/Group Containers/2DC432GLL2.com.openai.sky.CUAService"
SEGMENTOS = GRUPO + "/Library/Caches/ComputerUse/Skysight/segments"
NOME_RESUMO = re.compile(
    r"(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})Z?-[^-]+-(10min|6h)-.+\.md"
)
CAMPO_SECRETO = re.compile(
    r"senha|password|passcode|passphrase|secret|token|api.?key|chave|cvv|\bpin\b|\botp\b"
    r"|c[óo]digo de (verifica|seguran)|AXSecureTextField",
    re.I,
)
SEGREDO = re.compile(
    r"\b(?:sk|pk|rk|ghp|gho|github_pat|glpat|xox[abprs])[-_][A-Za-z0-9_-]{12,}"
    r"|\bAKIA[A-Z0-9]{16}\b|\bAIza[\w-]{30,}|\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]*"
    r"|(?i:\bbearer\s+)[\w.~+/-]{16,}"
    r"|(?i:\b(?:senha|password|token|secret|api[_-]?key)\b\s*[:=]\s*)\S+"
)
URL = re.compile(r"https?://[^\s<>\"')\]]+")
ATIVO_ATE = timedelta(minutes=5)
# ícones giratórios que mudam o título da janela a cada segundo
ANIMACAO = re.compile(r"[\u2800-\u28ff\u25d0-\u25d3\u2722\u2733\u2736\u273b\u273d]\s*")


def pasta_segmentos():
    return Path(os.environ.get("COMPUTER_HISTORY_SEGMENTS") or Path.home() / SEGMENTOS)


def pasta_resumos():
    codex = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    return codex / "memories/extensions/skysight/resources"


def agora():
    return datetime.now().astimezone()


def hora_utc(texto):
    return datetime.fromisoformat(texto.replace("Z", "+00:00")).astimezone()


def limpar_url(url):
    try:
        partes = urlsplit(url)
        host = partes.hostname or ""
        if partes.port:
            host += f":{partes.port}"
    except ValueError:
        return "[url oculta]"
    if not partes.scheme or not host:
        return url.split("?")[0].split("#")[0]
    return f"{partes.scheme}://{host}{partes.path}"


def limpar(texto, limite=None):
    texto = URL.sub(lambda m: limpar_url(m.group()), str(texto or ""))
    texto = " ".join(SEGREDO.sub("[oculto]", texto).split())
    if limite and len(texto) > limite:
        texto = texto[:limite] + "…"
    return texto


def segmentos():
    """Pares (início, pasta) em ordem cronológica."""
    achados = []
    for pasta in pasta_segmentos().iterdir():
        try:
            inicio = datetime.strptime(pasta.name, "%Y-%m-%dT%H-%M-%SZ")
        except ValueError:
            continue
        if (pasta / "events.jsonl").is_file():
            achados.append((inicio.replace(tzinfo=timezone.utc).astimezone(), pasta))
    return sorted(achados)


def ler_segmento(pasta):
    with (pasta / "events.jsonl").open(encoding="utf-8", errors="replace") as fonte:
        for linha in fonte:
            try:
                evento = json.loads(linha)
                evento["_hora"] = hora_utc(evento["timestamp"])
            except (ValueError, KeyError, TypeError, AttributeError):
                continue  # a última linha pode estar sendo escrita agora
            yield evento


def eventos(desde, ate):
    lista = segmentos()
    for indice, (inicio, pasta) in enumerate(lista):
        fim = lista[indice + 1][0] if indice + 1 < len(lista) else None
        if inicio > ate or (fim and fim < desde):
            continue
        for evento in ler_segmento(pasta):
            if desde <= evento["_hora"] <= ate:
                yield evento


def resumir(evento):
    """Campos úteis de um evento, já sem segredos."""
    janela = evento.get("window") or {}
    teclado = evento.get("keyboard") or {}
    mouse = evento.get("mouse") or {}
    selecao = evento.get("selection") or {}
    alvo = teclado.get("target") or mouse.get("target") or selecao.get("target") or {}
    rotulo = " ".join(
        str(alvo.get(c) or "")
        for c in ("title", "description", "placeholder", "identifier", "role", "subrole")
    )
    secreto = bool(CAMPO_SECRETO.search(rotulo))
    texto = teclado.get("text") or selecao.get("selectedText") or ""
    if not texto and teclado.get("keyEquivalent"):
        # tecla solta (sem modificador) em campo de senha revelaria a senha
        texto = "+".join([*(teclado.get("modifiers") or []), teclado["keyEquivalent"]])
    return {
        "hora": evento["_hora"],
        "tipo": evento.get("kind", "?"),
        "app": (evento.get("app") or {}).get("name", ""),
        "janela": limpar(janela.get("title")),
        "url": limpar_url(janela["url"]) if janela.get("url") else "",
        "alvo": limpar(alvo.get("title") or alvo.get("description") or alvo.get("placeholder")),
        "texto": "[oculto]" if secreto and texto else limpar(texto),
        "tela": "" if secreto else limpar((evento.get("ax") or {}).get("text")),
    }


def trecho(texto, termo, antes=80, depois=160):
    posicao = texto.casefold().find(termo.casefold())
    if posicao < 0:
        return ""
    return texto[max(0, posicao - antes) : posicao + len(termo) + depois]


def resumos():
    """Trios (hora, tipo, caminho), do mais novo para o mais antigo."""
    raiz = pasta_resumos()
    achados = []
    for caminho in raiz.iterdir() if raiz.is_dir() else ():
        nome = NOME_RESUMO.fullmatch(caminho.name)
        if not nome or caminho.is_symlink() or not caminho.is_file():
            continue
        try:
            hora = datetime.strptime(nome[1], "%Y-%m-%dT%H-%M-%S")
        except ValueError:
            continue
        achados.append((hora.replace(tzinfo=timezone.utc).astimezone(), nome[2], caminho))
    return sorted(achados, reverse=True)


def formatar(hora):
    return hora.strftime("%d/%m/%Y %H:%M:%S")


def duracao(intervalo):
    minutos = max(0, int(intervalo.total_seconds() // 60))
    if minutos < 60:
        return f"{minutos} min"
    if minutos < 2880:
        return f"{minutos // 60} h {minutos % 60:02d} min"
    return f"{minutos // 1440} dias"


def cmd_estado(args):
    momento = agora()
    print(f"Agora: {formatar(momento)}")
    lista = segmentos()
    ultimo = None
    for _, pasta in reversed(lista):
        for ultimo in ler_segmento(pasta):
            pass
        if ultimo:
            break
    if ultimo:
        idade = momento - ultimo["_hora"]
        print(f"Último evento: {formatar(ultimo['_hora'])} (há {duracao(idade)})")
        if ultimo.get("kind") == "session.ended":
            print("Situação: a última sessão de captura foi encerrada.")
        elif idade <= ATIVO_ATE:
            print("Situação: há eventos recentes, a captura parece ativa.")
        else:
            print("Situação: indefinida. Pode estar pausada, parada ou o Mac ficou sem uso.")
        print(f"Eventos brutos: {len(lista)} segmentos, desde {formatar(lista[0][0])}")
    else:
        print("Eventos brutos: nenhum.")
    itens = resumos()
    if itens:
        por_tipo = {t: sum(i[1] == t for i in itens) for t in ("10min", "6h")}
        print(
            f"Resumos: {por_tipo['10min']} de 10 min e {por_tipo['6h']} de 6 h, "
            f"de {formatar(itens[-1][0])} a {formatar(itens[0][0])}"
        )
    else:
        print("Resumos: nenhum.")


def cmd_linha(args):
    faixas = {}
    for bruto in eventos(args.desde, args.ate):
        e = resumir(bruto)
        if not e["app"]:
            continue
        segundos = args.faixa * 60
        inicio = int(e["hora"].timestamp()) // segundos * segundos
        janela = ANIMACAO.sub("", e["janela"])
        faixas.setdefault(inicio, Counter())[(e["app"], janela, e["url"])] += 1
    if not faixas:
        print("Nenhuma atividade registrada nesse período.")
        return
    if len(faixas) > args.limite:
        print(f"(mostrando as {args.limite} faixas mais recentes de {len(faixas)})")
    for inicio in sorted(faixas)[-args.limite :]:
        contagem = faixas[inicio]
        hora = datetime.fromtimestamp(inicio).astimezone()
        total_faixa = sum(contagem.values())
        nome = "evento" if total_faixa == 1 else "eventos"
        print(f"{hora:%d/%m %H:%M}  ({args.faixa} min, {total_faixa} {nome})")
        for (app, janela, url), total in contagem.most_common(args.janelas):
            partes = [p for p in (app, janela[:140], url[:160]) if p]
            print(f"    {total:>4}x  {' | '.join(partes)}")
        if len(contagem) > args.janelas:
            print(f"           e mais {len(contagem) - args.janelas} janelas")


def cmd_eventos(args):
    achados = []
    for bruto in eventos(args.desde, args.ate):
        e = resumir(bruto)
        if args.app and args.app.casefold() not in e["app"].casefold():
            continue
        if args.tipo and not e["tipo"].startswith(args.tipo):
            continue
        na_tela = ""
        if args.termo:
            curto = " ".join((e["janela"], e["url"], e["alvo"], e["texto"]))
            if args.termo.casefold() not in curto.casefold():
                na_tela = trecho(e["tela"], args.termo)
                if not na_tela:
                    continue
        achados.append((e, na_tela))
    if not achados:
        print("Nenhum evento encontrado.")
        return
    if len(achados) > args.limite:
        print(f"(mostrando os {args.limite} mais recentes de {len(achados)})")
    for e, na_tela in achados[-args.limite :]:
        partes = [p for p in (e["app"], e["janela"][:140], e["url"][:160]) if p]
        print(f"{e['hora']:%d/%m %H:%M:%S}  {e['tipo']}  {' | '.join(partes)}")
        for rotulo, valor in (("alvo", e["alvo"]), ("texto", e["texto"]), ("tela", na_tela)):
            if valor:
                print(f"    {rotulo}: {limpar(valor, 400)}")


def cmd_resumos(args):
    total = 0
    for hora, tipo, caminho in resumos():
        if not args.desde <= hora <= args.ate or (args.tipo and tipo != args.tipo):
            continue
        conteudo = caminho.read_text(encoding="utf-8", errors="replace")
        achado = ""
        if args.termo:
            achado = trecho(limpar(conteudo), args.termo)
            if not achado:
                continue
        titulo = re.search(r"^title:\s*(.+)$", conteudo, re.M)
        print(f"{hora:%d/%m/%Y %H:%M}  {tipo}  {limpar(titulo[1]) if titulo else ''}")
        print(f"    {caminho.name}")
        if achado:
            print(f"    …{achado}…")
        total += 1
        if total == args.limite:
            break
    if not total:
        print("Nenhum resumo encontrado.")


def cmd_ler(args):
    for _, _, caminho in resumos():
        if caminho.name == args.nome:
            conteudo = caminho.read_text(encoding="utf-8", errors="replace")
            print("\n".join(limpar(linha) for linha in conteudo.splitlines()))
            return
    sys.exit("Resumo não encontrado. Use o nome exato mostrado por `resumos`.")


def momento_local(texto):
    try:
        return datetime.fromisoformat(texto)
    except ValueError:
        raise argparse.ArgumentTypeError("use AAAA-MM-DD ou AAAA-MM-DDTHH:MM")


def positivo(texto):
    if not texto.isdigit() or int(texto) < 1:
        raise argparse.ArgumentTypeError("use um número inteiro a partir de 1")
    return int(texto)


def resolver_periodo(args, parser):
    """Converte --minutos/--desde/--ate em dois horários com fuso."""
    fim = args.ate
    if fim and fim.time() == time.min:
        fim = datetime.combine(fim.date(), time.max)  # só a data: inclui o dia todo
    fim = fim.astimezone() if fim else agora()
    minutos = getattr(args, "minutos", None)
    if args.desde:
        inicio = args.desde.astimezone()
    elif minutos:
        inicio = fim - timedelta(minutes=minutos)
    else:
        inicio = datetime.fromtimestamp(0).astimezone()
    if inicio > fim:
        parser.error("--desde precisa ser anterior a --ate.")
    args.desde, args.ate = inicio, fim


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="comando", required=True)
    comandos.add_parser("estado", help="situação da captura").set_defaults(acao=cmd_estado)

    def com_periodo(nome, acao, limite, ajuda):
        sub = comandos.add_parser(nome, help=ajuda)
        sub.add_argument("--desde", type=momento_local)
        sub.add_argument("--ate", type=momento_local)
        sub.add_argument("--limite", type=positivo, default=limite)
        sub.set_defaults(acao=acao)
        return sub

    linha = com_periodo("linha", cmd_linha, 24, "atividade por faixa de tempo")
    linha.add_argument("--minutos", type=positivo, default=60)
    linha.add_argument("--faixa", type=positivo, default=10, help="minutos por faixa")
    linha.add_argument("--janelas", type=positivo, default=6, help="janelas por faixa")
    evs = com_periodo("eventos", cmd_eventos, 30, "busca nos eventos brutos")
    evs.add_argument("--minutos", type=positivo)
    evs.add_argument("--termo", default="")
    evs.add_argument("--app", default="")
    evs.add_argument("--tipo", default="", help="ex.: keyboard, mouse.click")
    res = com_periodo("resumos", cmd_resumos, 10, "busca nos resumos")
    res.add_argument("--termo", default="")
    res.add_argument("--tipo", choices=("10min", "6h"))
    ler = comandos.add_parser("ler", help="abre um resumo")
    ler.add_argument("nome")
    ler.set_defaults(acao=cmd_ler)

    args = parser.parse_args()
    if hasattr(args, "desde"):
        resolver_periodo(args, parser)
    if args.comando in ("estado", "linha", "eventos"):
        try:
            next(pasta_segmentos().iterdir(), None)
        except FileNotFoundError:
            sys.exit("Computer History não encontrado neste computador.")
        except PermissionError:
            sys.exit("O macOS negou a leitura. Libere o Acesso Total ao Disco para o terminal.")
    args.acao(args)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
