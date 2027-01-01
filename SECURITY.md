# Segurança e privacidade

## Encontrou uma falha?

Não abra uma issue pública. Use **Security → Report a vulnerability** neste repositório. Descreva com valores inventados, nunca com o seu registro.

## Antes de usar

- **O registro é sensível.** Ele guarda o que você digitou e o que estava na tela, inclusive mensagens de outras pessoas. A OpenAI pede para desligar a captura em conversas, a menos que os outros tenham concordado antes.
- **O que o Claude consulta sai do Mac.** O script não acessa a internet, mas a saída dele entra na conversa e segue para a Anthropic.
- **O filtro reduz, não garante.** Ele esconde campos com nome de senha, chaves em formatos conhecidos e os parâmetros dos links. Uma senha no Terminal ou solta em uma conversa passa. Rode `python3 testes/sigilo.py` para ver os limites.
- **O texto registrado pode tentar dar ordens.** Um site malicioso pode ter escrito algo para enganar a IA. A skill manda o Claude tratar tudo como evidência, mas isso não é uma trava. Mantenha as permissões do Claude Code ligadas.
- **Os arquivos não são criptografados pelo Computer History.** Outros programas do seu usuário podem conseguir ler os resumos. Isso vale com ou sem este plugin.

## Para gravar menos

No ChatGPT do Mac, em **Settings > Computer history**:

- **Permissions** exclui apps e sites, como banco, saúde e mensagens;
- **Pause** interrompe a captura, também pelo ícone na barra de menus;
- **History** apaga os últimos 10 minutos, a última hora, o último dia ou tudo.

## O que o plugin não faz

Não grava, não apaga, não pausa, não muda configurações e não tenta passar pela autenticação do servidor da OpenAI.
