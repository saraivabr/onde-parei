<p align="center">
  <img src="docs/assets/abertura.gif" width="100%" alt="Alguém digita: Onde eu parei? Uma fita vermelha de marcar página desce pela tarde, passa por receita, e-mail e vídeos de gato, e para no orçamento da cozinha. A resposta: você parou no piso, com a conta pela metade, 89,90 vezes. Falta a metragem, que você perguntou ao Jorge às 10:52.">
</p>

<p align="center">
  <a href="https://github.com/saraivabr/onde-parei/actions/workflows/test.yml"><img src="https://github.com/saraivabr/onde-parei/actions/workflows/test.yml/badge.svg" alt="Testes"></a>
  <img src="https://img.shields.io/badge/licen%C3%A7a-MIT-EF3B2D" alt="Licença MIT">
  <img src="https://img.shields.io/badge/macOS-Claude%20Code-141B2D" alt="Para macOS, no Claude Code">
  <img src="https://img.shields.io/badge/depend%C3%AAncias-zero-EF3B2D" alt="Zero dependências">
</p>

<p align="center">
  <a href="#veja-funcionando"><b>Veja funcionando</b></a> ·
  <a href="#instale"><b>Instale</b></a> ·
  <a href="#o-que-dá-para-perguntar">O que perguntar</a> ·
  <a href="#e-as-minhas-senhas">E as minhas senhas?</a> ·
  <a href="docs/COMO-FUNCIONA.md">Por dentro</a> ·
  <a href="README.en.md">English</a>
</p>

---

# Você parou em algum lugar. O seu Mac sabe onde.

**Onde parei é o marcador de página do seu Mac, dentro do Claude.**

Você estava fazendo a conta do piso. Faltava a metragem, então mandou mensagem para o pedreiro. Enquanto esperava, entrou no banco. Depois veio um vídeo de gato. Depois outro.

Uma hora mais tarde, a planilha está aberta e você olha para ela sem lembrar o que ia digitar.

Livro tem marcador de página. Trabalho no computador, não. Aí a gente refaz o caminho na mão: abre aba por aba, rola a conversa, procura no histórico do navegador.

Agora é só perguntar:

> **Você:** onde eu parei no orçamento da cozinha?
>
> **Claude:** Você parou na linha do **piso**, hoje às 10:51, com a conta pela metade: `89,90 x`. Falta a metragem da cozinha. Às 10:52, você perguntou ao Jorge (pedreiro): "Seu Jorge, quantos m² de piso dá a cozinha?". Não achei resposta no histórico.

É um trecho da resposta real do Claude para a [tarde inventada](exemplos/demo.py) que vem neste repositório.

## De onde vem a memória

O ChatGPT para Mac tem um recurso chamado [Computer History](https://learn.chatgpt.com/docs/customization/computer-history). Ligado, ele anota cliques, textos digitados, janelas e sites em arquivos no seu computador. Sem foto da tela e sem áudio.

O Onde parei ensina o Claude a ler essas anotações:

| No livro | No seu Mac |
|---|---|
| A fita | a última coisa que você fez naquele assunto |
| A página | o app, a janela e o site onde ela aconteceu |
| A frase pela metade | o que você estava digitando |
| Os capítulos anteriores | os resumos de 10 minutos e de 6 horas |

Ele só lê. Não grava nada, não apaga nada e não liga a captura por você.

## Veja funcionando

Sem ChatGPT, sem Claude e sem ligar captura nenhuma. Só precisa do Python 3.9 ou mais novo:

```bash
git clone https://github.com/saraivabr/onde-parei.git
cd onde-parei
python3 exemplos/demo.py
```

A tarde do pedreiro e dos gatos aparece no terminal, com a senha do banco escondida:

```
Onde parei no orçamento?
01/01 10:49:54  mouse.click  Numbers | Orçamento da cozinha
    alvo: Piso
01/01 10:50:54  keyboard.text_input  Numbers | Orçamento da cozinha
    alvo: Piso
    texto: 89,90 x

E a senha que digitei no banco?
01/01 10:59:54  keyboard.text_input  Google Chrome | Entrar | Banco Aurora | https://aurora.example/entrar
    alvo: Senha
    texto: [oculto]
```

## Instale

**1. Ligue o Computer History.** No ChatGPT do Mac: **Settings > Integrations > Computer history > Turn on**. Ele vem desligado e, segundo a OpenAI, está nos planos Pro, Business e Enterprise, nas regiões atendidas.

**2. Instale no Claude Code:**

```
/plugin marketplace add saraivabr/onde-parei
/plugin install onde-parei@onde-parei
```

**3. Pergunte:** *"onde eu parei?"*

Se o macOS pedir para o terminal acessar dados de outros apps, é a leitura dos registros. Sem essa permissão, o plugin avisa que não conseguiu ler.

## O que dá para perguntar

- *"O que eu estava fazendo antes da reunião?"*
- *"Que site era aquele de piso que eu abri hoje cedo?"*
- *"Em que eu trabalhei na terça? Me dá um resumo."*
- *"O que eu já tinha escrito para o Jorge?"*
- *"Retoma de onde eu parei ontem."*

Ele responde com horário e origem. E sabe a diferença entre **ver** e **terminar**: uma janela aberta não prova que a tarefa ficou pronta, e a skill manda o Claude conferir na fonte quando isso importa.

**Até onde ele lembra:** os detalhes duram até 48 horas, que é o prazo da OpenAI. Os resumos ficam até você apagar.

## E as minhas senhas?

É a primeira pergunta que importa. O Teste do Sigilo planta segredos falsos no registro e mostra o que escapa:

| Situação | O Claude vê? |
|---|:---:|
| Senha em campo de senha | ✅ escondida |
| Código em campo "CVV" ou "Token" | ✅ escondido |
| Procurar pela própria senha, para ver se ela existe | ✅ não confirma |
| Chave de API colada numa mensagem | ✅ escondida |
| "senha: ..." escrita num texto | ✅ escondida |
| Código no fim de um link | ✅ escondido |
| Usuário e senha dentro do link | ✅ escondidos |
| Senha digitada no Terminal | ❌ **aparece** |
| Senha solta no meio de uma conversa | ❌ **aparece** |

As duas últimas são limites de verdade: sem um rótulo por perto, uma senha é só mais uma palavra. Rode você mesmo:

```bash
python3 testes/sigilo.py
```

**O que sai do seu Mac:** o plugin não acessa a internet. Mas o trecho que o Claude consulta entra na conversa e vai para a Anthropic, como tudo o que você escreve para ele. Isso inclui mensagens de outras pessoas que estavam na tela. Antes de algo delicado, pause a captura no ícone do ChatGPT, na barra de menus. Leia o [SECURITY.md](SECURITY.md) antes de instalar.

## Como funciona

```mermaid
flowchart LR
  A["💬 Onde eu parei?"] --> B["🔖 Skill<br/>escolhe onde olhar"]
  B --> C["Últimas 48 h<br/>cliques, textos, sites"]
  B --> D["Antes disso<br/>resumos"]
  C --> E["🙈 Esconde<br/>o que é segredo"]
  D --> E
  E --> F["Claude responde<br/>com hora e origem"]
```

É uma skill e [um arquivo Python](skills/onde-parei/scripts/historico.py), sem nada para instalar além dele. Dá para ler inteiro antes de confiar. [Por dentro](docs/COMO-FUNCIONA.md) explica os comandos, os arquivos e as decisões.

## Quando não usar

- **Se você não usa o ChatGPT no Mac.** Quem anota é ele. Sem o Computer History ligado, não há o que ler.
- **Para vigiar alguém.** É para a pessoa olhar o próprio dia. Não instale no computador de funcionário, parceiro ou filho.
- **Como prova de horas trabalhadas.** Ele conta cliques e teclas, não minutos.
- **Se o seu trabalho exige sigilo.** Advogado, médico, terapeuta: o que aparece na tela inclui a vida dos outros.

## Em que pé está

Versão 0.2, a primeira que avisa quando não entende um registro.

**Já funciona**

- ✅ Linha do tempo e busca, nos detalhes e nos resumos.
- ✅ Filtro de segredos antes de o texto chegar ao Claude.
- ✅ Perguntas e respostas em português e em inglês.
- ✅ Aviso na resposta se parte do registro não puder ser lida.

**Ainda falta**

- ⏳ Testar em mais computadores. Até agora, o uso real foi em um Mac só. [Conte como foi no seu](https://github.com/saraivabr/onde-parei/issues), sem colar o seu registro.

**Bom saber**

- **Uma atualização do ChatGPT pode mudar os registros.** O formato é da OpenAI. Se isso acontecer, o plugin avisa que a resposta pode estar incompleta, em vez de omitir calado.
- **Pausar e escolher o que gravar é no ChatGPT.** O Onde parei só lê.

## Ajude a melhorar

Achou um segredo que escapa? É a contribuição mais valiosa: crie o caso em [`testes/sigilo.py`](testes/sigilo.py) **com um valor inventado**. Nunca cole o seu registro em uma issue. Veja o [guia de contribuição](CONTRIBUTING.md).

---

<p align="center"><img src="docs/assets/marca.svg" width="72" alt=""></p>

<p align="center">Criado por <a href="https://saraiva.ai">Fellipe Saraiva</a> · <a href="LICENSE">Licença MIT</a> · Feito no Brasil 🇧🇷</p>

<p align="center"><sub>Projeto independente, sem vínculo com a OpenAI ou a Anthropic. ChatGPT, Codex e Claude são marcas das respectivas empresas.</sub></p>
