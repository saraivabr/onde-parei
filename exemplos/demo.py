#!/usr/bin/env python3
"""Monta uma tarde fictícia e consulta com o mesmo script do plugin.

python3 exemplos/demo.py            mostra a demonstração e apaga os dados
python3 exemplos/demo.py --lang en  a mesma demonstração, com a saída em inglês
python3 exemplos/demo.py <pasta>    só cria os dados na pasta, para testar no Claude
"""

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/onde-parei/scripts/historico.py"

# (minutos atrás, app, janela, endereço, tipo, campo, texto)
TARDE = [
    (88, "Numbers", "Orçamento da cozinha", "", "mouse.click", "Azulejo", ""),
    (86, "Numbers", "Orçamento da cozinha", "", "keyboard.text_input", "Azulejo", "1.840"),
    (81, "Google Chrome", "Piso vinílico | Casa Clara", "https://casaclara.example/pisos/vinilico?sessao=9f31c", "mouse.click", "Ver medidas", ""),
    (79, "Google Chrome", "Piso vinílico | Casa Clara", "https://casaclara.example/pisos/vinilico?sessao=9f31c", "selection.changed", "", "R$ 89,90 o m², entrega em 7 dias"),
    (74, "Numbers", "Orçamento da cozinha", "", "mouse.click", "Piso", ""),
    (73, "Numbers", "Orçamento da cozinha", "", "keyboard.text_input", "Piso", "89,90 x "),
    (72, "Mensagens", "Jorge (pedreiro)", "", "keyboard.text_input", "Mensagem", "Seu Jorge, quantos m² de piso dá a cozinha?"),
    (72, "Mensagens", "Jorge (pedreiro)", "", "keyboard.submit", "Mensagem", ""),
    (64, "Google Chrome", "Entrar | Banco Aurora", "https://aurora.example/entrar", "keyboard.text_input", "Senha", "girassol-amarelo"),
    (58, "Google Chrome", "Gato toca piano - YouTube", "https://www.youtube.com/watch?v=exemplo", "mouse.click", "Próximo", ""),
    (41, "Google Chrome", "Gato toca bateria - YouTube", "https://www.youtube.com/watch?v=exemplo2", "mouse.click", "Próximo", ""),
    (23, "Mail", "Caixa de entrada", "", "mouse.click", "Arquivar", ""),
    (9, "Google Chrome", "Receita de pão de queijo", "https://receitas.example/pao-de-queijo", "mouse.click", "Ingredientes", ""),
]
RESUMO = """---
title: Orçamento da cozinha
---

A pessoa começou a planilha "Orçamento da cozinha" e lançou armário, pia e mão de obra.
Ficaram em branco o azulejo e o piso.
"""


def criar(raiz):
    agora = datetime.now(timezone.utc)
    grupos = {}
    for numero, (atras, app, janela, url, tipo, campo, texto) in enumerate(TARDE):
        hora = agora - timedelta(minutes=atras)
        evento = {
            "id": numero,
            "timestamp": hora.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "kind": tipo,
            "app": {"name": app},
            "window": {"title": janela, **({"url": url} if url else {})},
        }
        alvo = {"title": campo}
        if tipo.startswith("keyboard"):
            evento["keyboard"] = {"text": texto, "target": alvo}
        elif tipo.startswith("mouse"):
            evento["mouse"] = {"target": alvo}
        else:
            evento["selection"] = {"selectedText": texto}
        inicio = hora.replace(minute=hora.minute // 10 * 10, second=0)
        grupos.setdefault(inicio.strftime("%Y-%m-%dT%H-%M-%SZ"), []).append(evento)
    for nome, lista in grupos.items():
        pasta = raiz / "segments" / nome
        pasta.mkdir(parents=True)
        linhas = (json.dumps(e, ensure_ascii=False) for e in lista)
        (pasta / "events.jsonl").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    resumos = raiz / "memories/extensions/skysight/resources"
    resumos.mkdir(parents=True)
    ontem = (agora - timedelta(days=1)).strftime("%Y-%m-%dT%H-00-00")
    (resumos / f"{ontem}-demo-6h-memory-summary.md").write_text(RESUMO, encoding="utf-8")


def mostrar(raiz, pergunta, *argumentos):
    print(f"\n\033[1m{pergunta}\033[0m\n\033[2m$ historico.py {' '.join(argumentos)}\033[0m", flush=True)
    ambiente = {
        **os.environ,
        "COMPUTER_HISTORY_SEGMENTS": str(raiz / "segments"),
        "CODEX_HOME": str(raiz),
    }
    subprocess.run([sys.executable, str(SCRIPT), *argumentos], env=ambiente, check=True)


def main():
    ingles = sys.argv[1:] == ["--lang", "en"]
    if len(sys.argv) > 1 and not ingles:
        raiz = Path(sys.argv[1]).resolve()
        if raiz.exists() and any(raiz.iterdir()):
            sys.exit("Escolha uma pasta nova ou vazia.")
        criar(raiz)
        print(f'export COMPUTER_HISTORY_SEGMENTS="{raiz}/segments" CODEX_HOME="{raiz}"')
        return
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        criar(raiz)
        fala = (lambda pt, en: en) if ingles else (lambda pt, en: pt)
        extra = ("--lang", "en") if ingles else ()
        print(
            fala(
                "Uma tarde inventada: uma reforma, um banco e dois vídeos de gato.",
                "A made-up afternoon in Portuguese: a kitchen remodel, a bank and two cat videos.",
            )
        )
        for pergunta, *argumentos in (
            (fala("O que aconteceu na última hora e meia?", "What happened in the last hour and a half?"),
             "linha", "--minutos", "95"),
            (fala("Onde parei no orçamento?", "Where did I leave off on the budget?"),
             "eventos", "--termo", "orçamento", "--limite", "3"),
            (fala("E a senha que digitei no banco?", "And the password I typed at the bank?"),
             "eventos", "--termo", "aurora"),
            (fala("E ontem?", "And yesterday?"), "resumos", "--tipo", "6h"),
        ):
            mostrar(raiz, pergunta, *argumentos, *extra)


if __name__ == "__main__":
    main()
