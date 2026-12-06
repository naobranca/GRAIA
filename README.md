# GRAIA - Gestão de Redes com Automação e Inteligência Artificial

**GRAIA** é o acrônimo para **G**estão de **R**edes com **A**utomação e **I**nteligência **A**rtificial. O sistema nasceu como IAra e agora consolida sua identidade como uma solução de governança e orquestração para agentes de IA.

Sistema de orquestracao de conteudo para o **etnias.site**, projeto editorial
indigena. A IAra nao produz o conteudo: ela classifica o pedido, aponta o setor
responsavel e garante que nada seja publicado sem aprovacao nominal, log de
publicacao e metrica.

Desenvolvido no PC, empacotado pelo agente SEMEA e entregue ao desenvolvedor do
projeto para operar na **VPS do etnias.site**.

---

## 1. O problema

Um projeto editorial pequeno tem um problema que parece de tempo e e de processo:
**sem porta unica de entrada, cada pedido vira uma decisao improvisada**.

Na pratica, antes da IAra, o mesmo pedido ("preciso de um card para o evento X")
podia ser atendido por qualquer sessao, em qualquer pasta, com qualquer padrao,
sem saber depois quem autorizou o que. Os sintomas sao conhecidos:

- conteudo publicado sem aprovacao registrada;
- peca institucional (territorio, denuncia, violencia) saindo como se fosse
  post comum;
- imagem de pessoa usada sem autorizacao escrita;
- impossibilidade de responder "por que essa peca saiu assim?" seis meses depois.

Em um projeto sobre pauta indigena, esses sintomas nao sao ineficiencia: sao
risco institucional e risco para as pessoas retratadas.

## 2. A solucao

Separar **quem decide o caminho** de **quem produz**, e transformar politica em
codigo:

| Camada | O que faz | Onde esta |
|---|---|---|
| Orquestracao | classifica o pedido em 1 dos 12 setores e devolve a referencia do destino | `skills/iara-triagem`, `skills/iara-referencia` |
| Persistencia | porta unica de leitura e escrita, local ou banco | `skills/iara-adapter` |
| Ciclo da peca | solicitar, pautar, revisar, aprovar, publicar, medir, relatar | 6 skills, uma por etapa |
| Governanca | bloqueio institucional, autorizacao de imagem, aprovacao com hash, PII | `iara-institucional`, `iara-aprovacao`, adapter |
| Acervo | biblioteca por ID, pesquisa, radar, escuta | 4 skills |

Resultado em uma frase: **a IAra aponta, nao copia**. Ela nunca executa o
trabalho do setor, nunca publica e nunca instala nada - e essa renuncia e o que
permite auditar cada passo.

## 3. Arquitetura em uma tela

- **13 passos** do ciclo da peca (P1 a P13), de "pedido" a "relatorio";
- **12 setores** com destinatario e saida declarados;
- **3 fronteiras de desempate** (social x atendimento, editorial x central,
  radar x marketing) - o que quebra em sistema multiagente nao e o caso obvio,
  e a fronteira;
- **1 maquina de estados** de 7 estados que anda **um passo por vez** (pular
  etapa e erro com exit 2);
- **1 contrato de saida**: JSON com setor, referencia (skill + caminho
  absoluto), status e verificacao por codigo de saida.

Detalhe completo em [ARCHITECTURE.md](ARCHITECTURE.md).

### Fluxo em um diagrama

```mermaid
flowchart LR
    P["Pedido em linguagem natural"] --> T{"IAra<br/>triagem setorial"}
    T -->|"1 dos 12 setores"| S["Setor de destino<br/>skill + caminho absoluto"]
    T -->|"institucional"| BI["Bloqueio<br/>exit 3"]
    S --> PECA["Peca produzida<br/>pelo setor"]
    PECA --> A{"Aprovacao nominal<br/>nome + peca_hash"}
    A -->|"recusa"| R["Registro recusado<br/>exit 2 / 4"]
    A -->|"aprovado"| L["Log de publicacao<br/>com hash conferido"]
    L --> M["Metrica D+1 / D+7"]
    L --> RE["Reaproveitamento<br/>acervo por ID"]

    classDef trava fill:#2b1d0e,stroke:#b84a27,color:#f0e6d2
    class T,A,BI,R trava
```

Leitura: o pedido entra uma vez, a IAra escolhe **um** setor e para; a peca so
anda para o log com nome de quem aprovou e hash do arquivo. Toda seta de recusa
sai por codigo de saida (2, 3, 4 ou 5), nunca por texto livre.

## 4. Stack

| Item | Escolha | Por que |
|---|---|---|
| Runtime | Hermes Agent (profile dedicado) | isolamento: as skills da IAra vivem num profile proprio |
| Linguagem | Python 3 (stdlib apenas) | zero dependencia para instalar na VPS do cliente |
| Persistencia | JSON local -> Supabase por configuracao | local-first: funciona sem rede e sem credencial |
| Banco (opcional) | Supabase | troca de destino numa linha de `config.json` |
| Distribuicao | `tar.gz` com `MANIFEST.yaml` + `CHECKSUMS` | integridade provavel pelo cliente |
| PDF/relatorio | pipeline proprio (md -> html -> pdf) | sem pandoc no destino |

## 5. Impacto

O que existe e pode ser conferido:

- **19 skills** de fluxo + **8 skills de producao** empacotadas;
- **17 scripts** Python, **28.368 bytes** no adapter (a porta unica);
- **kit `etnias-iara-v1.0.tar.gz`**: 9,3 MB, sha256 conferido, entregue ao
  desenvolvedor do etnias.site em 05/11/2026 com registro de entrega;
- **governanca transplantada** para outro dominio (brecho Pexinxavel) com
  10 de 10 casos de teste aprovados e zero dependencia funcional do original;
- **acervo**: 50 MB de PDFs indexados com procedencia, 9,4 MB de design kit,
  52 MB de aula gravada, mapa mental interativo.

Declaracao honesta do mesmo pacote: o ambiente local registrou **zero eventos de
producao** - ele era a bancada, nao a redacao. O sistema foi desenhado para
operar no servidor do projeto.

## 6. Como rodar rapidamente

```bash
# 1. descompactar e conferir integridade
tar -xzf etnias-iara-v1.0.tar.gz
cd etnias-iara-v1.0 && sha256sum -c CHECKSUMS

# 2. instalar skills e skills-base
cp -r skills/* ~/.hermes/skills/
cp -r skills-base/* ~/.hermes/skills/

# 3. dados e scripts
mkdir -p ~/.hermes/scripts ~/.hermes/iara-data
cp -r scripts/* ~/.hermes/scripts/
cp -r data/* ~/.hermes/iara-data/

# 4. provar que o adapter responde (deve dizer storage: local)
python3 -c "
import sys, os
sys.path.insert(0, os.path.expanduser('~/.hermes/skills/iara-adapter/scripts'))
import iara_adapter as ia
print(ia.estado())"
```

Para trocar o destino dos dados, editar **um** arquivo
(`~/.hermes/iara-data/config.json`):

```json
{"storage": "supabase", "version": "1"}
```

Enquanto o modulo do banco nao existir, a resposta e `NeedsInstall` (exit 5).

## 7. Estrutura deste repositorio

```
IARA-PORTFOLIO-LEGADO/
|-- README.md              este arquivo (problema, solucao, stack, impacto)
|-- ARCHITECTURE.md        documento de legado: arquitetura, fluxo, 19 skills, transferencia
|-- DECISIONS.md           ADRs: por que apontar e nao copiar, por que local-first, por que 12 setores
|-- REUSE-GUIDE.md         como transplantar o fluxo para outro projeto (caso PLUMA)
|-- SECURITY.md            exit codes 2/3/4/5, hash, bloqueio institucional, o que nunca versionar
|-- GITHUB-SETUP.md        arvore ideal, .env.example, licenca MIT
|-- PRIVACY.md             governanca de dados e LGPD: local-first, PII, escuta
|-- EVALUATION.md          5 cenarios de teste com comportamento e exit esperado
|-- DEMO.md                teste de fumaca em 2 minutos (sem rede, sem chave)
|-- AGENT-CARD.yaml        cartao do agente: tipo, governanca, seguranca, owner
|-- AGENTS.md              guia para agentes de IA: regras de ouro, comandos, estados
|-- CONTRIBUTING.md        como propor mudanca sem afrouxar trava
|-- CHANGELOG.md           historico versionado (Keep a Changelog)
|-- FUTURE-EVIDENCE-PROMPT.txt  roteiro salvo para inserir prova de operacao real
|-- LICENSE                MIT para o codigo (acervo tem direitos proprios)
|-- Makefile               atalhos: setup / test / check / demo / clean
|-- .github/
|   `-- workflows/
|       `-- tests.yml     CI: pytest + make check a cada push e pull request
|-- .env.example           chaves VAZIAS (nenhuma credencial versionada)
|-- .gitignore             segredos, dados locais, modelos, lixo de Python
|-- docs/
|   `-- README.md         espaco reservado para prints e GIFs de operacao
|-- tests/
|   `-- test_triagem.py    3 testes de contrato: ticket, transicao, hash
`-- LEGADO-IARA-COMPLETO.pdf   os seis anteriores consolidados
```

O que cada arquivo novo responde:

- **LICENSE** - pode usar, com que condicao, e onde a licenca termina (o acervo);
- **.env.example** - quais variaveis existem, sem nenhum valor real;
- **Makefile** - `make setup` instala, `make test` prova, `make check` confere hash;
- **AGENT-CARD.yaml** - identidade legivel por maquina (nome, tipo, governanca,
  seguranca, owner);
- **EVALUATION.md** - a matriz dos 5 cenarios com exit code esperado;
- **DEMO.md** - o caminho mais curto para ver o sistema recusar o que deve;
- **tests/** - as travas com teste que as dispare;
- **PRIVACY.md** - como o sistema trata dado pessoal: local-first sem telemetria,
  trava de PII (exit 4) e anonimizacao na escuta;
- **.github/workflows/tests.yml** - CI que roda `make test` e `make check` a cada
  push e pull request (sem secret, sem chave);
- **docs/** - espaco reservado para as evidencias visuais de operacao na VPS;
- **FUTURE-EVIDENCE-PROMPT.txt** - o roteiro salvo para inserir prova real de
  operacao quando ela existir.

## 8. Status e limites (leia antes de citar este projeto)

- O ciclo de desenvolvimento esta **concluido** (05/11/2026, cerca de 4 horas
  de construcao, empacotamento e entrega no mesmo dia).
- A **operacao** foi desenhada para o ambiente alvo (VPS do etnias.site); o
  Chromebook foi a bancada.
- **8 pendencias tecnicas** viajam declaradas no kit (as do PEC 18.2:
  auto-aprovacao, timeout, rate limit, hash chain, exit codes, campo Fonte,
  rastro institucional e `--peca-id`). Pendencia declarada e informacao.
- O documento **nao** afirma medicao do servidor: afirma handover provado
  (pacote, hash, registro de entrega) e desenho verificado.
- **Dado pessoal**: o tratamento esta declarado em [PRIVACY.md](PRIVACY.md) -
  local-first, sem telemetria, PII crua recusada com exit 4 e escuta so em
  agregado. Nao ha certificacao nem auditoria externa; o documento diz o que o
  codigo faz, nao o que se promete.

Licenca: MIT para o codigo. O acervo (PDFs de terceiros, fotos, design kit,
vozes) tem direitos proprios e **nao** esta coberto pela licenca do codigo.
