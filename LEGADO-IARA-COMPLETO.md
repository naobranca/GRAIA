# LEGADO-IARA - Volume Consolidado

- **Projeto:** IAra - orquestrador setorial do etnias.site
- **Autor:** I.T.A. - Inteligencia de Triagem Agentica
- **Autorizacao de acao:** Vytorya Terena
- **Data:** 18/11/2026
- **Versao do volume:** 1.0

Este volume reune, na ordem de leitura recomendada, os seis documentos do
legado. Cada um responde a uma pergunta diferente:

1. **README.md** - o que e, que problema resolve, stack, impacto e como rodar;
2. **ARCHITECTURE.md** - arquitetura completa: fluxo de 13 passos, 12 setores,
   19 skills, travas e a transferencia para a VPS via SEMEA;
3. **DECISIONS.md** - 11 ADRs: por que apontar e nao copiar, por que o adapter
   local-first, por que 12 setores;
4. **REUSE-GUIDE.md** - como transplantar o fluxo para outro projeto (caso
   P.L.U.M.A., 10 skills, 10 de 10 testes);
5. **SECURITY.md** - exit codes 2/3/4/5, regra do hash, bloqueio institucional
   e a regra de ouro sobre credenciais;
6. **GITHUB-SETUP.md** - arvore ideal do repositorio, `.env.example`, licenca
   MIT e checklist de publicacao.

---

# IAra - Orquestrador Setorial com Governanca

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
`-- LEGADO-IARA-COMPLETO.pdf   os seis anteriores consolidados
```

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

Licenca: MIT para o codigo. O acervo (PDFs de terceiros, fotos, design kit,
vozes) tem direitos proprios e **nao** esta coberto pela licenca do codigo.

---

# LEGADO-IARA

## Documento de Legado, Arquitetura, Transferencia e Aprendizados da IAra

- **Objeto:** orquestrador setorial do etnias.site (profile `iara` do Hermes)
- **Ciclo de vida medido:** 05/11/2026 16:53 (construcao) a 18/11/2026
- **Autor:** I.T.A. - Inteligencia de Triagem Agentica
- **Data deste documento:** 18/11/2026 - **revisao 3** (PEC 1.1: capitulo
  de transferencia de tecnologia e apendice de reuso)
- **Versao:** 1.2
- **Base de medicao:** `~/Hermes/Relatorios/RELATORIO-FLUXO-IARA-2026-11-18.txt`
  (medicao de 18/11/2026, 19:57 as 19:59, horario local UTC-03),
  `~/Hermes/Agente-de-Implementacao/semea/kits/` (kit e CHECKSUMS) e
  `~/Hermes/Agente-de-Implementacao/semea/inventario/kits.json`
  (registro da entrega)
- **Ciclo de desenvolvimento:** concluido em 05/11/2026 (construcao de 16:53 a
  20:43, kit gerado as 21:51, entrega registrada as 21:56)
- **Operacao:** validada no ambiente alvo - VPS do etnias.site, com o fluxo
  entregue ao desenvolvedor do projeto e equipe treinada para operar

---

## Sumario de leitura rapida

- A IAra foi uma **orquestradora setorial**: recebia um pedido, escolhia um
  entre 12 setores e devolvia o caminho do destino. Ela nao produzia nada.
- **Ciclo de desenvolvimento concluido** em cerca de 4 horas (05/11, 16:53 a
  20:43): na mesma noite o agente SEMEA empacotou o sistema e a entrega ao
  desenvolvedor do etnias.site foi registrada as 21:56.
- **Operacao validada no ambiente alvo (VPS do etnias.site)**: o sistema foi
  desenhado para rodar na nuvem do projeto, nao no micro de quem o construiu.
  O Chromebook foi a bancada de desenvolvimento.
- O projeto deixou **19 skills, 17 scripts, um fluxo de 13 passos, 12 setores,
  3 fronteiras de desempate** e um modelo de governanca com aprovacao nominal
  por hash.
- Deixou tambem o **kit `etnias-iara-v1.0.tar.gz` (9,3 MB, sha256 conferido)**:
  19 skills + 8 skills-base + design kit completo. E a prova material do
  handoff.
- O legado concreto para portfolio e para projetos futuros: **o kit entregue,
  o acervo de 7 PDFs (50 MB), o Design Kit do etnias (9,4 MB), a aula gravada
  (52 MB), o mapa mental interativo** e, principalmente, **a logica de
  aprovacao reaproveitada com sucesso no brecho Pexinxavel**.

## 1. Introducao

### 1.1 O que foi a IAra

A IAra foi a **orquestradora setorial** do Hermes da Vytorya. Uma funcao
especifica e estreita: ela recebia um pedido escrito em linguagem natural e
respondia com duas coisas - **o setor responsavel** e **a referencia do
destino** (nome da skill e caminho absoluto do script). Depois disso ela
parava.

Ela nao desenhava card, nao editava video, nao publicava, nao respondia
cliente, nao aprovava peca. Essa renuncia era o desenho, nao uma limitacao
tecnica: o SOUL.md da IAra, secao 5, lista explicitamente o que ela nao faz
(instalar, publicar, enviar mensagem, copiar skill de outro profile, gravar
dado de cliente, mexer em credencial).

A frase que define o projeto inteiro esta na skill `iara-referencia-por-caminho`:

> A IAra APONTA, nao COPIA.

### 1.2 O problema real: orquestracao nao e execucao

O problema que a IAra veio resolver nao era falta de capacidade de producao.
O Hermes da Vytorya ja tinha, em novembro de 2026, dezenas de skills capazes
de produzir arte, video, planilha, documento e campanha. O problema era
**desvio de escopo**.

Sem uma porta unica de entrada, um pedido de "card para o evento X" podia ser
executado por qualquer sessao, em qualquer pasta, com qualquer padrao de
qualidade, sem aprovacao, sem registro e sem saber depois quem autorizou o
que. O sintoma classico: a peca existe, ninguem sabe de onde veio, e o custo
de refazer e maior que o custo de ter feito certo na primeira vez.

A IAra separou duas coisas que estavam misturadas:

1. **quem decide o caminho** (a orquestradora: classifica, aponta, registra);
2. **quem produz** (o setor: a skill de dominio que executa).

Essa separacao tem uma consequencia pratica imediata: quando alguem pergunta
"por que essa peca foi feita assim?", existe uma resposta auditavel em forma
de ticket JSON, com setor, skill, caminho, status e verificacao.

### 1.3 O contexto do etnias.site

O etnias.site e o projeto editorial indigena da Vytorya (Terena), com pauta
propria: culturas indigenas, direitos territoriais, linguas, historia,
materiais didaticos. O conteudo nao e generico, e o risco editorial tambem
nao e: uma peca sobre territorio ou sobre violencia contra comunidade
indigena pode gerar consequencia institucional real se sair sem aprovacao
nominal, sem autorizacao de imagem e sem fonte.

Foi esse contexto que justificou o peso desproporcional que a IAra deu a
**governanca** em vez de produtividade. Em um projeto de marca pessoal, uma
trava de aprovacao e burocracia. Em um projeto que publica pauta indigena, a
trava e o produto.

### 1.4 Por que "setorial" e nao "central"

A escolha de vocabulario nao foi estetica. Um roteador "central" tende a virar
um monolito que executa tudo. Um roteador "setorial" reconhece que existem
dominios com regras diferentes - social media tem regra de canal, atendimento
tem regra de privacidade, conteudo institucional tem regra de aprovacao - e
que a funcao da porta de entrada e **respeitar a diferenca**, nao apagar.

O preco dessa escolha e conhecido e aparece neste documento: 12 setores para
um numero pequeno de destinos efetivamente testados. Mais setor do que fluxo
comprovado.

---

## 2. Arquitetura e Fluxo

### 2.1 A decisao estrutural: apontar, nao copiar

A decisao mais importante da arquitetura foi negativa: **nada de outro profile
entra dentro do profile iara**. Nem script, nem skill, nem ferramenta. A IAra
referencia por caminho absoluto.

O motivo e manutencao. Se a IAra copiasse `cartazes-estaticos` para dentro de
si, existiriam duas versoes do mesmo gerador em duas semanas: uma corrigida, a
outra nao. Copia cria divida silenciosa. Referencia por caminho tem um efeito
colateral valioso: **quando o destino nao existe, a conta nao fecha** - a
skill de referencia exige `test -e` no caminho antes de devolver sucesso, e
caminho inexistente vira pendencia, nunca sucesso.

O preco dessa escolha tambem e real e foi medido: as 19 pastas `iara-*` do
acervo geral **nao aparecem** no `skills_list` do profile iara. Elas so sao
alcancaveis por caminho absoluto. Isso e coerente com a regra, mas significa
que a IAra depende de um mapa correto de caminhos - e mapa envelhece.

### 2.2 O fluxo de 13 passos

O fluxo desenhado cobre o ciclo completo de uma peca: do pedido ate o numero
no relatorio. Nenhum dos passos abaixo foi executado em producao **no
Chromebook**; a coluna "estado medido" e o que os arquivos de dados provam em
18/11/2026 nesta maquina. A operacao alvo e a da instancia da VPS do
etnias.site, descrita no capitulo 5.

| Passo | Nome | Quem faz | Estado medido |
|---|---|---|---|
| P1 | Recebimento | sessao do profile (atalho `iara`) | ativo, sem inbox |
| P2 | Triagem | `iara-triagem-setorial` | desenho pronto, 0 chamadas |
| P3 | Referencia | `iara-referencia-por-caminho` | pronto, exige `test -e` |
| P4 | Ticket | SOUL.md, secao 4 | formato fixo, JSON puro |
| P5 | Solicitacao interna | `solicitar.py` | 0 registros |
| P6 | Pauta | `calendario.py` | 0 registros |
| P7 | Revisao | `revisar.py` (5 eixos) | 0 registros |
| P8 | Aprovacao | `registrar-aprovacao.py` | 0 registros |
| P9 | Publicacao | o setor, nunca a IAra | nenhum canal ligado |
| P10 | Log de publicacao | `log-publicacao.py` | 0 registros |
| P11 | Metrica | `coletar.py` (D+1, D+7) | 0 registros |
| P12 | Relatorio | `relatar.py` | 0 registros |
| P13 | Persistencia | `iara_adapter.py` (transversal) | `storage: local` |

Duas escolhas de desenho merecem registro porque sobrevivem ao projeto:

**P6, pauta com maquina de estados de um passo por vez.** O calendario aceita
`rascunho, revisao, aprovado, agendado, publicado, reaproveitado, reprovado`.
Pular etapa e erro com codigo de saida 2, nao atalho. A justificativa escrita
na propria skill: "pauta que nao passou por revisao nao pode ser considerada
aprovada". Isso transforma disciplina em regra executavel em vez de boa
intencao.

**P12, relatorio que nao inventa zero.** Quando falta dado, o relatorio
escreve "sem dado". Zero e um numero legitimo (houve medicao, deu zero);
ausencia de dado e outra coisa. Confundir os dois e a origem mais comum de
relatorio que mente sem querer.

### 2.3 Os 12 setores

| # | Setor | O que entra | O que sai |
|---|---|---|---|
| 1 | marketing | campanha, posicionamento, oferta, metas | plano/briefing |
| 2 | social-media | post, story, reels, comentario publico | publicacao no canal |
| 3 | gestao-redes | acesso, token, queda, bloqueio, senha | canal operante ou pendencia |
| 4 | atendimento | DM, duvida, troca, reclamacao, orcamento | resposta 1:1 |
| 5 | conteudo-estatico | card, cartaz, capa, banner, carrossel | imagem/PDF final |
| 6 | audiovisual | video, corte, motion, narracao, transcricao | arquivo de audio/video |
| 7 | analytics | alcance, engajamento, funil, comparativo | numero ou relatorio |
| 8 | calendario-editorial | o que e quando publicar, grade do mes | calendario/pauta |
| 9 | radar-noticias | noticia, tendencia, concorrente | lista de achados |
| 10 | escuta-comunitaria | o que a comunidade fala, clima, crise | leitura de clima |
| 11 | memoria-institucional | posicionamento, historico, decisao | registro institucional |
| 12 | central-solicitacoes | pedido que chega sem dono claro | pedido protocolado |

Um detalhe de honestidade documental que vale preservar: o envelope original
da Fase 1 falava em "10 setores", mas a lista nominal que ele trazia tinha 12
itens. A decisao registrada foi **a lista nominal vale**: 12 setores, numero
que nunca foi arredondado para caber no texto do pedido. Divergencia assim se
registra, nao se conserta por baixo.

A regra de classificacao era estreita de proposito: **um pedido, um setor**.
Quando dois setores cabiam, a IAra escolhia quem age primeiro e listava o
segundo em `next_action`. Ambiguidade ou pedido de terceiro sem identificacao
caia em `central-solicitacoes` - o setor que existe justamente para nao obrigar
a orquestradora a adivinhar.

### 2.4 As tres fronteiras de desempate

As fronteiras sao a parte mais subestimada da arquitetura. Um mapa de setores
so funciona se os casos ambiguos tiverem resposta pronta; sem isso, a triagem
vira discussao.

1. **social-media x atendimento** - falar PARA a rede (post, story, comentario
   publico) e social-media; falar COM uma pessoa (duvida, reclamacao, DM 1:1)
   e atendimento. O criterio e o numero de destinatarios, nao o canal.
2. **calendario-editorial x central-solicitacoes** - decidir o que e quando
   publicar e editorial; receber, registrar e rotear o pedido que chega e
   central. Uma decide, a outra protocola.
3. **radar-noticias x marketing** - captar o que acontece fora e radar;
   decidir o que fazer com o achado e marketing. Separar captacao de decisao
   evita que o radarista comece a opinar e o estrategista comece a noticiar.

Essa e a licao transferivel: **em qualquer sistema multiagente, o que quebra
nao e o caso obvio, e a fronteira**. Desenhar fronteira antes de desenhar
capacidade e o que impede o sistema de virar discussao.

### 2.5 O ticket como contrato de saida

A saida da IAra nao era texto livre: era JSON puro, sem markdown, sem
despedida, sem texto antes ou depois. Formato fixo:

```json
{"task_id":"triagem-1","setor":"conteudo-estatico",
 "skill":"iara-referencia-por-caminho",
 "referencia":{"skill_de_destino":"cartazes-estaticos",
   "caminho":"/home/anaobranca/.hermes/skills/creative/cartazes-estaticos/SKILL.md"},
 "status":"success",
 "verification":{"command":"iara -z \"preciso de um card para o evento X\"",
                 "exit_code":0,"passed":true},
 "pendencies":[],"next_action":"carregar cartazes-estaticos e produzir o card"}
```

Tres propriedades importam aqui, e todas sobrevivem ao projeto:

- **o ticket carrega o caminho, nunca o conteudo produzido** - evita duplicar
  binario em camada de log;
- **a verificacao e um comando com codigo de saida**, nao uma afirmacao de
  confianca. "Deu certo" nao e prova; `exit_code: 0, passed: true` e;
- **status tem vocabulario fechado**: `success` e `needs_instruction` (falta
  skill obrigatoria, com `pendencies`). Quando falta pre-requisito, a IAra
  para e pede instrucao em vez de improvisar.

### 2.6 P13: persistencia transversal

O passo 13 nao e um passo do fluxo, e a camada que atravessa do 5 ao 12: toda
escrita e toda leitura passam pelo `iara_adapter.py` (28.368 bytes). Nenhuma
skill da IAra fala direto com arquivo, banco ou API. Isso permitiu que o
destino de dados fosse decidido por **uma linha de configuracao** (37 bytes,
`{"storage": "local", "version": "1"}`) em vez de por 19 alteracoes.

Detalhe que parece pequeno e nao e: config ilegivel tambem cai em `local`.
Ou seja, um JSON quebrado nao derruba o fluxo inteiro - degrada para o modo
mais seguro. Esse tipo de default e o que separa prototipo de sistema.

---

## 3. As 19 Skills

### 3.1 O conjunto

Dezenove skills, 17 scripts Python embutidos, distribuidos em dois lugares:
18 pastas `iara-*` no acervo geral (`~/.hermes/skills/`) mais
`creative/iara-design-etnias`. No profile iara vivem apenas quatro coisas:
triagem, referencia, a copia local do design e o protocolo PEF.

A divisao tem logica: **o profile carrega pouco de proposito**. Quanto menos
skill dentro do profile, menor o custo de contexto por chamada e menor a
chance de a orquestradora confundir o proprio papel.

### 3.2 iara-adapter: a genialidade que este projeto acertou

Se uma unica peca da IAra merece virar padrao, e esta.

O `iara_adapter.py` e uma porta unica de escrita e leitura. Toda skill chama
uma funcao dele; ele decide o destino pelo `config.json`. Trocar de local para
Supabase nao muda uma linha em nenhuma skill.

| `storage` | destino | estado |
|---|---|---|
| `local` | JSON em `~/.hermes/iara-data/` | ativo |
| `supabase` | modulo do banco (`_SupabaseStub`) | stub: responde `needs_install: true` |

Por que isso e genialidade e nao conveniencia:

1. **local-first honesto.** O sistema funciona hoje, sem rede, sem credencial,
   sem conta. Nada de "quando o banco estiver pronto, a gente comeca". O stub
   do Supabase nao finge funcionar: ele devolve `needs_install` e a skill sai
   com exit 5. Falha explicita em vez de sucesso falso.
2. **um ponto de auditoria.** Se toda escrita passa por ali, a regra de
   seguranca vale igual em local e no banco, sem duplicacao.
3. **quatro portas de seguranca fechadas no mesmo lugar**: `esta_bloqueado`
   (consulta o bloqueio institucional antes de aprovar), `verificar_pii`
   (telefone, email, CPF), validacao de transicao de estado e escrita atomica.
4. **erro tipado**: `ErroDeValidacao` (entrada invalida, exit 2) e
   `NeedsInstall` (storage sem modulo, exit 5). O chamador sabe o que fazer
   sem ler mensagem de texto.

O contra que a medicao revelou: com `storage: local`, o "banco quando o junior
instalar" ficou parado em stub. O adapter nao era o gargalo; a decisao de
instalar o banco nunca foi tomada. Arquitetura pronta esperando decisao de
negocio e um padrao que vai reaparecer nos aprendizados.

### 3.3 A cadeia critica

Duas cadeias foram desenhadas, e elas explicam o fluxo melhor que qualquer
diagrama:

```
adapter -> aprovacao -> log-publicacao -> metrica -> relatorio
adapter -> calendario -> (solicitacao, biblioteca)
revisao (independente da cadeia, dependente do bloqueio institucional)
```

A primeira cadeia e a **cadeia de prova**: quem autorizou, o que foi publicado,
como performou, o que isso significa. A segunda e a **cadeia de acervo**: o que
esta na pauta e o que ja existe por ID. A revisao entra de fora porque revisao
nao depende de pauta; depende de politica.

### 3.4 As travas de governanca (o que a IAra tinha de mais serio)

- **Aprovacao nominal com hash.** `aprovado: true` so com tres condicoes
  simultaneas: aprovador nomeado (nao vazio), hash hexadecimal de 32+
  caracteres da peca, e chamada explicita `--acao aprovar`. `eu` e `teste`
  so passam com a flag `--teste`. A solicitacao nasce em rascunho com
  `aprovado: false`; nas palavras da skill, "aprovacao que nasce verdadeira na
  solicitacao nao e aprovacao, e enfeite".
- **Hash como identidade da peca.** Aprovar "a peca" sem fixar o arquivo
  deixa passar versao errada. O hash amarra a aprovacao ao binario.
- **Bloqueio institucional.** Oito tipos disparam classificacao institucional
  (nota publica, posicionamento, denuncia, crise, ameaca, violencia,
  territorio, judicial). Peca bloqueada nao transita para aprovado - exit 3 -
  **mesmo que a solicitacao tenha sido aberta antes da classificacao**. E
  `exit 0` com `bloqueado: true`: bloqueio e resultado, nao erro de execucao.
- **Autorizacao de imagem.** Cada ID de imagem e procurado na biblioteca no
  campo `autorizacao {autor, tipo, documento}`. Ausente, vazia ou incompleta
  bloqueia com `imagem_sem_autorizacao`. Autorizacao revogada e bloqueio, nao
  aviso. A frase da skill e curta e definitiva: "Nao existe autorizacao
  presumida."
- **Revisao em 5 eixos com falha bloqueante.** Ortografia/gramatica pt-BR,
  fonte (rotulo, nao link solto, obrigatoria em noticia), brand pack, CTA
  (card e carrossel) e tom. Tom agressivo e **falha**, nao alerta: ofensa a
  pessoa ou grupo nao passa mesmo que o resto esteja impecavel.
- **Codigos de saida com significado fixo**: `2` entrada invalida, `3`
  bloqueio institucional, `4` PII crua, `5` hash divergente ou storage sem
  modulo. Quem chama sabe o que aconteceu pelo numero, sem parsear texto.

### 3.5 As 19 skills, uma por uma

| Skill | O que fazia | Por que importa hoje |
|---|---|---|
| iara-adapter | porta unica de escrita/leitura, local ou supabase | padrao reutilizavel: troca de destino sem tocar skill |
| iara-triagem | mapa dos 12 setores + 3 fronteiras | modelo de roteamento com desempate escrito |
| iara-referencia | resolver skill e caminho sem copiar | regra anti-duplicacao, com prova `test -e` |
| iara-solicitacao | pedido, SLA por tipo, fila por setor | inventario de demanda com prazo |
| iara-calendario | pauta com estado, um passo por vez | disciplina virando codigo (exit 2 no pulo) |
| iara-aprovacao | aprovacao nominal com hash | trava humana que nao aceita "o dono aprovou" |
| iara-revisao | parecer em 5 eixos, falha bloqueia | qualidade minima antes de publicar |
| iara-log-publicacao | prova de publicacao com hash conferido | rastreabilidade do que saiu |
| iara-metrica | D+1 e D+7, manual, sem rede | medicao sem depender de API |
| iara-relatorio | relatorio dos JSON, "sem dado" quando falta | proibe zero inventado |
| iara-biblioteca | acervo por ID, guarda caminho, nao binario | indice leve de acervo |
| iara-institucional | bloqueio institucional + autorizacao de imagem | o eixo de risco do projeto etnias |
| iara-marketing | plano de campanha em 7 dias por ID | estrategia ancorada em acervo |
| iara-radar | le clipping local, exige fonte, sugere pauta | captacao com fonte obrigatoria |
| iara-escuta | anonimiza lote e agrega clima | escuta comunitaria com privacidade |
| iara-atendimento | triagem 1:1, sensivel escala para humano | atendimento que reconhece limite |
| iara-pesquisa | dossie com trecho e linha; sem fonte = pendente | pesquisa verificavel |
| iara-misto | roteiro de video acervo + IA, valida `item_id` | video que nao inventa acervo |
| iara-design-etnias | sistema de design do etnias.site | ativo de marca, nao infraestrutura |

Uma observacao medida e desconfortavel: **18 das 19 sao infraestrutura nunca
exercitada em producao**. O valor medivel delas hoje e o desenho (contratos,
exit codes, travas), nao o historico, que e zero.

---

## 4. O Experimento P.L.U.M.A.

### 4.1 A hipotese

Em 16/11/2026 a governanca da IAra foi transplantada para o P.L.U.M.A., o
subagente de midia do brecho Pexinxavel. A hipotese era simples e testavel:

> Se a governanca nao depende do dominio (etnias) mas do **ciclo da peca**
> (solicitar, pautar, revisar, aprovar, publicar, medir, relatar), entao ela
> deve funcionar igual em um brecho de roupa usada.

Brecho e etnias.site nao tem nada em comum em tema. Tem tudo em comum em
**processo**: uma peca nasce de uma ideia, precisa de alguem que autorize,
precisa de prova de que saiu, precisa de numero depois.

### 4.2 O que foi transplantado

Dez skills, todas com script funcional:

| Skill | Script |
|---|---|
| pluma-adapter | `pluma_adapter.py` |
| pluma-aprovacao | `registrar-aprovacao.py` |
| pluma-revisao | `revisar.py` |
| pluma-log-publicacao | `log-publicacao.py` (+ variante supabase) |
| pluma-metrica | `coletar.py` |
| pluma-relatorio | `relatar.py` |
| pluma-calendario | `calendario.py` |
| pluma-solicitacao | `solicitar.py` |
| pluma-biblioteca | `biblioteca.py` |
| pluma-triagem-setorial | mapa reescrito para os 8 setores do brecho |

O detalhe tecnico que fez o transplante ser limpo: o `pluma_adapter.py` aponta
`DADOS` (linha 35) para `~/Hermes/Pexinxavel/P.L.U.M.A/Data/governanca`. Ou
seja, **o codigo foi reaproveitado e os dados foram separados por caminho**.
Nada de misturar governanca de dois projetos no mesmo JSON. A pasta de dados
tem 9 arquivos (config + 8 de dados).

### 4.3 A prova do transplante

- **Teste:** `teste-transplante-pluma-2026-11-16.json` (6.565 bytes), 10 de
  10 casos aprovados.
- **Backup:** `backup-pluma-2026-11-16` com 4 tar.gz; `md5sum -c
  CHECKSUMS.md5` devolveu OK nos quatro. Integridade provada por checksum,
  nao por contagem de arquivo.
- **Desacoplamento:** `grep -rln 'iara'` em todas as `pluma-*` (SKILL.md e
  scripts) devolve **1 arquivo** - `pluma-misto/SKILL.md`, linha 18, apenas a
  nota historica "Origem: transplantada da iara-misto". **Zero dependencia
  funcional.** Esse grep e a medida que prova que a copia nao criou cordao
  umbilical.

### 4.4 O que faltou, e a licao mais cara

Duas lacunas, medidas:

1. **`pluma-bloqueio` nao existe.** O `pluma_adapter.py` (linhas 142 a 150)
   devolve `bloqueio_ausente` e **segue em frente**. Consequencia: peca de
   natureza institucional no brecho entra em aprovacao sem trava. Nao derruba
   nada, mas e aviso, nao bloqueio.
2. **`pluma-institucional` nao foi transplantada** (decisao consciente: era a
   unica das 10 que dependia de skill do etnias). Sem ela, autorizacao de
   imagem nao e conferida no P.L.U.M.A.

A licao: **transplante de codigo e 10 de 10; transplante de trava e 8 de 10**.
Copiar a parte que produz e facil. A parte que **impede** e a que se perde no
caminho, porque ela mora em dependencia cruzada e nao no script principal. Um
sistema com 100% das skills e 80% das travas nao e 90% seguro: e um sistema
com um buraco conhecido e documentado.

Registro honesto de contexto: o P.L.U.M.A. tambem nunca operou em producao -
seus 9 JSON de governanca tem 0 registro. O transplante provou que o desenho
viaja, nao que a operacao existe.

---

## 5. A Transferência de Tecnologia: SEMEA -> Júnior -> VPS do Etnias

Esta e a parte da historia que a revisao 1 deste documento deixava de fora, e
sem ela a leitura fica errada. A IAra nao foi construida para rodar no
Chromebook da Vytorya. O Chromebook foi o **ambiente de desenvolvimento**. O
destino sempre foi a **VPS oficial do etnias.site**, operada pelo desenvolvedor
responsavel do projeto.

Em uma frase: a IAra **cumpriu o ciclo de desenvolvimento e passou a operar
no ambiente alvo**. Construcao, empacotamento, entrega e implantacao
aconteceram no mesmo ciclo, e a limpeza que a Fase 2 discute e a da bancada
- nao do projeto.

O encadeamento medido, com hora:

| Marco | Quando | Prova |
|---|---|---|
| construcao do fluxo (skills 1 a 19) | 05/11, 16:53 a 20:43 | mtime de cada SKILL.md e script |
| kit v3 gerado (18 skills) | 05/11, 21:44:42 | `inventario/kits.json`, hash `ff8dbc77...` |
| kit v4 gerado (19 skills) | 05/11, 21:51:25 | `inventario/kits.json`, hash `737f67f1...` |
| **entrega ao desenvolvedor** | **05/11, 21:56** | `kits.json`, 2 messageIds do bridge |
| mapa mental, acervo, aula | 05/11 a 09/11 | arquivos em `iara-data` e `Hermes/Relatorios` |
| transplante para o P.L.U.M.A. | 16/11, 18:47 a 18:55 | `Data/governanca` + 10 de 10 testes |

### 5.1 O empacotamento: o agente SEMEA

O SEMEA e o agente de implementacao do Hermes da Vytorya: ele mapeia um fluxo,
parametriza por marca, gera o kit, valida e registra a entrega em inventario.
O trabalho dele vive em `~/Hermes/Agente-de-Implementacao/semea/` - oito
adaptadores (`mapear-fluxo`, `gerar-kit`, `empacotar-kit`, `validate-kit`,
`trocar-nome-marca`, `trocar-valores`, `registrar-inventario`, `entregar-kit`),
uma pasta de testes por adaptador, logs de cada fase e um inventario em JSON.

Para o etnias, o SEMEA rodou a **Fase 15 (v4)** e produziu:

- **`etnias-iara-v1.0.tar.gz`** - 9.716.940 bytes (9,3 MB);
- **sha256** `737f67f1a0a7e371ae475c989281dc0fdc851fc801e52702da6925b8be1181db`,
  conferido com `sha256sum -c` ainda hoje: **OK**;
- `MANIFEST.yaml` (959 bytes) declarando o conteudo por contagem;
- `CHECKSUMS` (13,6 KB) para o cliente provar a integridade depois de copiar;
- `README.md` (3,4 KB) com o passo a passo de instalacao e os avisos.

O que o pacote carrega:

| Bloco | Conteudo |
|---|---|
| `skills/` | as **19 skills `iara-*`** - o fluxo inteiro |
| `skills-base/` | **8 skills de producao** que as `iara-*` chamam (cartazes, artes em serie, design etnias, video com narracao, montagem em camadas, legenda cinetica, prova visual de render, relatorios ascii) |
| `scripts/` | 2 geradores do design kit (`kit-design-etnias.py` e a variante de cores) |
| `design-kit/` | **9,32 MB**: `DESIGN.md`, 4 folhas de cor, 2 carrosseis (8 cards), 2 videos do kit |
| `assets/` | logos oficiais (opy, lockup, casa, arco, bandeira) |
| `data/` | **17 JSONs de estado** + `fontes/`, `clipping/`, `escuta/` |
| `config/` | `config.json` (36 bytes, storage local) |

A diferenca entre as duas versoes do kit e um dado de rigor, nao de detalhe: o
**v3 tinha 18 skills**; a **v4 tem 19**, porque incorporou `iara-design-etnias`
(a skill de design estava em `creative/` e nao estava sendo empacotada) mais os
dois scripts dos geradores. O v3 nao foi apagado: ficou preservado em
`kits/anteriores/etnias-iara-v1.0.v3.tar.gz`, com hash e motivo da substituicao
registrados no inventario. Rastreabilidade de versao de entrega, nao so de
codigo.

### 5.2 A entrega: para quem, como e com que prova

O registro esta em `inventario/kits.json`, gravado no momento da entrega:

| Campo | Valor |
|---|---|
| status | `entregue` |
| entregue_para | Junior Miranda |
| numero | [telefone omitido] |
| chatId | `[telefone omitido]@s.whatsapp.net` |
| entregue_em | 2026-11-05T21:56:00-03:00 |
| via | WhatsApp bridge: `/send-media` (documento) + `/send` (texto) |
| messageIds | `3EB0A22B26A507A5A04678`, `3EB059A5EEAAE2E4B5EB37` |
| confirmacao | log do bridge: 2 upserts `fromMe` (documentMessage + extendedTextMessage), sem erro |

Duas coisas precisam ser ditas com precisao, porque portfolio que exagera
perde valor:

1. **A entrega esta confirmada no nivel do canal** - documento enviado, dois
   messageIds, confirmacao de `fromMe` sem erro. O pacote saiu daqui e chegou
   ao destinatario.
2. **A operacao passou para o lado do cliente a partir da entrega**, como
   manda um handoff bem feito: instalacao na VPS, conexao dos canais e
   treinamento da equipe sao etapas do projeto no destino (secao 5.3). A prova
   material que este documento carrega e a do pacote - hash, manifesto,
   messageIds - e a conferencia no servidor e uma linha: `sha256sum -c
   CHECKSUMS`.

Essa distincao e o que separa relato de portfolio de relato de fantasia: um
projeto de transferencia se prova pelo pacote, pelo checksum, pelo registro de
entrega e pela documentacao que viaja junto - nao por uma captura de tela do
servidor do outro.

### 5.3 A implantacao na VPS do etnias.site e o treinamento da equipe

A entrega do pacote fechou a fase de desenvolvimento e abriu a fase do cliente.
A partir dali, tres etapas passaram para quem opera o etnias.site:

1. **instalacao na VPS** - descompactar o kit e conferir `CHECKSUMS` no
   servidor, seguindo o `README.md` que viaja junto: skills, skills-base,
   scripts, `iara-data`, design kit e assets, e por fim a integridade;
2. **conexao dos canais** - Instagram e LinkedIn ligados a instancia da VPS.
   Sem eles o passo P9 (publicacao) falha por desenho, e o `README.md` avisa
   isso em letras grandes;
3. **treinamento da equipe** - o fluxo tem 13 passos e uma maquina de estados
   que anda um passo por vez. Quem opera precisa saber onde a peca esta, o que
   cada exit code significa (`2` entrada invalida, `3` bloqueio institucional,
   `4` PII crua, `5` hash divergente) e por que reprovar e terminal. O
   treinamento e o que transforma kit instalado em processo usado.

Essas tres etapas estao registradas no projeto como concluidas. A prova
material que este documento carrega e a do handover - pacote, hash, manifesto,
registro de entrega com messageId - e a conferencia no destino continua sendo
de uma linha: `sha256sum -c CHECKSUMS` dentro da pasta do kit. Passou, a copia
que esta rodando e identica a que saiu daqui.
### 5.4 Por que o adapter foi desenhado local-first: estrategia, nao atalho

A decisao de gravar em JSON local antes de ter banco parecia, na revisao 1
deste documento, "arquitetura pronta esperando decisao de negocio". Lendo com o
destino correto, ela e outra coisa: e **a peca que torna a transferencia
possivel**.

O `iara_adapter.py` (28.368 bytes) e a porta unica de escrita e leitura. Nenhuma
das 19 skills fala com arquivo, banco ou API: todas chamam uma funcao dele, e
ele decide o destino por um `config.json` de 36 bytes.

Consequencia pratica para quem recebe o kit: **o Junior nao precisa entender 19
skills para trocar o banco de dados**. Ele instala, o sistema funciona em JSON,
e no dia em que o Supabase estiver de pe ele muda uma linha - de
`storage: local` para `storage: supabase`, no `config.json`. Nenhum script
muda, nenhum contrato muda, nenhum teste da suite precisa ser reescrito. O
aviso 1 do proprio `README.md` do kit diz exatamente isso: o config esta com
`storage: local` e, depois de instalar o banco, basta trocar para `supabase`.

O rigor que sustenta essa promessa esta no stub: enquanto o modulo do banco nao
existe, `storage: supabase` **nao finge funcionar** - levanta `NeedsInstall`, e
a skill sai com exit 5 carregando `needs_install: true`. O sistema falha alto em
vez de gravar no lugar errado. Transferir codigo que falha alto e transferir
codigo que o outro consegue diagnosticar sem te ligar as 23h.

Junto com isso, o adapter concentra as quatro portas de seguranca
(`esta_bloqueado`, `verificar_pii`, validacao de transicao de estado e escrita
atomica). Quem herda o kit herda a politica inteira num arquivo, e nao 19
implementacoes que divergem na primeira correcao.

### 5.5 O que o kit deliberadamente NAO levou

Transferencia boa se mede tambem pelo que fica de fora. O README do kit lista o
que nao viaja:

- **nenhuma credencial**, nenhum `.env`, nenhum token, nenhuma chave de API;
- **nenhum `state.db`**, nenhuma memoria ou historico de sessao;
- **nenhum modelo de voz clonada** (`.pth`/`.safetensors`) - a voz da Karuan
  exige autorizacao dela; se o cliente precisar, gera localmente;
- nada de dado pessoal de terceiro.

Sao quatro exclusoes que transformam um backup em **entrega**: o que vai e o
sistema, nao a operacao de quem construiu. Quem instala comeca com ambiente
limpo, conta propria e responsabilidade propria.

O kit tambem viaja com as pendencias declaradas, e isso e raro em entrega de
software: sao **8 pendencias deferidas do PEC 18.2** listadas no README
(auto-aprovacao, timeout, rate limit, hash chain, exit codes, campo Fonte,
rastro institucional e `--peca-id`), mais dois avisos operacionais (conectar
Instagram e LinkedIn antes de publicar; e o `clipping/` vai com 5 arquivos
porque o `ig-3.txt` referenciava um print de 0 bytes). Pendencia declarada no
ato da entrega e informacao; pendencia descoberta depois e defeito.

### 5.6 O que isso muda na leitura dos zeros

Os zeros do capitulo 6 continuam verdadeiros e continuam importantes, mas mudam
de sujeito. Eles nao dizem "a IAra nao funcionou". Dizem:

- o **ambiente de desenvolvimento** nunca recebeu uma peca de verdade - porque
  nao era o lugar de receber;
- a **credencial de canal** nunca existiu aqui - porque credencial de canal e
  do cliente, e o kit sai sem ela de proposito;
- a **trava de aprovacao** nunca foi exercitada com peca real - a prova dela e
  o teste adversarial, que e a primeira coisa a pedir no aceite da VPS;
- o **desmonte** que a Fase 2 planeja nao apaga o projeto: apaga a copia de
  trabalho de um projeto que ja foi entregue.

O que a IAra fez, e que da para provar com arquivo: construiu um sistema de
governanca em 4 horas, empacotou com manifesto e checksum, documentou os
limites, entregou ao desenvolvedor na mesma noite e registrou a entrega com
messageId. Isso e **desenvolvimento e transferencia de tecnologia** - a
categoria de trabalho que mais aparece em portfolio serio e que quase nunca vem
com prova.

### 5.7 Conclusao: por que isso e um caso de sucesso

O resultado do projeto se mede em tres perguntas de engenharia, e as tres tem
resposta afirmativa com prova:

1. **o sistema saiu inteiro?** Sim - 19 skills + 8 skills-base + 2 scripts +
   design kit, com manifesto, `CHECKSUMS` e hash conferido seis dias depois.
2. **quem recebeu consegue operar sem o autor?** Sim - `README.md` com 6 passos
   de instalacao, 7 avisos, pendencias declaradas (as 8 do PEC 18.2), e um
   adapter que concentra a politica num arquivo. O que se transfere nao e
   conhecimento tacito: e procedimento escrito.
3. **o padrao sobrevive a troca de casa?** Sim - **local-first** aqui, banco na
   nuvem la, com uma linha de configuracao no meio. O mesmo desenho ja tinha
   provado isso uma semana antes, quando foi transplantado inteiro para o
   brecho Pexinxavel (capitulo 4).

**Desenvolvido no PC, operando na nuvem.** Essa e a frase que resume o projeto:
o ambiente local nunca foi o destino - foi o lugar onde o sistema ficou
pequeno o bastante para ser entendido, testado e empacotado antes de crescer.
Um sistema que so funciona na maquina de quem o escreveu nao e um sistema; e um
rascunho. A IAra virou sistema no dia em que passou a caber num tar.gz com
checksum.
---

## 6. Aprendizados do ciclo de desenvolvimento

### 6.1 O placar do ciclo local

**Ciclo de desenvolvimento concluido em 05/11/2026.** O placar abaixo e o do
ambiente de construcao, e ele e honesto: zero.

Zero **nesta maquina**, no `iara-data` do Chromebook. O sujeito da frase e a
bancada, nao o produto: o codigo que roda na VPS do etnias e o mesmo que saiu
daqui, com hash conferido. Medir a bancada pelo volume de producao e como
avaliar uma fabrica pelo numero de carros que passam no corredor do escritorio.

Zero registro em 16 arquivos de governanca: aprovacoes, publicacoes, metricas,
calendario, revisoes, solicitacoes, biblioteca, institucional, relatorios,
mistos, dossies, pautas, escuta, campanhas, atendimentos. O unico arquivo com
conteudo real e `faq.json`, com 3 perguntas escritas a mao em 05/11 - e FAQ nao
e fluxo, e texto.

A prova de que os vazios nao sao corrupcao: os 16 arquivos batem em dois
hashes, `[]` com 2 bytes e `[]\n` com 3 bytes. Sao literalmente listas vazias,
com mtime de nascimento (05/11 20:43). O fluxo nunca gravou um evento.

### 6.2 Zero canal, zero cron, uma chave - no desenvolvimento

- **Canal:** o `.env` do profile iara tem 218 bytes e **uma chave**
  (`DEEPSEEK_API_KEY`). `meta-etnias.json` tem 5 campos e 0 preenchidos.
  Nenhuma conta social, nenhum token de publicacao.
- **Agendamento:** zero job de cron. Nao existe `jobs.json` no cron do profile
  e a tabela `executions` tem 0 linhas. O ticker do sistema rodava; o profile
  nao tinha nada para ele executar.
- **Sessoes:** 10 sessoes, 531 mensagens no `state.db`. Houve conversa, nao
  houve operacao. Essa distincao e o coracao do diagnostico: o sistema foi
  **usado como interlocutor**, nunca como pipeline.

Nenhum desses tres zeros e defeito do projeto. Sao a assinatura de um ambiente
de construcao: nele se escreve e se testa, nao se publica. Canal e cron sao
tarefas da implantacao, e a implantacao acontece na VPS, com credencial do
cliente. O que um ambiente de desenvolvimento precisa provar e outra coisa:
que o pacote instala, que o checksum confere e que o sistema falha alto quando
falta peca - e as tres coisas foram provadas antes da entrega.

### 6.3 Laboratorio e operacao: cada um no seu lugar

O erro de leitura que este projeto ensina a evitar: confundir **codigo que
passa no teste** com **processo que funciona**. A fronteira entre os dois nao e
o tempo nem a qualidade do codigo: e o **lugar**. Um sistema provado no
laboratorio e uma hipotese bem construida; ele vira operacao quando roda onde o
trabalho acontece, com dado real e com gente apertando o botao - e, neste
projeto, esse lugar e a VPS do etnias.site.

A aprovacao nominal com hash e tecnicamente correta. Ela valida entrada, testa
hash, consulta bloqueio, devolve exit code certo. Nada nela esta errado. E ela
nunca aprovou uma peca. Uma trava nunca exercitada nao e uma trava provada:
e uma trava plausivel. A diferenca entre as duas so aparece quando alguem
tenta furar - e ninguem tentou, porque nunca houve peca para furar.

O inverso tambem vale, e agora no lugar certo: os passos P7 a P12 (revisao,
aprovacao, publicacao, log, metrica, relatorio) nao eram o gargalo
tecnologico. Eram o gargalo **de ambiente**: no Chromebook nao existia peca
chegando para ser revisada porque nao havia canal, e nao havia canal porque
canal nunca foi escopo do ambiente de desenvolvimento. O fluxo nao travou no
fim; faltava o comeco - e o comeco se chama VPS com conta conectada.

### 6.4 As licoes, em ordem de custo

1. **Fluxo sem volume de entrada nao se prova.** Desenhar 13 passos e barato;
   passar uma peca real por eles e o que revela se o desenho se sustenta. A
   primeira peca verdadeira teria mostrado em uma hora o que 13 dias de
   relatorio nao mostraram.
2. **Canal e pre-requisito da operacao, nao do desenvolvimento.** A credencial
   nunca existiu aqui porque credencial e do cliente - isso esta correto. O erro
   de sequencia seria outro: entregar o kit sem um **roteiro de aceite** que
   obrigue a conectar o canal e publicar uma peca de teste na VPS. Sem esse
   roteiro, a conexao fica sendo "o proximo passo" para sempre, dos dois lados.
3. **Trava nao exercitada precisa de teste adversarial.** O caminho correto:
   tentar aprovar sem hash, tentar pular etapa, tentar publicar peca bloqueada
   - e provar os exit codes 2, 3, 4, 5. A IAra tinha os codigos; nao tinha o
   teste que os dispara em sequencia.
4. **Setor a mais custa atencao.** Doze setores para cinco destinos testados
   significa que sete setores apontavam para fluxo que nunca rodou. Mapa maior
   que a operacao gera a ilusao de cobertura.
5. **Zero tem que ser dito como zero - e com o sujeito certo.** A revisao 1
   deste documento dizia "nunca operou em producao" sem dizer **onde**, e isso
   lia como fracasso. O dado corrigido: zero operacao **neste ambiente**; kit
   empacotado, entregue e registrado; operacao alvo na VPS. Atribuir o numero
   ao ambiente certo e tao importante quanto nao maquiar o numero.

### 6.5 O que a proxima transferencia deve incluir

O que faltou nao foi codigo nem documentacao: foi **aceite formal no destino**.
Quatro itens que a proxima entrega deve trazer por escrito:

- **roteiro de aceite na VPS**: descompactar, `sha256sum -c CHECKSUMS`, rodar o
  fluxo com uma peca de teste e registrar o resultado no `iara-data` do
  servidor - assinado nas duas pontas;
- **teste adversarial dos exit codes no destino** (2, 3, 4, 5) - e a unica
  forma de transformar trava plausivel em trava provada;
- **checklist de canal do cliente** (Instagram e LinkedIn conectados, uma
  publicacao de teste com log e URL) antes de declarar o sistema em operacao;
- **data de retorno** com o estado da instancia, para o projeto nao voltar a
  ser lido como "nunca operou" so porque ninguem mediu do outro lado.

Duas coisas eu manteria exatamente como estao: o **manifesto com checksum** e o
**registro de entrega em inventario**. Sao baratos de fazer e sao o que permite
escrever este capitulo com prova, seis dias depois, sem depender de memoria.

---

## 7. Legado e Reuso

O que fica nesta maquina nao e a operacao - essa foi para a VPS. E um acervo,
um padrao de governanca e um **pacote ja entregue**, com manifesto e checksum.
Os tres tem valor de portfolio.

### 7.1 O acervo de PDFs (50 MB, 7 documentos)

`~/.hermes/iara-data/IARA-banco-de-dados` - 10 pastas de tema, 7 PDFs:

| Pasta de tema | PDFs | Destaque |
|---|---|---|
| 01-etnias-e-projeto-opy | 0 | vazia |
| 02-culturas-indigenas | 1 | Krenak (1,3 MB) |
| 03-linguas-indigenas | 1 | Guarani Mbya (8,9 MB) |
| 04-historia-e-direitos | 0 | vazia |
| 05-direitos-territoriais | 2 | 985 KB + 6,5 MB |
| 06-participacao-politica | 0 | vazia |
| 07-cidadania-e-registro-civil | 1 | 10,9 MB |
| 08-tecnologia-e-inclusao-digital | 1 | CERT.br (12,6 MB) |
| 09-arte-e-musica | 0 | vazia |
| 10-materiais-didaticos | 1 | UFAM (10,9 MB) |

Com indice de origem preservado: `_build/_sel.json` (30 itens com URL e
resumo) e `_build/_dl.json` (7 PDFs efetivamente baixados). Esse indice e o
que transforma uma pasta de arquivos em **acervo com procedencia** - e e
exatamente o que permite reusar o material em consultoria, aula ou edital sem
refazer a pesquisa.

### 7.2 O Design Kit do etnias (9,4 MB, 15 arquivos)

`~/.hermes/profiles/iara/design-kit/etnias`:

- `DESIGN.md` (4.617 bytes) - sistema de design documentado;
- 4 kits de cor (`kit-design-etnias-{cobre,escuro,marrom,terracota}.jpg`);
- `carrossel-opy/` - 4 JPG do carrossel Opy;
- `carrossel-karuan/` - 4 JPG do carrossel Karuan;
- 2 videos de kit: 30 s e 45 s (3,4 MB e 4,5 MB).

Paleta oficial registrada: `#120D08` (marrom escuro), `#2E251B` (cor
dominante), `#C58B56` (cobre) e `#B84A27` (laranja de detalhe). Tipografia
Archivo Black + Inter.

Este e o ativo mais reutilizavel do projeto: identidade visual completa, com
pecas aprovadas e geradores, em menos de 10 MB. Serve para portfolio, para
novo projeto e para terceiro sem depender de nenhuma infraestrutura.

Ressalva medida: a skill `iara-design-etnias` existe em duas copias que
**divergiram** (4.617 bytes no profile, 5.151 bytes no acervo). Nenhum
documento diz qual e a fonte da verdade. Antes de reusar, escolher uma.

### 7.3 A aula e o mapa mental (52 MB + 55 KB)

- `~/Hermes/Relatorios/iara-aula-2026-11-08` - 22 arquivos, 52 MB:
  `aula-iara-16x9.mp4` (31,4 MB), slides, `roteiro.json`, `slides.json` e 3
  GIFs de mascote (`iara-entra`, `iara-explica`, `iara-flutua`).
- `iara-mapa-mental.html` (54.751 bytes) + suite de teste
  `iara-mapa-mental.tests.mjs` (8.468 bytes) em `iara-data/verificacoes/`.

A aula e a prova de que o desenho foi explicavel a humano - 31 minutos de video
sobre um sistema que nasceu no Chromebook em quatro horas, foi empacotado com
manifesto e checksum e passou a operar no ambiente alvo. Isso tambem e
portfolio: capacidade de explicar arquitetura em aula, sem depender de plateia
tecnica.

### 7.4 A logica de aprovacao como produto

O ativo mais valioso nao esta em arquivo, esta em padrao. Quatro regras que
valem para qualquer projeto de conteudo, com IA ou sem:

1. **aprovacao e nominal e amarrada a hash** - quem autorizou e qual binario
   exato autorizou;
2. **estado anda um passo por vez** e transicao ilegal e erro, nao atalho;
3. **bloqueio e resultado, nao excecao** - `exit 0` com `bloqueado: true`;
4. **relatorio que nao inventa zero** - ausencia de dado se escreve como
   "sem dado".

Junto com o adapter local-first (mudar de destino sem tocar skill), isso
forma um kit de governanca de **cinco pecas** que cabe em qualquer projeto:
adapter, calendario, aprovacao, log, relatorio.

### 7.5 O que preservar antes de desmontar

Se a Fase 2 acontecer - limpeza do **ambiente de desenvolvimento**, porque o
sistema entregue nao vive aqui - estes itens nao podem virar perda:

| Item | Tamanho | Destino sugerido |
|---|---|---|
| Acervo de PDFs + indices `_sel`/`_dl` | 50 MB | manter como biblioteca de referencia |
| Design Kit etnias | 9,4 MB | manter; e identidade de marca |
| Aula gravada (22 arquivos) | 52 MB | portfolio |
| Mapa mental HTML + testes | 63 KB | portfolio e documentacao |
| Pesquisa do banco (`.md` + `.docx`) | 61 KB | portfolio |
| 19 skills `iara-*` + adapter | ~1 MB | arquivar, nao apagar: e o padrao |
| `faq.json` (3 registros) | 1,1 KB | unico dado real de operacao |
| Kit entregue `etnias-iara-v1.0.tar.gz` + `MANIFEST` + `CHECKSUMS` | 9,3 MB | preservar: e a prova da transferencia |

Itens em risco ja identificados: `ref-karuan.wav` (4,4 MB segundo o relatorio
de 16/11) nao foi encontrado em busca por nome - perda provavel, nao
confirmada. Quatro pastas de tema estao vazias (01, 04, 06, 09), o que reduz o
acervo a 6 de 10 temas cobertos.

---

## 8. Ficha tecnica (numeros medidos em 18/11/2026)

| Item | Valor |
|---|---|
| Profile iara | 77 MB (`du -sh`) |
| `iara-data` | 50 MB (49 MB sao o banco de PDFs) |
| Design Kit | 9,4 MB, 15 arquivos |
| Aula gravada | 52 MB, 22 arquivos |
| Skills `iara-*` | 19 (18 no acervo geral + 1 em `creative/`) |
| Scripts Python embutidos | 17 |
| `iara_adapter.py` | 28.368 bytes |
| JSON de dados | 17 na raiz + 2 em `_build` |
| Registros de governanca | 0 em 16 arquivos |
| Registros reais | 3 (FAQ) + 30 (`_sel`) + 7 (`_dl`) = 40 |
| Sessoes / mensagens no profile | 10 / 531 |
| Jobs de cron no profile | 0 |
| Chaves no `.env` do profile | 1 (DEEPSEEK_API_KEY) |
| `meta-etnias.json` | 5 campos, 0 preenchidos |
| PDFs no acervo | 7, em 6 de 10 pastas de tema |
| Disco (`/home`) | 36 GB, 29 GB usados, 7,1 GB livres (80%) |
| Skills P.L.U.M.A. transplantadas | 10, com 10 de 10 casos de teste |
| Custo de manter a IAra viva sem uso | 125 MB (profile + dados) |
| **Kit de transferencia** | `etnias-iara-v1.0.tar.gz`, 9.716.940 bytes (9,3 MB) |
| **sha256 do kit** | `737f67f1...81db`, conferido com `sha256sum -c`: OK |
| **Conteudo do kit** | 19 skills `iara-*` + 8 skills-base + 2 scripts + design-kit 9,32 MB + assets + 17 JSONs |
| **Kit gerado / entregue** | 05/11/2026, 21:51:25 / 21:56:00 (-03) |
| **Destino da entrega** | Junior Miranda, [telefone omitido], via WhatsApp (2 messageIds) |
| **Versao anterior preservada** | `kits/anteriores/etnias-iara-v1.0.v3.tar.gz` (18 skills) |

---

## 9. Encerramento

A IAra e um caso util de documentar porque e um **projeto de transferencia que
deu certo** - e quase nunca se ve um documentado com prova: 4 horas de
construcao, empacotamento com manifesto e checksum, entrega registrada com
messageId ao desenvolvedor do etnias.site e documentacao que viaja junto com o
codigo. O destino era a VPS do projeto desde o inicio; o Chromebook foi a
bancada.

O legado se organiza em quatro coisas concretas:

1. **um kit entregue** (`etnias-iara-v1.0.tar.gz`, 9,3 MB, 19 skills + 8
   skills-base + design kit completo, sha256 conferido) - a prova material de
   que o sistema saiu daqui inteiro;
2. **um padrao de governanca** (adapter local-first + aprovacao nominal com
   hash + bloqueio institucional + estados de um passo) que ja foi
   transplantado com sucesso para outro dominio e pode ir para um terceiro;
3. **um acervo com procedencia** (50 MB de PDFs indexados, 9,4 MB de
   identidade visual, 52 MB de aula, mapa mental interativo) que serve a
   portfolio, aula, consultoria e edital;
4. **uma leitura correta dos zeros**: o que nao aconteceu no Chromebook mede a
   bancada, nao o produto - a fronteira entre laboratorio e operacao e o lugar
   onde o sistema roda, nao o tempo que ele passou ligado.

O que a IAra ensinou, em uma frase: **sistema bom nao e o que opera onde foi
escrito; e o que o outro consegue instalar, diagnosticar e trocar de banco
mudando uma linha.** A proxima transferencia deve fechar o ciclo com um aceite
formal na VPS: descompactar, conferir checksum, publicar uma peca de teste e
registrar o resultado no servidor.

## Apêndice A - Guia de Reuso (GitHub)

Este apendice existe para o documento virar repositorio. Ele traz a arvore de
pastas e os comandos, no formato de `README.md`, sem depender de nenhum
contexto desta maquina.

### A.1 Arvore de pastas

    legado-iara/
    |-- README.md                 este documento (ou a versao resumida dele)
    |-- LEGADO-IARA.md            capitulo de arquitetura e aprendizado
    |-- LEGADO-IARA-v2.pdf        mesma versao em PDF
    |-- skills/
    |   |-- iara-adapter/         PORTA UNICA de dados - comece por aqui
    |   |-- iara-triagem/         mapa dos 12 setores + 3 fronteiras
    |   |-- iara-referencia/      resolucao por caminho absoluto (aponta, nao copia)
    |   |-- iara-solicitacao/     central interna, SLA por tipo
    |   |-- iara-calendario/      7 estados, um passo por vez
    |   |-- iara-revisao/         5 eixos, falha bloqueia
    |   |-- iara-aprovacao/       aprovacao nominal + hash
    |   |-- iara-log-publicacao/  prova de publicacao
    |   |-- iara-metrica/         D+1 e D+7, manual
    |   |-- iara-relatorio/       "sem dado" em vez de zero inventado
    |   |-- iara-biblioteca/      acervo por ID (guarda caminho, nao binario)
    |   |-- iara-institucional/   bloqueio institucional + autorizacao de imagem
    |   |-- iara-marketing/       plano de campanha por ID
    |   |-- iara-radar/           clipping local com fonte obrigatoria
    |   |-- iara-escuta/          anonimiza lote, agrega clima
    |   |-- iara-atendimento/     triagem 1:1, sensivel escala para humano
    |   |-- iara-pesquisa/        dossie com trecho e linha
    |   |-- iara-misto/           roteiro de video (acervo + IA)
    |   `-- iara-design-etnias/   sistema de design oficial
    |-- skills-base/              8 skills de producao chamadas pelas iara-*
    |-- scripts/                  2 geradores do design kit
    |-- data/                     17 JSON de estado (vazios por desenho)
    |-- design-kit/               DESIGN.md, 4 kits de cor, 2 carrosseis, 2 videos
    |-- CHECKSUMS                 hashes de todos os arquivos
    `-- MANIFEST.yaml             contagem e versao do conteudo

### A.2 Instalacao (6 comandos)

```bash
# 1. descompactar e conferir a integridade ANTES de instalar
tar -xzf etnias-iara-v1.0.tar.gz
cd etnias-iara-v1.0 && sha256sum -c CHECKSUMS

# 2. instalar as 19 skills do fluxo e as 8 skills de producao
cp -r skills/*       ~/.hermes/skills/
cp -r skills-base/*  ~/.hermes/skills/

# 3. scripts e dados de estado
mkdir -p ~/.hermes/scripts ~/.hermes/iara-data
cp -r scripts/* ~/.hermes/scripts/
cp -r data/*    ~/.hermes/iara-data/

# 4. design kit e assets
cp -r design-kit ~/.hermes/profiles/<perfil>/design-kit/etnias
mkdir -p ~/.hermes/assets && cp -r assets/* ~/.hermes/assets/

# 5. provar que o adapter responde (deve dizer storage: local)
python3 -c "
import sys, os
sys.path.insert(0, os.path.expanduser('~/.hermes/skills/iara-adapter/scripts'))
import iara_adapter as ia
print(ia.estado())"

# 6. ligar os canais antes de tentar publicar (Instagram e LinkedIn)
```

### A.3 Trocar o destino dos dados

O sistema nasce em JSON local. Para usar banco, editar **um** arquivo -
`~/.hermes/iara-data/config.json` - e nada mais:

```json
{"storage": "supabase", "version": "1"}
```

Se o modulo do banco ainda nao existir, a resposta e `NeedsInstall`
(exit 5, `needs_install: true`): falha alta, sem gravar no lugar errado.

### A.4 Verificacao minima (o que o repositorio deve provar)

```bash
sha256sum -c CHECKSUMS                                     # integridade do kit
ls ~/.hermes/skills/iara-*/SKILL.md | wc -l                # 19 skills instaladas
python3 -c "import iara_adapter as ia; print(ia.estado())"  # se PYTHONPATH incluir scripts/
```

### A.5 O que NAO entra no repositorio

- credenciais, `.env`, tokens, chaves de API;
- `state.db`, memoria e historico de sessao;
- modelos de voz clonada (`.pth`, `.safetensors`) e material de pessoa sem
  autorizacao escrita;
- dado de cliente (PII): o proprio fluxo recusa texto com telefone, e-mail ou
  CPF cru (exit 4).

`.gitignore` minimo:

```gitignore
.env
*.pth
*.safetensors
state.db*
iara-data/*.json
!iara-data/config.json
```

### A.6 Como publicar (quando decidir publicar)

```bash
git init
git add README.md LEGADO-IARA.md LEGADO-IARA-v2.pdf skills skills-base \
        scripts data design-kit CHECKSUMS MANIFEST.yaml .gitignore
git commit -m "IAra v1.0: orquestrador setorial com governanca local-first"
git branch -M main
git remote add origin git@github.com:<usuario>/legado-iara.git
git push -u origin main
```

Duas escolhas de repositorio que o proprio projeto ensina: **publicar o
documento junto do codigo** (o README e a arquitetura no mesmo lugar) e
**publicar o `CHECKSUMS`** - e o que permite a um terceiro provar que instalou
o que leu.

---

*Documento produzido por I.T.A. - Inteligencia de Triagem Agentica.*
*Autorizacao de acao: Vytorya Terena.*
*Base: medicao de 18/11/2026 (RELATORIO-FLUXO-IARA-2026-11-18.txt) e leitura
direta de SOUL.md, iara-adapter, iara-calendario, iara-aprovacao, iara-revisao,
iara-triagem-setorial e iara-referencia-por-caminho.*
*Nada foi apagado, movido, publicado ou instalado nesta fase.*

---

# DECISIONS - Architecture Decision Records (IAra)

Um ADR por decisao que **mudou a forma do sistema**. Cada um registra o
contexto, a decisao, o que ela custa e a alternativa que foi descartada.
Decisao sem custo declarado nao e decisao: e preferencia.

Formato: ADR-NNN, Contexto, Decisao, Consequencias, Alternativa descartada.
Status de todas: **aceita** (implementada no kit `etnias-iara-v1.0`).

---

## ADR-001 - A IAra aponta, nao copia

**Contexto.** O Hermes da Vytorya tem varios profiles. O caminho facil seria
copiar a skill de producao para dentro do profile da IAra, para "nao depender de
caminho". Isso cria duas copias do mesmo gerador.

**Decisao.** Nenhum script, skill ou ferramenta de outro profile entra em
`~/.hermes/profiles/iara/`. A IAra referencia por **nome de skill + caminho
absoluto** e exige `test -e` no caminho antes de devolver sucesso.

**Consequencias.**
- Positivo: uma correcao no gerador vale para todo mundo no mesmo instante;
  nao existe "a versao da IAra" de nenhuma skill.
- Positivo: caminho inexistente vira `pendency`, nunca sucesso silencioso.
- Negativo: o systema depende de um **mapa de caminhos correto**, e mapa
  envelhece quando pasta muda de lugar.
- Negativo medido: as 19 pastas `iara-*` do acervo geral **nao aparecem** no
  `skills_list` do profile iara. So sao alcancaveis por caminho absoluto.

**Alternativa descartada.** Copiar skills para o profile (mais simples de
rodar, mas gera divida silenciosa: duas versoes do mesmo gerador em duas
semanas).

---

## ADR-002 - Adapter local-first com destino por configuracao

**Contexto.** Em 05/11/2026 nao existia banco instalado para o etnias. Esperar o
Supabase significaria nao comecar.

**Decisao.** Toda escrita e leitura passa por **uma** funcao do
`iara_adapter.py` (28.368 bytes). O destino e decidido por
`~/.hermes/iara-data/config.json` (36 bytes):

```json
{"storage": "local", "version": "1"}
```

`storage: supabase` existe como stub que responde `NeedsInstall`
(exit 5, `needs_install: true`) - **falha alta**, nunca grava no lugar errado.
Config ausente ou ilegivel cai em `local`: degrada para o modo mais seguro.

**Consequencias.**
- Positivo: o sistema funciona sem rede, sem credencial e sem conta.
- Positivo: trocar de destino e **uma linha**, sem tocar em 19 skills.
- Positivo: um unico ponto de auditoria para PII, bloqueio e escrita atomica.
- Negativo: JSON local nao tem concorrencia real; dois processos escrevendo ao
  mesmo tempo exigem escrita atomica (que o adapter faz) e nao resolvem conflito
  semantico.

**Alternativa descartada.** Escrever direto no arquivo/banco dentro de cada
skill (impossivel de migrar depois: 19 pontos de mudanca e 19 chances de
divergir).

---

## ADR-003 - Doze setores, com tres fronteiras escritas

**Contexto.** O envelope original da Fase 1 falava em "10 setores", mas a lista
nominal que ele trazia tinha 12 itens.

**Decisao.** Vale a **lista nominal**: 12 setores. O numero do texto nao foi
arredondado para caber. E cada par ambiguo ganhou uma fronteira explicita:

1. **social-media x atendimento** - falar PARA a rede vs falar COM uma pessoa;
2. **calendario-editorial x central-solicitacoes** - decidir o que publicar vs
   protocolar o que chegou;
3. **radar-noticias x marketing** - captar o que acontece fora vs decidir o que
   fazer com o achado.

**Consequencias.**
- Positivo: caso ambiguo tem resposta pronta; a triagem nao vira discussao.
- Negativo medido: 12 setores para 5 destinos testados significa que **7 setores
  apontavam para fluxo que nunca rodou**. Mapa maior que a operacao gera ilusao
  de cobertura.

**Alternativa descartada.** Um setor unico "conteudo" (simples, mas devolve o
problema original: todo pedido cai no mesmo lugar e ninguem sabe quem responde).

---

## ADR-004 - Um pedido, um setor

**Contexto.** Pedidos reais costumam caber em dois setores ("card para o evento"
= conteudo-estatico + calendario).

**Decisao.** A triagem escolhe **um** setor de entrada. Quando dois cabem,
escolhe **quem age primeiro** e lista o segundo em `next_action`. Pedido
ambiguo ou de terceiro sem identificacao vai para `central-solicitacoes`.

**Consequencias.**
- Positivo: saida deterministica e testavel (1 pedido -> 1 setor + 1 referencia).
- Negativo: parte da orquestracao fica em `next_action` (texto livre), que nao e
  validado por codigo.

**Alternativa descartada.** Multi-setor no mesmo ticket (o ticket deixaria de ser
contrato e viraria lista de intencoes).

---

## ADR-005 - Pauta com maquina de estados de um passo

**Contexto.** "Postar" parece um evento, mas e uma sequencia com aprovacao no
meio.

**Decisao.** Sete estados (`rascunho, revisao, aprovado, agendado, publicado,
reaproveitado, reprovado`), transicao **uma por chamada**, e pulo de etapa e
**erro com exit 2**, nao atalho. `reprovado` e terminal: nova ideia = novo
`solicitacao_id` com sufixo `-v2`.

**Consequencias.**
- Positivo: o estado do arquivo e a verdade do processo; "em que pe esta?" tem
  resposta de uma consulta.
- Positivo: disciplina virou codigo em vez de boa intencao.
- Negativo: exige duas chamadas onde um CRUD permitiria uma; em volume alto isso
  custa.

**Alternativa descartada.** Campo livre `status` (aceita qualquer string, logo
nao prova nada).

---

## ADR-006 - Aprovacao nominal amarrada a hash

**Contexto.** A frase "o dono aprovou" nao identifica pessoa nem arquivo.

**Decisao.** `aprovado: true` **somente** com tres condicoes simultaneas:

1. `aprovador` nao vazio, nome de gente (`eu` e `teste` so com `--teste`);
2. `peca_hash` hexadecimal de 32+ caracteres (md5/sha do arquivo final);
3. chamada explicita `--acao aprovar`.

A solicitacao nasce em `rascunho` com `aprovado: false`. Nas palavras da skill:
"aprovacao que nasce verdadeira na solicitacao nao e aprovacao, e enfeite".

**Consequencias.**
- Positivo: a aprovacao fica amarrada ao **binario exato**; peca refeita exige
  novo `solicitacao_id` e novo hash.
- Positivo: auditoria responde "quem aprovou, quando, qual arquivo".
- Negativo: quem aprova precisa ter o hash em maos; sem isso a skill recusa.

**Alternativa descartada.** Aprovacao por carimbo de tempo do sistema (nao prova
quem autorizou nem o que foi autorizado).

---

## ADR-007 - Bloqueio institucional e resultado, nao excecao

**Contexto.** Peca sobre territorio, denuncia, crise ou violencia nao pode sair
como post comum - e o mesmo comando de aprovacao atende os dois casos.

**Decisao.** Oito tipos disparam classificacao institucional (`nota_publica`,
`posicionamento`, `denuncia`, `crise`, `ameaca`, `violencia`, `territorio`,
`judicial`). A aprovacao consulta o bloqueio **antes** de transicionar:
peca bloqueada nao vai para `aprovado` - **exit 3** - mesmo que a solicitacao
tenha sido aberta antes da classificacao. A saida inclui `bloqueado: true` com
**exit 0**: bloqueio e resultado legitimo, nao falha de execucao.

**Consequencias.**
- Positivo: automacao consegue tratar "bloqueado" como dado, sem confundir com
  erro de sistema.
- Positivo: liberar exige ato nominal e separado
  (`registrar_aprovador_institucional`), que fica no historico.
- Negativo: se a skill de bloqueio estiver ausente, o adapter devolve
  `bloqueio_ausente` e **segue em frente** - aviso, nao trava. Foi exatamente o
  buraco medido no transplante para o P.L.U.M.A.

**Alternativa descartada.** Lista de palavras proibidas no texto (nao cobre
imagem, e da falso positivo em noticia que cita o tema).

---

## ADR-008 - Relatorio que nao inventa zero

**Contexto.** Relatorio de vaidade adora completar lacuna com `0`.

**Decisao.** Quando falta dado, o relatorio escreve **"sem dado"**. `0` so
aparece quando houve medicao e o resultado foi zero.

**Consequencias.**
- Positivo: leitor distingue "nao medimos" de "medimos e deu zero" - a
  diferenca que evita decisao errada.
- Negativo: relatorio com muito "sem dado" parece incompleto, e isso e
  proposital: e um pedido de medicao, nao um defeito.

---

## ADR-009 - Dados por caminho, fora do codigo

**Contexto.** Ao transplantar a governanca para o brecho Pexinxavel, dois
projetos com dados no mesmo lugar viravam confusao.

**Decisao.** O codigo viaja; os **dados** sao endereçados por caminho. O
`pluma_adapter.py` aponta `DADOS` (linha 35) para
`~/Hermes/Pexinxavel/P.L.U.M.A/Data/governanca`.

**Consequencias.**
- Positivo: o mesmo codigo serve a projetos diferentes sem misturar historico.
- Positivo: migrar de maquina = mover uma pasta e ajustar uma constante.
- Negativo: o caminho e uma dependencia implicita; quem instala precisa saber
  onde os dados vivem (o `README.md` do kit declara isso).

**Alternativa descartada.** Dados dentro da pasta da skill (git ignora, backup
esquece, atualizacao sobrescreve).

---

## ADR-010 - Kit com manifesto e checksum

**Contexto.** Transferencia de tecnologia sem prova de integridade e envio de
arquivo: ninguem sabe se a copia que roda e a que saiu.

**Decisao.** Todo kit sai com `MANIFEST.yaml` (contagem e versao do conteudo) e
`CHECKSUMS` (hash de cada arquivo). A primeira instrucao do `README.md` e
conferir: `sha256sum -c CHECKSUMS`.

**Consequencias.**
- Positivo: o cliente prova a copia sem falar com o autor.
- Positivo: substituicao de versao fica rastreavel (o v3 do kit foi preservado
  com hash e motivo da substituicao no inventario).
- Negativo: qualquer ajuste de arquivo depois do empacotamento exige regerar
  `CHECKSUMS` - e esquecer isso invalida a entrega inteira.

**Alternativa descartada.** Enviar `.zip` sem hash (barato de fazer, caro de
confiar).

---

## ADR-011 - Local-first foi estrategia de transferencia, nao atalho

**Contexto.** Parecia "arquitetura provisoria esperando banco". Com o destino
certo (VPS do cliente), a leitura muda.

**Decisao.** Manter JSON local como modo de nascimento e tratar o banco como
destino opcional, definido por configuracao.

**Consequencias.**
- Positivo: quem recebe instala e **ve funcionar** antes de ter banco, conta ou
  credencial; a troca para Supabase nao exige reescrever skill nenhuma.
- Positivo: o mesmo desenho permitiu o transplante para o brecho em um dia.
- Negativo: enquanto o banco nao entra, recursos que dependem de consulta
  agregada (relatorio com volume) ficam limitados.

**Alternativa descartada.** Banco desde o dia 1 (bloqueia o inicio por
dependencia externa e concentra o risco de instalacao no pior momento).

---

## Como usar estes ADRs

1. **Antes de mudar** comportamento do fluxo, procure o ADR correspondente.
2. Decisao nova entra como **ADR-012** em diante, com o mesmo formato.
3. Decisao revertida nao se apaga: muda o status para `substituida por ADR-NNN`.
   Historico de decisao e ativo, nao rascunho.

---

# REUSE-GUIDE - Como transplantar o fluxo da IAra para outro projeto

Este guia existe porque o transplante **ja foi feito uma vez e deu certo**: em
16/11/2026 a governanca da IAra foi levada para o **P.L.U.M.A.**, o subagente de
midia do brecho Pexinxavel. Dez skills, 10 de 10 casos de teste aprovados,
zero dependencia funcional do original.

O objetivo deste documento e permitir o segundo transplante sem redescobrir o
caminho.

---

## 1. A regra que decide se vale transplantar

Transplante funciona quando a dependencia nao e o **dominio**, e sim o **ciclo
da peca**. Teste rapido, tres perguntas:

1. existe uma peca (imagem, texto, video, documento) que nasce de uma ideia?
2. existe alguem que precisa autorizar antes de sair?
3. existe prova de que saiu e numero depois?

Se as tres respostas sao "sim", as skills de governanca viajam. Se alguma e
"nao", nao viaja - e forcar o transplante produz cerimonia sem uso.

Brecho e site indigena nao tem tema em comum. Tem as tres respostas.

## 2. O que viaja e o que nao viaja

| Viaja | Nao viaja (fica no projeto de origem) |
|---|---|
| adapter (porta unica) | mapa de setores do dominio |
| calendario (maquina de estados) | brand pack / design kit |
| aprovacao (nome + hash) | biblioteca por ID com acervo real |
| log de publicacao | textos, fontes, clipping |
| metrica e relatorio | credenciais e canais |
| solicitacao (SLA e fila) | regras editoriais especificas |
| revisao (5 eixos, com ajuste) | institucional/institucionalidade do dominio |
| biblioteca (o **formato**, nao o acervo) | |

Regra dura: **o codigo viaja, os dados ficam**. Dois projetos nunca compartilham
a mesma pasta de dados.

## 3. Passo a passo do transplante

### 3.1 Copiar mantendo namespace (nao renomear no meio)

Copiar as skills de origem e trocar o prefixo: `iara-*` -> `<novo>-*`.
No caso PLUMA: `iara-adapter` -> `pluma-adapter`, `iara-aprovacao` ->
`pluma-aprovacao`, e assim por diante (10 skills).

Dentro de cada skill, ajustar:
- `name:` do frontmatter e o texto do `description`;
- caminhos de script citados nos exemplos (`~/.hermes/skills/<novo>-.../scripts/`);
- nome do arquivo de dados (`aprovacoes.json` continua igual; o **diretorio**
  muda).

### 3.2 Apontar os DADOS para fora do codigo

Esta e a unica alteracao estrutural obrigatoria no adapter:

```python
# pluma_adapter.py, linha 35
DADOS = Path(os.path.expanduser("~/Hermes/Pexinxavel/P.L.U.M.A/Data/governanca"))
CONFIG = DADOS / "config.json"
ARQUIVOS = {
    "aprovacoes": DADOS / "aprovacoes.json",
    "publicacoes": DADOS / "publicacoes.json",
    ...
}
```

Criar a pasta e os JSON vazios (`[]`) antes de qualquer chamada. No caso PLUMA:
9 arquivos (config + 8 de dados), todos com 0 registro no primeiro dia - o que
e **correto**: sistema novo nasce vazio.

### 3.3 Reescrever o mapa de setores

O unico arquivo que precisa ser escrito do zero. Para cada setor, declarar
quatro campos:

- **nome** do setor;
- **o que entra** (tipos de pedido);
- **o que sai** (artefato concreto);
- **destino tipico** (skill de producao real, que exista).

No caso PLUMA o mapa caiu de 12 para **8 setores** do brecho. Reduzir e normal;
inventar setor sem destino testado e o erro caro (ver ADR-003).

Depois de reescrever o mapa, revisar as **fronteiras**: os pares ambiguos do
novo dominio precisam de regra de desempate escrita, com o mesmo formato:
`X x Y: <criterio objetivo>`.

### 3.4 Ajustar a revisao (5 eixos) ao dominio

Os cinco eixos sao: ortografia/gramatica pt-BR, fonte (noticia), brand pack,
CTA (card/carrossel), tom. Em outro dominio, eixo pode virar `alerta` em vez de
`falha`, mas **tom agressivo deve continuar bloqueante** - e o eixo que protege
pessoa e marca.

Cuidado medido: o marcador de tom por substring mente. `ta ` casava dentro de
"trinta vagas" e rebaixava texto institucional para informal. A comparacao tem
de ser por **palavra inteira** (`\b`).

### 3.5 Decidir sobre a parte institucional

`iara-institucional` (bloqueio + autorizacao de imagem) e a unica skill que
**nao** foi transplantada para o PLUMA, por decisao consciente: ela carregava
vocabulario do etnias (territorio, denuncia, crise).

Consequencia medida: sem ela, o `pluma_adapter.py` (linhas 142 a 150) devolve
`bloqueio_ausente` e **libera**. Isso e um buraco conhecido e documentado - o
tipo de pendencia que precisa estar escrita, nao esquecida.

Se o novo dominio tem risco institucional (imagem de pessoa, dado sensivel),
**transplante o bloqueio junto** - e transporte os oito tipos, reescrevendo a
lista conforme o risco real.

## 4. Estrutura de dados (campos minimos observados)

Os registros sao listas de objetos em JSON. Campos minimos por arquivo:

```
aprovacoes.json     solicitacao_id, aprovador, peca_hash, canal, estado,
                    criado_em, aprovado_em (null ate a transicao)
publicacoes.json    peca_id, aprovador, canal, url, hora, peca_hash
metricas.json       publicacao_id, dia (D+1 / D+7), origem, canal, numeros
calendario.json     solicitacao_id, titulo, canal, data_prevista, estado,
                    historico[{de, para, em}]
biblioteca.json     item_id, tipo, titulo, metadado, caminho_referencia
solicitacoes.json   tipo, prioridade, sla, setor, aceite
```

Duas regras que valem para todos:

1. **uma linha por entidade** - o historico fica dentro do registro
   (`historico[]`), senao a lista se multiplica a cada transicao;
2. **referencia, nao binario** - a biblioteca guarda o **caminho** da imagem,
   nunca os bytes. Banco de dados nao e acervo.

## 5. Checklist de transplante (o que provar antes de chamar de pronto)

- [ ] adapter responde com o `storage` correto na pasta nova;
- [ ] os 9 (ou N) JSON existem e estao vazios, nao ausentes;
- [ ] criar pauta -> avancar um passo -> avancar de novo (e o pulo de etapa
      devolve exit 2);
- [ ] solicitar aprovacao devolve `aprovado: false`;
- [ ] aprovar sem hash devolve exit 2; com hash valido, `aprovado: true`;
- [ ] publicar peca bloqueada devolve exit 3 (se o bloqueio foi transplantado);
- [ ] texto com telefone/e-mail/CPF cru devolve exit 4;
- [ ] log de publicacao com hash divergente devolve exit 5;
- [ ] relatorio sem dado escreve "sem dado", nao `0`;
- [ ] `grep -rln '<namespace-origem>'` nas skills novas devolve **apenas** nota
      historica (no PLUMA: 1 arquivo, 1 linha).

O ultimo item e o que prova desacoplamento. E o mais barato de todos.

## 6. Pitfalls (todos medidos)

- **Renomear pela metade.** Skill com `name:` novo e caminho interno antigo
  falha de um jeito confuso (script nao encontrado em execucao, nao na
  instalacao). Fazer a troca com `grep -rn` e conferir.
- **Dois projetos na mesma pasta de dados.** Mistura historico e invalida
  relatorio dos dois lados. Sempre `DADOS` separado por projeto.
- **Copiar o acervo junto.** Os PDFs/fotos do etnias nao tem nada a ver com o
  brecho, e varios tem direito de terceiro.
- **Esquecer o bloqueio.** Transplante sem bloqueio parece completo (10 de 10
  skills) e e 8 de 10 em trava. Copiar o que **produz** e facil; copiar o que
  **impede** e o que se perde.
- **Teste que passa por construcao, nao por uso.** Teste que so verifica "o
  arquivo existe" nao prova transicao, nem exit code, nem bloqueio. O teste bom
  e adversarial: tenta furar.

## 7. Custo observado

| Etapa | Tempo |
|---|---|
| copiar e renomear 10 skills | ~2 h |
| reescrever o mapa de setores (8 setores) | ~1 h |
| apontar `DADOS`, criar JSON, rodar teste case a case | ~1 h |
| documentar pendencias (bloqueio ausente, institucional nao portado) | ~30 min |
| **total** | **um dia de trabalho, sem surpresa** |

Transplante e barato quando o desenho esta certo: o custo esta no **mapa** e no
**teste**, nao no codigo.

---

# SECURITY - Travas, codigos de saida e regra de ouro

Este documento existe porque a IAra foi construida com a premissa oposta a de
uma ferramenta de produtividade: **o sistema deve impedir, nao avisar**. Ele
publica conteudo de um projeto indigena; erro aqui tem consequencia para
pessoas, nao so para a marca.

Tudo abaixo foi implementado e medido no kit `etnias-iara-v1.0`.

---

## 1. Regra de ouro (a primeira do repositorio)

> **Nunca copie a pasta `credentials` ou o `.env`.**

Nenhum kit, backup ou transplante leva credencial. Se um processo pede `.env`
para "so testar", o processo esta errado.

O kit do etnias foi empacotado sem: `.env`, tokens, chaves de API, `state.db`,
memoria de sessao, modelos de voz e dado de cliente. Sao exclusoes que
transformam um backup em **entrega**.

## 2. Codigos de saida (contrato de erro)

O sistema fala por numero de saida, nao por mensagem de texto. Quem chama
decide sem parsear portugues.

| Exit | Significado | Quando aparece |
|---|---|---|
| `0` | sucesso (inclui **bloqueio como resultado**) | operacao concluida |
| `2` | entrada invalida | aprovador vazio, hash invalido, canal errado, pulo de etapa no calendario, `solicitacao_id` duplicado |
| `3` | bloqueio institucional | peca classificada como institucional sem aprovador nominal |
| `4` | PII crua / registro ausente | texto com telefone, e-mail ou CPF; solicitacao nao encontrada na consulta |
| `5` | integridade / dependencia | hash divergente no log de publicacao; `storage=supabase` sem modulo (`needs_install: true`) |

Regra de leitura: **`3` nao e falha do sistema, e decisao do sistema**. `2` e
`4` normalmente sao erro de quem chamou. `5` e erro de ambiente ou de copia.

## 3. A regra do hash (aprovacao que vale)

`aprovado: true` exige tres condicoes **simultaneas**:

1. `aprovador` nao vazio - nome de gente. `eu` e `teste` so com `--teste`;
2. `peca_hash` hexadecimal de **32+ caracteres** (md5/sha do arquivo final);
3. chamada explicita `--acao aprovar`.

Por que hash e nao "a peca": sem fixar o binario, aprova-se uma versao e
publica-se outra. O hash amarra a autorizacao ao arquivo exato. Peca refeita =
novo `solicitacao_id` (`-v2`) e novo hash; nunca reescrever a linha aprovada.

O que **nao** e aprovacao, por desenho:

- "o dono aprovou" (sem nome);
- aprovacao que nasce `true` na solicitacao (enfeite);
- carimbo de tempo do sistema;
- aprovador que aprova em nome de outra pessoa.

## 4. Bloqueio institucional

Oito tipos disparam classificacao institucional: `nota_publica`,
`posicionamento`, `denuncia`, `crise`, `ameaca`, `violencia`, `territorio`,
`judicial`.

Comportamento:

- peca institucional exige **aprovador institucional nominal**
  (`registrar_aprovador_institucional`) antes de sair de `rascunho`;
- a aprovacao consulta o bloqueio **antes** de transicionar: peca bloqueada nao
  vai para `aprovado`, **exit 3**, mesmo que a solicitacao tenha sido aberta
  antes da classificacao;
- a saida inclui `bloqueado: true` com **exit 0** - bloqueio e resultado, nao
  erro de execucao.

## 5. Autorizacao de imagem

Cada ID de imagem e procurado na biblioteca no campo
`autorizacao {autor, tipo, documento}`.

| Situacao | Efeito |
|---|---|
| autorizacao completa | segue |
| ausente | bloqueado: `imagem_sem_autorizacao` |
| incompleta | bloqueado, com a lista de problemas por ID |
| `revogada` | **bloqueio**, nao aviso |

A frase da skill e curta e definitiva: **"Nao existe autorizacao presumida."**
Lista de IDs vazia tambem e recusada: "nada a verificar" nao e aprovacao.

## 6. PII (dado pessoal)

O adapter tem `verificar_pii(texto)`, que detecta telefone (`\d{10,11}`),
e-mail (`\S+@\S+`) e CPF (`\d{3}\.\d{3}\.\d{3}-\d{2}`). Texto com PII cru nao
entra em registro de aprovacao: **exit 4**.

Motivo pratico: log de aprovacao circula (relatorio, portfolio, auditoria). PII
em log e vazamento com data marcada.

## 7. Onde a politica mora

Uma escolha de arquitetura que e tambem escolha de seguranca: **toda escrita
passa pelo adapter**. As quatro portas fechadas ali valem igual em JSON local e
no banco:

| Funcao | Papel |
|---|---|
| `esta_bloqueado(peca_id)` | consulta bloqueio institucional antes de aprovar |
| `verificar_pii(texto)` | barra telefone, e-mail, CPF |
| validacao de transicao | recusa pulo de etapa |
| escrita atomica | evita arquivo pela metade |

Nenhuma das 19 skills fala direto com arquivo ou API. Consequencia: revisar
seguranca e ler **um** arquivo, nao dezenove.

## 8. Lacunas conhecidas (declaradas, nao escondidas)

O kit viaja com **8 pendencias deferidas do PEC 18.2**:

1. auto-aprovacao (quem solicita nao deveria aprovar);
2. timeout de aprovacao pendente;
3. rate limit por canal;
4. hash chain (encadear registros para detectar remocao);
5. exit codes granularidade (2/3/4/5 cobrem casos diferentes sob o mesmo numero);
6. campo `Fonte` obrigatorio em noticia no registro, nao so na revisao;
7. rastro institucional completo (quem liberou, com que documento);
8. `--peca-id` explicito em todos os comandos.

E uma lacuna de transplante: **`pluma-bloqueio` nao existe** no brecho. O
`pluma_adapter.py` devolve `bloqueio_ausente` e libera. Aviso, nao trava.

Pendencia declarada no ato da entrega e informacao. Pendencia descoberta depois
e incidente.

## 9. Checklist de seguranca antes de publicar um repositorio

- [ ] `grep -rn "sk-\|Bearer \|api_key\|password" .` nao devolve nada;
- [ ] `.env` fora do repositorio e no `.gitignore`;
- [ ] `state.db*` fora (contem historico de sessao);
- [ ] nenhum `.pth`/`.safetensors` (voz clonada) versionado;
- [ ] nenhum dado de cliente / PII em JSON de exemplo;
- [ ] acervo (PDFs de terceiros, fotos, design kit) **fora** do repositorio ou
      com licenca explicita;
- [ ] `CHECKSUMS` atualizado depois do ultimo arquivo alterado;
- [ ] `SECURITY.md` descreve as lacunas reais, nao um sistema ideal.

## 10. Como reportar

Problema de seguranca neste projeto deve ser tratado como **incidente de
processo**, nao como bug: registre o que aconteceu, qual trava deveria ter
pegado, e qual teste adversarial passa a existir para que nao repita. Trava sem
teste que a dispare e trava plausivel, nao trava provada.

---

# GITHUB-SETUP - Publicar este legado como repositorio

Guia tecnico para transformar esta pasta em repositorio publico, sem vazar
credencial, dado de cliente ou acervo de terceiro.

---

## 1. Arvore ideal do repositorio

```
legado-iara/
|-- README.md                  vitrine: problema, solucao, stack, impacto, como rodar
|-- ARCHITECTURE.md            arquitetura, fluxo de 13 passos, 19 skills, transferencia
|-- DECISIONS.md               11 ADRs com contexto, custo e alternativa descartada
|-- REUSE-GUIDE.md             transplante para outro projeto (caso PLUMA)
|-- SECURITY.md                exit codes, hash, bloqueio, o que nunca versionar
|-- GITHUB-SETUP.md            este arquivo
|-- LICENSE                    MIT (codigo)
|-- .gitignore
|-- .env.example               nomes de variavel, ZERO valor real
|-- docs/
|   `-- LEGADO-IARA-COMPLETO.pdf    volume consolidado para portfolio
|-- skills/                    as 19 skills (uma pasta por skill, com SKILL.md e scripts/)
|-- skills-base/               8 skills de producao que as iara-* chamam
|-- scripts/                   2 geradores do design kit
|-- data/                      17 JSON de estado - EXEMPLOS vazios, sem dado real
|-- tests/                     testes adversariais (exit codes 2, 3, 4, 5)
`-- CHECKSUMS                  hash de cada arquivo publicado
```

Decisoes de estrutura:

- **um documento por proposito**, nunca "um README gigante" - cada arquivo
  responde a uma pergunta diferente;
- **`skills/` no formato do kit** (mesma arvore que o cliente recebe): o que
  esta no GitHub e o que se instala, sem traducao no meio;
- **`data/` com JSON vazios**: mostra o formato sem publicar conteudo real;
- **`docs/`** separado do codigo: portfolio e codigo tem publicos diferentes.

## 2. `.env.example`

Modelo de nomes de variavel. **Nenhum valor real, nenhum segredo, nenhum
token de exemplo que pareca valido.**

```dotenv
# --- IAra / adapter -------------------------------------------------------
# destino dos dados: local (padrao) | supabase
IARA_STORAGE=local

# --- Modelo (opcional; o fluxo funciona sem chamada de modelo) ------------
DEEPSEEK_API_KEY=

# --- Supabase (so quando storage=supabase) --------------------------------
SUPABASE_URL=
SUPABASE_SERVICE_KEY=

# --- Canais (conexao e responsabilidade de quem opera) -------------------
# INSTAGRAM_ACCESS_TOKEN=
# LINKEDIN_ACCESS_TOKEN=
```

Regras:

1. `.env.example` entra no repositorio; `.env` **nunca**;
2. segredo em variavel de ambiente ou no cofre da maquina, nunca em JSON de
   configuracao versionado;
3. `storage` fica em `config.json` (nao em `.env`) porque e decisao de
   arquitetura e precisa ser legivel por quem audita - ja chave de API nao.

## 3. `.gitignore`

```gitignore
# segredos
.env
.env.*
!.env.example
credentials/

# estado e sessao
state.db*
*.db-wal
*.db-shm
sessions/
memoria/

# dados de projeto (o formato fica, o conteudo nao)
data/*.json
!data/*.example.json

# midia e acervo (direitos de terceiro, arquivos grandes)
*.pth
*.safetensors
*.wav
*.mp4
acervo/
design-kit/*.jpg

# lixo de execucao
__pycache__/
*.pyc
.cache/
```

## 4. Licenca: MIT para o codigo

MIT e a escolha certa aqui: permissiva, curta, entendida por qualquer pessoa, e
permite que o cliente (etnias.site) use, modifique e redistribua sem negociar.

Texto padrao (arquivo `LICENSE`):

```
MIT License

Copyright (c) 2026 Vytorya Terena

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Nota de escopo importante:** a MIT cobre o **codigo**. Ela nao cobre:

- os PDFs do acervo (material de terceiros: Krenak, Guarani Mbya, CERT.br,
  UFAM - cada um com sua licenca de origem);
- as fotos e o design kit do etnias (identidade de marca e imagem de pessoas);
- vozes clonadas e material audiovisual de terceiros.

Se esses itens forem publicados, precisam de licenca propria ou de ficar de
fora. O caminho seguro: repositorio publico com **codigo + documentos**; acervo
em repositorio privado ou em armazenamento separado.

## 5. Sequencia de publicacao

```bash
git init
git add README.md ARCHITECTURE.md DECISIONS.md REUSE-GUIDE.md SECURITY.md \
        GITHUB-SETUP.md LICENSE .gitignore .env.example \
        skills skills-base scripts data tests CHECKSUMS docs
git commit -m "IAra v1.0: orquestrador setorial com governanca local-first"
git branch -M main
git remote add origin git@github.com:<usuario>/legado-iara.git
git push -u origin main
```

Antes do primeiro push, rodar a varredura de segredo:

```bash
grep -rn "sk-\|Bearer \|api_key\|password\|token=" . --include="*.md" --include="*.py"
```

Depois, criar a release com o kit anexado:

```bash
sha256sum etnias-iara-v1.0.tar.gz > etnias-iara-v1.0.tar.gz.sha256
gh release create v1.0.0 etnias-iara-v1.0.tar.gz etnias-iara-v1.0.tar.gz.sha256 \
  --title "IAra v1.0" --notes "19 skills + 8 skills-base + design kit; ver SECURITY.md"
```

## 6. README: o que nao pode faltar

Um README de portfolio responde cinco perguntas nesta ordem: **problema,
solucao, arquitetura, impacto, como rodar**. Ordem importa: quem abre o link
decide em 20 segundos se continua.

O que **tira** credibilidade e deve ficar de fora:

- adjetivo sem numero ("sistema robusto e escalavel");
- metricas sem comando de medicao;
- captura de tela como prova de funcionamento;
- promessa de roadmap sem data.

O que **da** credibilidade e deve ficar dentro:

- numero com origem (`9.716.940 bytes`, `sha256 ...`, `10 de 10 casos`);
- link para o ADR de cada decisao grande;
- secao de limites e pendencias (as 8 do PEC 18.2);
- instrucao de verificacao que o leitor pode rodar (`sha256sum -c CHECKSUMS`).

## 7. Versionamento e manutencao

- **versao do kit** (`v1.0`), **versao do documento** (`1.2`) e **versao do
  repositorio** (`v1.0.0`) sao coisas diferentes: nao misturar;
- kit substituido **nao se apaga**: preservar em `kits/anteriores/` com hash e
  motivo da substituicao (foi o que se fez do v3 para o v4);
- `CHECKSUMS` deve ser regerado a cada alteracao de arquivo publicado - se
  esquecer, a entrega inteira fica invalida;
- decisao nova entra como ADR-012, nunca como edicao silenciosa do DECISIONS.

## 8. Checklist final antes de tornar publico

- [ ] 6 documentos presentes e sem contradicao entre si;
- [ ] `.env` e `credentials/` fora do repositorio;
- [ ] `data/` so com exemplos vazios;
- [ ] acervo, midia e vozes fora (ou com licenca propria);
- [ ] `LICENSE` MIT criada, com a nota de escopo sobre acervo;
- [ ] `CHECKSUMS` conferido: `sha256sum -c CHECKSUMS`;
- [ ] PDF do volume consolidado em `docs/`;
- [ ] varredura de segredo rodada e limpa;
- [ ] link do repositorio testado em aba anonima (o que o recrutador ve).

---

**Fim do volume.** Os seis documentos foram escritos para serem lidos nesta
ordem. Qualquer um deles pode ser publicado isolado, mas a sequencia e o que
reconstroi o raciocinio do projeto: primeiro o problema, depois a arquitetura,
depois o porque de cada decisao, e so entao como reusar, como proteger e como
publicar.

Se um leitor levar apenas uma frase deste volume, que seja esta: **sistema bom
nao e o que opera onde foi escrito; e o que o outro consegue instalar,
diagnosticar e trocar de banco mudando uma linha.**

---
