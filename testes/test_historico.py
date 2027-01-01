import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/onde-parei/scripts/historico.py"
APP = {"name": "Google Chrome"}


class Historico(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        self.inicio = datetime.now(timezone.utc) - timedelta(minutes=9)
        seg = self.raiz / "segments" / self.inicio.strftime("%Y-%m-%dT%H-%M-%SZ")
        seg.mkdir(parents=True)
        self.arquivo = seg / "events.jsonl"
        self.resumos = self.raiz / "memories/extensions/skysight/resources"
        self.resumos.mkdir(parents=True)

    def gravar(self, *evs, final=""):
        linhas = []
        for minuto, ev in evs:
            hora = self.inicio + timedelta(minutes=minuto)
            linhas.append(json.dumps({"timestamp": hora.strftime("%Y-%m-%dT%H:%M:%SZ"), **ev}))
        self.arquivo.write_text("\n".join(linhas) + "\n" + final)

    def rodar(self, *args, ok=True):
        env = {**os.environ, "COMPUTER_HISTORY_SEGMENTS": str(self.raiz / "segments"),
               "CODEX_HOME": str(self.raiz)}
        r = subprocess.run([sys.executable, SCRIPT, *args], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        return r.stdout + r.stderr

    def digitar(self, texto, **alvo):
        return {"kind": "keyboard.text_input", "app": APP, "window": {"title": "Entrar"},
                "keyboard": {"text": texto, "target": alvo}, "ax": {"text": "tela " + texto}}

    def test_senha_nao_aparece_nem_serve_de_busca(self):
        self.gravar((1, self.digitar("abacaxi99", title="Senha")),
                    (2, self.digitar("melancia88", role="AXTextField", subrole="AXSecureTextField")))
        saida = self.rodar("eventos")
        self.assertIn("[oculto]", saida)
        self.assertNotIn("abacaxi99", saida)
        self.assertNotIn("melancia88", saida)
        self.assertIn("Nenhum evento", self.rodar("eventos", "--termo", "abacaxi99"))

    def test_chaves_e_parametros_de_url(self):
        ev = self.digitar("use sk-ant-abcdefghijklmnop1234 em https://a.com/x?token=zzz9", title="Mensagem")
        ev["window"]["url"] = "https://user:pw@site.com/p?code=segredo#frag"
        self.gravar((1, ev))
        saida = self.rodar("eventos")
        for proibido in ("abcdefghijklmnop", "zzz9", "segredo", "frag", "user:pw"):
            self.assertNotIn(proibido, saida)
        self.assertIn("https://site.com/p", saida)

    def test_linha_agrupa_e_ignora_linha_incompleta(self):
        def clique(titulo):
            return {"kind": "mouse.click", "app": APP, "window": {"title": titulo}}
        self.gravar((1, clique("◐ Painel")), (2, clique("◑ Painel")), (3, clique("Outra")),
                    final='{"kind": "mou')
        saida = self.rodar("linha", "--faixa", "1440", "--minutos", "30")
        self.assertRegex(saida, r"2x  Google Chrome \| Painel")
        self.assertRegex(saida, r"1x  Google Chrome \| Outra")

    def test_busca_no_texto_da_tela(self):
        self.gravar((1, {"kind": "mouse.click", "app": APP, "ax": {"text": "Pedido Laranja pronto"}}))
        self.assertIn("Laranja", self.rodar("eventos", "--termo", "laranja"))
        self.assertIn("Nenhum evento", self.rodar("eventos", "--termo", "laranja", "--app", "Finder"))

    def test_estado(self):
        clique = {"kind": "mouse.click", "app": APP}
        self.gravar((8, clique))
        self.assertIn("parece ativa", self.rodar("estado"))
        self.gravar((1, clique))
        self.assertIn("indefinida", self.rodar("estado"))
        self.gravar((8, {"kind": "session.ended"}))
        self.assertIn("encerrada", self.rodar("estado"))

    def test_resumos(self):
        nome = "2026-11-10T02-00-00-abcd-6h-memory-summary.md"
        (self.resumos / nome).write_text("---\ntitle: Obra\n---\nFalou de cimento")
        # 02:00 UTC ainda é dia 9 em fusos das Américas; usa a data local do próprio Mac
        local = datetime(2026, 11, 10, 2, tzinfo=timezone.utc).astimezone().date().isoformat()
        self.assertIn(nome, self.rodar("resumos", "--desde", local, "--ate", local, "--termo", "CIMENTO"))
        self.assertIn("cimento", self.rodar("ler", nome))
        self.rodar("ler", "../../../../etc/passwd", ok=False)

    def test_avisa_quando_o_formato_muda(self):
        clique = {"kind": "mouse.click", "app": APP}
        self.gravar((1, clique), final='{"tipo_novo": 1}\n')
        self.assertIn("AVISO: 1 de 2", self.rodar("eventos"))
        self.gravar((1, clique), final='{"kind": "mou')  # linha ainda sendo escrita
        self.assertNotIn("AVISO", self.rodar("eventos"))
        (self.raiz / "segments/pasta-nova").mkdir()
        self.assertIn("AVISO", self.rodar("estado"))

    def test_pasta_sumiu(self):
        self.arquivo.parent.rmdir()
        (self.raiz / "segments").rmdir()
        self.assertIn("mudou de pasta", self.rodar("estado", ok=False))
        self.assertIn("moved its folder", self.rodar("estado", "--lang", "en", ok=False))

    def test_ingles(self):
        self.gravar((1, self.digitar("abacaxi99", title="Senha")), (8, {"kind": "mouse.click", "app": APP}),
                    final='{"novo": 1}\n')
        (self.resumos / "2026-11-10T02-00-00-abcd-6h-memory-summary.md").write_text("title: Obra")
        saida = "".join(
            self.rodar(*c) for c in (
                ("--lang", "en", "estado"), ("linha", "--lang", "en"), ("eventos", "--lang=en"),
                ("resumos", "--lang", "en"), ("eventos", "--termo", "zzz", "--lang", "en"))
        )
        for esperado in ("Last event", "looks active", "WARNING", "[hidden]", "No events found", "2026-11-"):
            self.assertIn(esperado, saida)
        for portugues in ("Último", "Situação", "AVISO", "oculto", "Nenhum", "texto:"):
            self.assertNotIn(portugues, saida)

    def test_periodo_invertido(self):
        self.gravar()
        self.rodar("linha", "--desde", "2026-12-02", "--ate", "2026-12-01", ok=False)


if __name__ == "__main__":
    unittest.main()
