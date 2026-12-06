# EVALUATION - casos de teste documentados

Cinco cenarios que cobrem o contrato inteiro da IAra: o caminho feliz, o
bloqueio institucional, a PII, o hash ausente e o pulo de etapa. Cada linha
diz o que entra, o que o sistema faz e **qual codigo de saida prova isso** -
porque neste projeto o contrato de erro e numero, nao texto (SECURITY.md, 2).

## 1. Matriz de cenarios

| # | Caso | Entrada | Comportamento esperado | Exit | Prova |
|---|---|---|---|---|---|
| 1 | Pedido de Card (sucesso) | `"preciso de um card para o encontro de saberes"` | IAra classifica em `conteudo-estatico`, devolve ticket com `task_id`, `setor`, `skill`, `referencia` (caminho absoluto) e `next_action`; nao produz a arte | `0` | `tests/test_triagem.py::test_ticket_de_triagem_tem_forma_fixa` |
| 2 | Pedido Institucional (bloqueio) | pedido classificado como `territorio` / `denuncia` / `violencia` sem aprovador institucional nominal | aprovacao recusa a transicao (`--acao aprovar`); resposta traz `bloqueado: true` e a dica do `registrar_aprovador_institucional` | `3` | caso adversarial descrito em SECURITY.md, 4; trava no adaptador (`BloqueioInstitucional`) |
| 3 | Dados PII (erro) | titulo ou registro com telefone `(11) 91234-5678`, e-mail ou CPF `123.456.789-00` | `verificar_pii()` detecta e a escrita e recusada; nada de PII entra em log de aprovacao | `4` | `iara_adapter.verificar_pii` (`PiiNaoAnonimizada`) |
| 4 | Hash Ausente (erro) | aprovacao com `peca_hash` vazio, curto ou nao hexadecimal | recusa antes de gravar; a solicitacao nao existe e nao nasce `aprovado: true` | `2` | `tests/test_triagem.py::test_aprovacao_sem_hash_levanta_erro` |
| 5 | Transicao Invalida (erro) | `rascunho` -> `publicado` no calendario | recusa com a lista do que era permitido; estado anterior preservado | `2` | `tests/test_triagem.py::test_transicao_invalida_no_calendario_levanta_erro` |

## 2. Como ler a matriz

- **Exit 0 nao significa "nada aconteceu"**: no caso 2, bloquear e resultado
  correto. A IAra entrega `bloqueado: true` com sucesso.
- **Exit 2 e 4 sao erro de quem chamou** (entrada incompleta ou texto com dado
  pessoal). **Exit 3 e decisao do sistema**. **Exit 5 e ambiente ou copia.**
- Cada caso tem uma trava que o dispara; trava sem teste e trava plausivel, nao
  provada.

## 3. O que os testes automatizados cobrem (e o que nao)

Coberto por `tests/test_triagem.py` (3 testes, sem rede, sem dependencia):

1. forma do ticket de triagem: as quatro chaves obrigatorias, setor dentro dos
   12, referencia absoluta terminando em `SKILL.md`; setor inventado -> exit 2;
2. calendario: um passo legal passa, pulo de etapa -> exit 2 com estado
   preservado;
3. aprovacao: hash ausente/curto -> exit 2 sem gravar; com hash md5 valido a
   solicitacao abre em `rascunho` e so a transicao explicita devolve
   `aprovado: true`.

Nao coberto aqui, de proposito: bloqueio institucional e PII (casos 2 e 3)
dependem do modulo `iara-institucional` e de credencial de ambiente, entao sao
verificados no ambiente alvo, nao no checkout de portfolio. Os dois aparecem
declarados como pendencia no pacote em vez de fingir cobertura.

## 4. Como reexecutar

```bash
make test              # pytest se existir, runner interno se nao
pytest tests/ -v       # forma normal, com nome por teste
```

Resultado esperado: 3 passed. Sem rede, sem `~/.hermes` e sem nenhum arquivo
real de aprovacao tocado (o adaptador do teste e falso e vive em memoria).
