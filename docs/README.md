# docs/ - evidencias visuais de operacao

Espaco reservado para evidencias visuais de operacao na VPS (screenshots do
terminal, logs de aprovacao e dashboard de metricas). Serao inseridas quando o
sistema estiver em producao.

## Por que a pasta esta vazia (e por que isso e honesto)

O kit foi construido no Chromebook e entregue ao desenvolvedor do etnias.site em
05/11/2026. O ambiente local registrou **zero eventos de producao** - ele era a
bancada, nao a redacao. Print de tela "de operacao" produzido antes da operacao
existir seria encenacao, e portfolio que encena prova nao serve para avaliar.

Enquanto nao houver operacao real, a prova deste repositorio e outra, e ela esta
nos testes: `make test` (3 testes de contrato) e `make check` (integridade).

## Convencao de nome (quando as imagens chegarem)

```
docs/
|-- 01-terminal-aprovacao.png     pedido -> aprovado com hash e nome
|-- 02-dashboard-metricas.png     metrica D+1 / D+7 de peca publicada
|-- 03-log-publicacao.png         log com hash conferido contra a aprovacao
|-- 04-fluxo-completo.gif         calendario andando um passo por vez
`-- 05-bloqueio-institucional.png recusa exit 3 (bloqueio e resultado)
```

Regras para qualquer imagem aqui:

1. **Sem dado pessoal.** Antes de commitar, mascarar telefone, e-mail, CPF e
   nome de pessoa retratada (PRIVACY.md, secao 3). Print de terminal pode
   conter PII de terceiro sem ninguem notar.
2. **Sem credencial.** Nada de `.env` aberto, token visivel, URL com chave.
3. **Com legenda e data.** Cada imagem entra com uma linha dizendo o que ela
   prova e quando foi capturada - prova sem data e ilustracao.
4. **PNG ou GIF**, nao foto de tela tirada com celular.

## O que entra no lugar disso depois

`RESULTS.md` (relatorio real de operacao: data de inicio na VPS, pecas que
passaram pelo fluxo, metricas reais, 3 maiores desafios da implantacao) e uma
secao de prova de operacao no `README.md`. O roteiro exato desse trabalho esta
salvo em `FUTURE-EVIDENCE-PROMPT.txt`, na raiz do repositorio.
