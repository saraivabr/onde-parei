# Como contribuir

1. Rode os três comandos. Não há nada para instalar:

   ```bash
   python3 testes/test_historico.py
   python3 testes/sigilo.py
   python3 exemplos/demo.py
   ```

2. Abra uma issue antes de uma mudança grande.
3. Mudou um comportamento? Mude ou crie um teste.

O que não muda sem uma boa conversa:

- só leitura: nada de gravar, apagar ou mudar configuração;
- nenhuma dependência e nenhum acesso à internet;
- não contornar a autenticação dos apps da OpenAI;
- nenhum dado real em teste, exemplo ou issue, nem o seu.

Um segredo que escapa vira caso em `testes/sigilo.py`, com valor inventado. Se não der para esconder, ele entra como limite conhecido e aparece no README.
