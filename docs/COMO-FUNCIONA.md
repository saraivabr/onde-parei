# Por dentro

O plugin tem duas partes: a [skill](../skills/onde-parei/SKILL.md), que ensina o Claude a escolher onde procurar e como interpretar, e o [script](../skills/onde-parei/scripts/historico.py), que lê, filtra e mostra.

## Os arquivos

| O quê | Onde | Quanto dura |
|---|---|---|
| Eventos: cliques, teclas, janelas, sites | `~/Library/Group Containers/2DC432GLL2.com.openai.sky.CUAService/Library/Caches/ComputerUse/Skysight/segments/` | até 48 horas |
| Resumos de 10 minutos e de 6 horas | `~/.codex/memories/extensions/skysight/resources/` | até você apagar |

Cada segmento é uma pasta com o horário de início, em UTC, e um `events.jsonl`. O caminho dos eventos foi observado no app em janeiro de 2027 e pode mudar.

## Os comandos

O Claude roda por você, mas dá para usar direto:

```bash
S=skills/onde-parei/scripts/historico.py
python3 $S estado                              # há registro? de quando até quando?
python3 $S linha --minutos 120 --faixa 30      # janelas mais usadas por faixa de tempo
python3 $S eventos --termo piso --app Chrome   # detalhe exato
python3 $S resumos --tipo 6h --desde 2027-01-01
python3 $S ler <nome-do-resumo>
```

`linha`, `eventos` e `resumos` aceitam `--desde`, `--ate` e `--limite`. As datas valem no horário do Mac. Qualquer comando aceita `--lang en` para sair em inglês.

## As decisões

**Esconder antes de procurar.** O filtro roda antes da busca. Procurar por uma senha não confirma que ela está no registro.

**Cortar o fim dos links.** Tudo depois de `?` ou `#` sai, porque é ali que ficam códigos de acesso. O preço: o link de um vídeo do YouTube perde o código do vídeo. O título continua.

**Não afirmar que está gravando.** O estado real só o app da OpenAI sabe. O `estado` olha a idade do último evento e diz "parece ativa" ou "indefinida".

**Avisar quando não entende.** Registro fora do formato esperado é contado e vira um `AVISO` no fim da saída, que a skill manda o Claude repassar. A linha que ainda está sendo escrita não conta. Uma mudança que mantenha os nomes dos campos e troque o sentido deles pode passar sem aviso.

**Contar eventos, não minutos.** Uma janela aberta sem uso não gera registro. O número ao lado de cada janela é de cliques e teclas.

**Ficar fora do servidor original.** O plugin da OpenAI traz um servidor MCP que pausa e configura a captura. Ele recusa outros programas com `Sender process is not authenticated`. Por isso aqui só existe leitura.

## Testar no Claude sem usar o seu registro

```bash
python3 exemplos/demo.py /tmp/tarde
```

O comando cria a tarde fictícia e mostra uma linha `export`. Cole essa linha no terminal e abra o Claude na mesma janela com `claude --plugin-dir .`. Pergunte *"onde eu parei no orçamento da cozinha?"*.

## Refazer a abertura

`node docs/assets/fonte/gerar.mjs` recria o GIF e a imagem social. Precisa de macOS, Google Chrome, ffmpeg e Node 22 ou mais novo.
