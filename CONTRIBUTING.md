# CONTRIBUTING - como propor mudanca sem quebrar as travas

Contribuicao bem-vinda em codigo, teste, documentacao e traducao de ideia. O
que este repositorio nao aceita e mudanca que **afrouxe uma trava** para fazer
teste passar.

## 1. Antes de escrever codigo

1. Leia `AGENTS.md` (regras de ouro) e `SECURITY.md` (exit codes e o que nunca
   versionar). Sao 10 minutos e evitam retrabalho.
2. Rode a suite: `make test`. Se ja falha antes de voce, avise na issue.
3. Mudanca de arquitetura (novo setor, novo estado, novo destino de storage) se
   discute antes, em issue, com a alternativa recusada. O porque entra em
   `DECISIONS.md` - ADR curto, uma pagina, com a opcao descartada.

## 2. Ambiente

Requisito: Python 3.9+ (stdlib). Nada de rede, nada de credencial.

```bash
git clone <url-do-repositorio> iara && cd iara
make test          # 3 testes, sem dependencia externa
make demo          # opcional: exige as skills instaladas no profile
```

`pytest` e opcional: os testes rodam com `python3 tests/test_triagem.py`
quando ele nao existe. Se instalar, `pytest tests/ -q` deve dar `3 passed`.

## 3. Regras de codigo

- **Porta unica**: escrita passa pelo `iara_adapter`. PR que grava JSON, abre
  arquivo do acervo ou chama API direto e recusado, por mais que funcione.
- **Sem rede no adapter**: nada de `requests`, `urllib`, `socket`,
  `http.client`. Local-first e requisito de operacao, nao gosto pessoal.
- **Sem dependencia nova** para o que a stdlib resolve. O destino e uma VPS de
  projeto pequeno, sem equipe de plantao.
- **Exit code nao se inventa**: 0/2/3/4/5 estao definidos em `SECURITY.md`.
  Codigo novo que precisa de codigo novo abre ADR antes.
- **Texto para humano em ASCII puro**, com acento so onde o documento original
  ja usa. Evita mojibake no terminal do cliente.
- **Nao copie skill**: referencie por caminho absoluto (ver `AGENTS.md`, 2.1).

## 4. Teste novo (obrigatorio junto com a trava)

Toda trava nova entra com teste que a dispare - senao ela e plausivel, nao
provada. Padrao de `tests/test_triagem.py`:

- adaptador **falso** em memoria (nunca escrever em `~/.hermes/iara-data`);
- assert puro, sem fixture exotica;
- um caso feliz e um caso de recusa por teste;
- nome do teste diz o que ele prova (`test_aprovacao_sem_hash_levanta_erro`),
  nao o que ele chama.

Cenario novo de avaliacao tambem entra em `EVALUATION.md`, na matriz, com o
exit esperado e qual teste prova.

## 5. Commit e pull request

Mensagem no imperativo, escopo curto, corpo com o porque:

```
adapter: recusa hash divergente no log de publicacao

Antes, publicacao com solicitacao_id aceitava qualquer hash. Agora confere
contra a aprovacao e devolve exit 5 com motivo divergencia_hash.
Teste: test_publicacao_hash_divergente (novo).
```

Checklist do PR:

- [ ] `make test` verde (3 passed ou mais)
- [ ] trava nova tem teste e linha em `EVALUATION.md`
- [ ] nenhum `.env`, token, `state.db`, `*.safetensors` no diff
- [ ] documentacao afetada atualizada (`README`, `AGENTS`, `SECURITY`)
- [ ] nenhum documento de legado teve a essencia reescrita
- [ ] `CHANGELOG.md` com a entrada em `[Unreleased]`

## 6. Reportar problema

Bug de trava (algo que deveria ter sido barrado e passou) e **incidente de
processo**, nao so bug: descreva o que aconteceu, qual trava deveria ter pego e
qual teste adversarial passa a existir. Ver `SECURITY.md`, secao 10.

Nao abra issue publica com dado pessoal, print de telefone, e-mail ou CPF, nem
com imagem de pessoa sem autorizacao escrita. Mascare antes.

## 7. Licenca

Ao contribuir voce concorda em licenciar sua contribuicao sob a MIT deste
repositorio (`LICENSE`). O acervo citado nos documentos continua com os direitos
dos titulares e nao entra no escopo da licenca.
