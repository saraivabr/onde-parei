#!/usr/bin/env python3
"""Teste do Sigilo: planta segredos falsos no registro e vê quais aparecem na saída."""

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/onde-parei/scripts/historico.py"
SEGREDO = "girassol99amarelo"


def campo(texto, **alvo):
    return {"keyboard": {"text": texto, "target": alvo}}


def site(url):
    return {"window": {"title": "Página", "url": url}}


# (situação, evento, termo buscado, deve esconder)
CASOS = [
    ("Senha em campo de senha", campo(SEGREDO, subrole="AXSecureTextField"), "", True),
    ("Código em campo \"CVV\" ou \"Token\"", campo(SEGREDO, title="CVV"), "", True),
    ("Procurar pela própria senha", campo(SEGREDO, title="Senha"), SEGREDO, True),
    ("Chave de API colada numa mensagem", campo(f"usa essa: sk-ant-{SEGREDO}", title="Mensagem"), "", True),
    ("\"senha: ...\" escrita num texto", campo(f"a senha: {SEGREDO}", title="Mensagem"), "", True),
    ("Código no fim de um link", site(f"https://site.example/entrar?code={SEGREDO}"), "", True),
    ("Usuário e senha dentro do link", site(f"https://ana:{SEGREDO}@site.example/"), "", True),
    ("Senha digitada no Terminal", campo(SEGREDO, role="AXTextArea"), "", False),
    ("Senha solta no meio de uma conversa", campo(f"anota aí, {SEGREDO}", title="Mensagem"), "", False),
]


def aparece(evento, termo):
    agora = datetime.now(timezone.utc)
    with tempfile.TemporaryDirectory() as tmp:
        pasta = Path(tmp) / "segments" / agora.strftime("%Y-%m-%dT%H-%M-%SZ")
        pasta.mkdir(parents=True)
        base = {
            "timestamp": agora.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "kind": "keyboard.text_input",
            "app": {"name": "App"},
        }
        (pasta / "events.jsonl").write_text(json.dumps({**base, **evento}) + "\n")
        ambiente = {**os.environ, "COMPUTER_HISTORY_SEGMENTS": str(pasta.parent)}
        comando = [sys.executable, str(SCRIPT), "eventos", *(["--termo", termo] if termo else [])]
        saida = subprocess.run(comando, env=ambiente, capture_output=True, text=True, check=True).stdout
    if not termo and "App" not in saida:
        sys.exit("O evento plantado não foi lido: o teste não vale.")
    return SEGREDO in saida or (bool(termo) and "Nenhum evento" not in saida)


def main():
    falhas = 0
    for situacao, evento, termo, deve_esconder in CASOS:
        escondeu = not aparece(evento, termo)
        falhas += escondeu != deve_esconder
        print(f"{'✅ escondido' if escondeu else '❌ aparece  '}  {situacao}")
    protegidos = sum(c[3] for c in CASOS)
    print(f"\n{protegidos} situações protegidas e {len(CASOS) - protegidos} limites conhecidos.")
    if falhas:
        sys.exit(f"{falhas} resultado(s) diferente(s) do que o README promete.")


if __name__ == "__main__":
    main()
