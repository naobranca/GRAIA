# DEMO - veja a IAra funcionando em 2 minutos

Sem servidor, sem chave de API, sem banco, sem rede. O teste de fumaca usa
apenas Python 3 (stdlib) e roda em qualquer maquina.

## 1. Rodar os testes de contrato

```bash
cd IARA-PORTFOLIO-LEGADO
make test
```

Se prefere sem Makefile e sem instalar nada:

```bash
python3 tests/test_triagem.py
```

Saida esperada:

```
ok     test_aprovacao_sem_hash_levanta_erro
ok     test_ticket_de_triagem_tem_forma_fixa
ok     test_transicao_invalida_no_calendario_levanta_erro

3 teste(s), 0 falha(s)
```

Com pytest instalado (`pip install pytest`), o mesmo conjunto roda como
`pytest tests/ -q` -> `3 passed`.

## 2. Ler a saida como o sistema le

Cada teste prova uma trava, nao um caminho feliz:

| Teste | O que prova |
|---|---|
| `test_ticket_de_triagem_tem_forma_fixa` | todo pedido sai como ticket com `task_id`, `setor`, `skill`, `referencia`; setor fora dos 12 nao vira ticket (exit 2) |
| `test_transicao_invalida_no_calendario_levanta_erro` | a maquina de 7 estados anda **um** passo; `rascunho -> publicado` e recusado (exit 2) sem estragar o estado |
| `test_aprovacao_sem_hash_levanta_erro` | sem `peca_hash` hex de 32+ caracteres nao existe aprovacao (exit 2); com hash, a solicitacao abre em `rascunho` e so a transicao explicita vira `aprovado: true` |

## 3. Ver a porta unica responder (opcional)

Se as skills estiverem instaladas em `~/.hermes/skills` (README, secao 6):

```bash
make demo
```

Saida esperada: um JSON com `"storage": "local"` e a contagem de linhas de
`aprovacoes`, `publicacoes`, `metricas`, `calendario` e `biblioteca`. Esse JSON
e o mesmo que viaja em todo ticket da IAra.

## 4. Onde olhar depois

- `ARCHITECTURE.md` - 13 passos do ciclo, 12 setores, 3 fronteiras de desempate;
- `SECURITY.md` - exit codes 2/3/4/5, regra do hash, bloqueio institucional;
- `EVALUATION.md` - os 5 cenarios com comportamento e exit esperados;
- `AGENT-CARD.yaml` - o cartao do agente (tipo, governanca, seguranca, owner).

## 5. O que esta demo NAO prova

Nao ha rede, banco nem credencial: o teste roda contra um adaptador falso com o
mesmo contrato. O bloqueio institucional e a verificacao de PII dependem do
modulo `iara-institucional` e sao verificados no ambiente alvo (VPS do
etnias.site). Esta declarado em `EVALUATION.md`, secao 3 - pendencia declarada
e informacao.
