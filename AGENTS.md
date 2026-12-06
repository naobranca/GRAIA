# AGENTS.md - guia para agentes de IA neste repositorio

Este arquivo e para quem chega sem contexto: Hermes, Claude Code, Cursor,
Copilot, qualquer agente. Leia antes de tocar em qualquer coisa. O projeto tem
regras que **nao sao estilo, sao trava** - e elas existem porque o conteudo e de
um projeto indigena, onde erro tem consequencia para pessoas.

## 1. O que e este repositorio

Documentacao de legado + artefatos de entrega da **IAra**, orquestrador setorial
do etnias.site. Nao e uma aplicacao que roda sozinha: e o registro de um sistema
construido, empacotado e entregue. A IAra **aponta, nao copia** - ela classifica
o pedido, devolve o setor de destino e garante aprovacao nominal, log e metrica.

Camadas, em ordem de leitura:

| Arquivo | Papel |
|---|---|
| `README.md` | problema, solucao, stack, impacto, como rodar |
| `ARCHITECTURE.md` | 13 passos do ciclo, 12 setores, 3 fronteiras de desempate |
| `SECURITY.md` | exit codes, regra do hash, bloqueio institucional, PII |
| `EVALUATION.md` | 5 cenarios com comportamento e exit esperado |
| `DEMO.md` | teste de fumaca em 2 minutos |
| `AGENT-CARD.yaml` | identidade do agente legivel por maquina |
| `DECISIONS.md` | ADRs (por que apontar e nao copiar, por que local-first) |
| `REUSE-GUIDE.md` | como transplantar o fluxo para outro projeto |

## 2. Regras de ouro (nao negociaveis)

1. **Nunca copie skills. Referencie por caminho.**
   Duas copias da mesma skill divergem na primeira correcao, e a partir dai
   ninguem sabe qual e a verdade. O destino se aponta com caminho absoluto -
   `skill` + `referencia` no ticket. Copiar e o jeito silencioso de quebrar a
   auditoria.

2. **Sempre passe pelo `iara_adapter`.**
   Nenhuma skill, script ou agente escreve direto em JSON, banco ou API. O
   adapter e a porta unica: e onde moram a regra do hash, o bloqueio
   institucional, o guarda de PII e a escrita atomica. Furar o adapter fura as
   quatro travas de uma vez.

3. **Nao publique, nao instale, nao produza conteudo de setor.**
   A IAra aponta. Quem produz e o setor. Quem publica e o fluxo do canal, com
   `iara-log-publicacao` e hash conferido.

4. **Sem credencial no repositorio.**
   Nada de `.env`, token, `state.db`, chave de API, modelo de voz. O kit de
   entrega viaja sem esses arquivos. Se algo pede `.env` "so para testar", o
   pedido esta errado.

5. **Nao reescreva comportamento aprovado.** Texto dos `.md` originais so
   recebe adicao, nunca mudanca de essencia.

## 3. Comandos

```bash
make test      # 3 testes de contrato: ticket, transicao, hash
make check     # integridade: sha256sum -c CHECKSUMS (se existir)
make demo      # fumaca do adapter: deve dizer storage: local
make setup     # instala skills/scripts no profile e cria config.json local
python3 tests/test_triagem.py   # sem pytest: mesmo conjunto, mesmo assert
```

`make test` usa pytest quando existe; senao cai no runner interno do proprio
arquivo. Resultado esperado: 3 passed.

## 4. Arquitetura em um aviso

O calendario editorial e uma **maquina de estados de 7 estados** que anda
**um passo por vez**:

```
rascunho -> revisao -> aprovado -> agendado -> publicado -> reaproveitado
                    \-> reprovado (terminal)
```

Pular etapa (`rascunho -> publicado`) nao e aviso: e **exit 2**, com a lista do
que era permitido. E de proposito - a regra mora em um lugar so, no adapter, e
nao se duplica em skill. Se voce "consertar" isso liberando a transicao, quebrou
a auditoria do projeto inteiro.

## 5. Contrato de erro (leia numero, nao texto)

| Exit | Significado |
|---|---|
| `0` | sucesso (bloqueio como resultado tambem e 0) |
| `2` | entrada invalida: pulo de etapa, hash invalido, aprovador vazio |
| `3` | bloqueio institucional (decisao do sistema, nao falha) |
| `4` | PII crua (telefone/email/CPF) ou registro ausente |
| `5` | integridade/dependencia: hash divergente, supabase sem modulo |

Nunca trate `3` como bug. Nunca transforme `2` em sucesso silencioso.

## 6. Antes de propor mudanca

- Rode `make test`. Se quebrou, o problema e seu.
- Nao adicione dependencia de rede: o adapter nao importa `requests`, `urllib`,
  `socket`. Local-first e requisito, nao preferencia.
- Teste novo entra em `tests/`, com o mesmo estilo (assert puro, adaptador
  falso, nada tocando `~/.hermes/iara-data`).
- Documente a decisao em `DECISIONS.md` se mudar arquitetura.
- Pendencia declarada e informacao; pendencia escondida e incidente.
  `SECURITY.md`, secao 8, lista as 8 lacunas conhecidas - nao finja que nao
  existem.
