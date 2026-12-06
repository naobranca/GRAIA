# CHANGELOG

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).
Versionamento [SemVer](https://semver.org/lang/pt-BR/).

Regra do projeto: toda entrada descreve **o que foi provado**, nao o que se
pretendia. Pendencia entra declarada, com o numero dela.

## [Unreleased]

Nada em desenvolvimento. As 8 pendencias deferidas do PEC 18.2 (auto-aprovacao,
timeout de aprovacao, rate limit, hash chain, granularidade de exit codes,
campo `Fonte` obrigatorio, rastro institucional completo, `--peca-id` em todos
os comandos) seguem abertas e estao listadas em `SECURITY.md`, secao 8.

## [1.0.1] - 2026-11-18

Infraestrutura de repositorio: teste automatico no GitHub, governanca de dados
declarada e lugar reservado para as evidencias de operacao.

### Adicionado

- `PRIVACY.md` - Politica de Privacidade e Governanca de Dados (LGPD):
  local-first sem telemetria, superficie minima de dado (5 bases, com os campos
  de cada uma), trava de PII (`verificar_pii`: telefone, e-mail, CPF -> exit 4,
  nada gravado), anonimizacao da escuta antes de contar (mensagens nao sao
  gravadas, so agregado), retencao e descarte por comando explicito, o que vai
  para terceiro quando `storage=supabase` e o que este documento NAO cobre.
- `.github/workflows/tests.yml` - GitHub Actions em `ubuntu-latest`, Python
  3.10: checkout, `make test`, `make check` e um passo que falha se aparecer
  padrao de credencial no repositorio. Sem secret, sem chave, sem rede alem do
  proprio runner.
- `docs/README.md` - pasta de evidencias visuais, com a convencao de nome das
  imagens futuras e as regras (sem PII, sem credencial, com legenda e data).
- `FUTURE-EVIDENCE-PROMPT.txt` - roteiro salvo, em texto, para inserir prova
  real de operacao (prints, `RESULTS.md`) quando o sistema estiver em producao.
- `README.md` - arvore da secao 7 com os quatro novos itens e, na secao 8,
  aviso apontando para `PRIVACY.md`.

### Verificado

- `tests.yml` parseado como YAML; nomes de passo sem dois-pontos solto (o
  validador recusou na primeira tentativa e o texto foi corrigido).
- Nenhuma chave de API no workflow: a unica variavel de ambiente e a versao do
  Python.
- `make test` continua verde: 3 testes, 0 falha, exit 0.

### Notas

- A pasta `docs/` viaja vazia de proposito: print de operacao antes da operacao
  existir seria encenacao. A prova atual do repositorio e o teste.
- O texto do prompt futuro foi salvo **literal**, com acentos: e copia do
  pedido, nao documento novo.

## [1.0.0] - 2026-11-18

Fechamento do repositorio de portfolio: os documentos de legado passam a
conviver com os artefatos que provam o sistema (teste, matriz de avaliacao,
demo, cartao de agente e governanca de contribuicao).

### Adicionado

- `LICENSE` - MIT para o codigo, com escopo explicito: o acervo (PDFs de
  terceiros, fotos, design kit, vozes) tem direitos proprios e nao entra.
- `.env.example` - as variaveis do sistema com valor vazio; nenhuma credencial
  versionada.
- `Makefile` - `setup`, `test`, `check`, `demo`, `clean`.
- `AGENT-CARD.yaml` - identidade do agente (tipo, governanca, seguranca, owner,
  12 setores, exit codes).
- `EVALUATION.md` - matriz de 5 cenarios: card (exit 0), institucional (3), PII
  (4), hash ausente (2), transicao invalida (2).
- `DEMO.md` - teste de fumaca sem rede, sem chave e sem banco.
- `tests/test_triagem.py` - 3 testes de contrato: forma do ticket, pulo de
  etapa no calendario, aprovacao sem `peca_hash`. Rodam com pytest ou direto
  com `python3`, contra adaptador falso em memoria.
- `AGENTS.md` - guia para agentes de IA: regras de ouro, comandos, maquina de
  estados e contrato de erro.
- `.gitignore` - segredos, dados locais, artefatos de modelo, lixo de Python.
- `CONTRIBUTING.md` - como propor mudanca sem quebrar as travas.
- Diagrama Mermaid do fluxo no `README.md` (Pedido -> IAra -> Setor ->
  Aprovacao -> Log) e os novos arquivos na arvore da secao 7.

### Verificado

- `python3 tests/test_triagem.py` -> 3 testes, 0 falhas, exit 0.
- `AGENT-CARD.yaml` parseado (12 setores, 3 itens de seguranca).
- `make check` avisa quando `CHECKSUMS` nao esta no checkout (ele acompanha o
  pacote `.tar.gz`) em vez de falhar em silencio.

### Notas

- Nenhum documento de legado teve sua essencia alterada; as mudancas no
  `README.md` sao aditivas.
- O ambiente local segue com **zero eventos de producao** registrados: ele era
  a bancada. A operacao foi desenhada para a VPS do etnias.site.

## [0.9.0] - 2026-11-05

Entrega do kit `etnias-iara-v1.0.tar.gz` (9,3 MB, sha256 conferido) ao
desenvolvedor do etnias.site, com registro de entrega no mesmo dia. Cerca de 4
horas de construcao, empacotamento e handover.

### Incluido no kit

- 19 skills de fluxo + 8 skills de producao; 17 scripts Python; adapter com
  28.368 bytes (a porta unica).
- Governanca transplantada para o brecho Pexinxavel: 10 de 10 casos de teste
  aprovados, zero dependencia funcional do original.
- Documentos de legado: `ARCHITECTURE.md`, `DECISIONS.md`, `SECURITY.md`,
  `REUSE-GUIDE.md`, `GITHUB-SETUP.md`, consolidados em
  `LEGADO-IARA-COMPLETO.pdf`.

### Excluido de proposito

- `.env`, tokens, chaves de API, `state.db`, memoria de sessao, modelos de voz e
  dado de cliente. Sao essas exclusoes que transformam um backup em entrega.
