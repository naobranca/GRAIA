# ARTEFATO 1 — RELATÓRIO DE FLUXOS E FERRAMENTAS REUTILIZÁVEIS

**Projeto:** Etnias.site 2.0 / Projeto Opy — IAra e agentes setoriais
**Escopo:** varredura do Hermes atual (profile `default`, 7 profiles, 196 skills, 249 scripts, 10 cron jobs, 3 MCP servers) para reuso por referência na IAra e replicação no SEA.
**Data da varredura:** 05/11/2026, leitura ao vivo.
**Regra cumprida:** nada foi movido, alterado, desativado ou copiado. Somente leitura.
**Sem segredos:** este artefato não contém valores de chave. Nomes de credencial estão no Artefato 2.

---

## 1. INVENTÁRIO DE FLUXOS EXISTENTES

Estados possíveis: **ativo** (executa agora, com sucesso medido), **dormente** (existe e já rodou, mas está pausado), **experimental** (roda, sem garantia de estabilidade), **quebrado** (última execução com erro). Maturidade e esforço de reutilização: baixo / médio / alto.

| # | Fluxo | Propósito | Gatilho | Entradas → Saídas | Frequência | Estado | Maturidade | Esforço de reuso |
|---|---|---|---|---|---|---|---|---|
| F01 | Triagem por setores (I.T.A.) | receber pedido e acionar o dono correto | toda mensagem no `default` | pedido em texto → chamada de wrapper (`arara`, `pluma`, `curator`, `cultural`, `caos`, `impl`, `semea`) | contínuo | ativo | alta | médio (mapa hoje é do brechó) |
| F02 | Protocolo PEF/PEC | executar trabalho em fases com ticket, checkpoint e prova | envelope PEF | envelope → ticket com passos, provas e pendências | por demanda | ativo | alta | médio |
| F03 | Transferência de fluxo (SEMEA) | instalar fluxo em outro Hermes e parametrizar | envelope `tipo: transferencia` | fluxo + parâmetros → instalação + teste | por demanda | experimental | média | médio |
| F04 | Isolamento por profile | separar domínio, skills, env, memória | criação de profile | profile → sessão isolada | estrutural | ativo | alta | baixo |
| F05 | Memória em camadas + RAG de memória | manter contexto entre sessões | gravação de fato | fato → MEMORY/USER/OptMem + `traqr_memories` com embedding | contínuo | ativo com risco (teto ~99%) | alta | alto (namespace novo + RLS) |
| F06 | Agendador com entrega por canal | rodar tarefa em hora marcada e entregar | cron | job → execução + mensagem | 3 min a diário, conforme job | ativo (4 de 10 jobs) | alta | baixo |
| F07 | Prova de execução e de roteamento | demonstrar que agente rodou e que profile foi acionado | pedido de verificação | sessão → evidência em log/banco | por demanda | ativo | alta | baixo |
| F08 | Vigia de canal e reconexão | manter WhatsApp vivo sozinho | timer de 3 min | health check → reconexão + aviso | 3 min | ativo | alta | baixo |
| F09 | Espelhamento de resposta no WhatsApp | entregar saída de terminal no chat | cron ou resposta | texto → mensagem no chatId | contínuo | ativo | alta | baixo |
| F10 | Leitura de grupos (escuta bruta) | ler conversa e atender pedido de pesquisa | mensagens de grupo | mensagens → resposta ou relatório | 5 min | ativo | média | médio (falta taxonomia e LGPD) |
| F11 | Publicação no Instagram | publicar peça pronta | peça aprovada | mídia + legenda → post | por demanda | experimental (sem métricas) | média | alto (app próprio) |
| F12 | Monitor de vendas em grupos | detectar venda declarada em grupo | cron a cada 10 min | mensagem → registro | pausado | dormente + última execução com **erro** | baixa | alto (contexto brechó) |
| F13 | Pesquisa de tendências agendada | levantar tendência por nicho | cron 2ª e 5ª 09:00 | tema → relatório | 2x/semana | dormente + última execução com **erro** | média | médio |
| F14 | Produção estática (card/cartaz 1080x1350) | gerar peça gráfica | pauta aprovada | texto + brand pack → PNG | por demanda | ativo | alta | baixo |
| F15 | Série de artes em lote | gerar N peças de uma pauta | lista de pautas | pautas → N PNGs | por demanda | ativo | alta | baixo |
| F16 | Carrossel | ordenar N artes em sequência | artes prontas | N PNGs → carrossel | por demanda | ativo | média | baixo |
| F17 | Arte multilíngue | traduzir peça pronta | arte + idiomas | arte → N versões | por demanda | experimental | média | médio |
| F18 | Geração de imagem por modelo | criar imagem ou editar foto | prompt ou foto | prompt → imagem | por demanda | experimental | média | médio |
| F19 | Vídeo dark (motion + narração + trilha) | vídeo sem apresentador | roteiro aprovado | roteiro → MP4 9:16 | por demanda | ativo (4 renders Etnias prontos) | alta | baixo |
| F20 | Vídeo misto (biblioteca + IA) | montar com material institucional | material selecionado | clipes + overlay → MP4 | por demanda | ativo | média | médio (falta registro de autorização) |
| F21 | Legenda cinética | legenda por tempo de fala | áudio ou vídeo | áudio → vídeo legendado | por demanda | ativo | alta | baixo |
| F22 | Curadoria e corte de fonte externa | achar trecho e montar | demanda de corte | fonte → clipes | por demanda | ativo | média | médio (direito por clipe) |
| F23 | Prova visual de render | medir se a peça saiu como pedida | arquivo renderizado | arquivo → contact sheet + medidas | por demanda | ativo | alta | baixo |
| F24 | Relatório analítico em texto puro | entregar análise objetiva | pedido ou cron | dados → relatório | por demanda | ativo | alta | baixo |
| F25 | Documento e PDF paginado | montar portfólio, dossiê, doc ilustrado | pedido | prints e textos → PDF | por demanda | ativo | alta | baixo |
| F26 | Editais e certidões | coletar e conferir documento oficial | pedido | portal → PDF conferido | por demanda | ativo | média (captcha é manual) | médio |
| F27 | Memória institucional em banco | guardar acervo e histórico | gravação | mídia + metadado → Supabase | contínuo | ativo | média | alto (isolamento por tenant) |
| F28 | Auditoria de integridade de cópia | provar que a cópia está íntegra | migração ou backup | arquivos → md5/checksum | por demanda | ativo | alta | baixo |
| F29 | Estratégia e pauta de marketing | decidir o que publicar e quando | pedido | contexto → plano e calendário | por demanda | dormente (só conhecimento, sem execução) | média | baixo |
| F30 | Aprovação de conteúdo | liberar peça para publicação | peça pronta | peça → OK informal no chat | contínuo | **quebrado por desenho**: não há registro de aprovador | baixa | alto (construir) |

---

## 2. INVENTÁRIO DE FERRAMENTAS E INTEGRAÇÕES

### 2.1 Internas (agentes, módulos, bibliotecas, conhecimento)

| Item | Função | Tipo de acesso | Limites conhecidos | Dependência |
|---|---|---|---|---|
| Motor Hermes v0.19.0 | sessão, ferramentas, skills, cron, delegação | CLI / processo local | uma sessão por vez por profile; sem RBAC | Python 3.13.5, git em `~/hermes-agent` |
| 7 profiles | isolamento de domínio e credencial | diretório `~/.hermes/profiles/` | chave não herda do `.env` raiz; não é usuário | motor |
| 196 skills | procedimento reutilizável em markdown | `skill_view` / leitura de arquivo | curadoria automática não edita skills manuais | nenhuma |
| 249 scripts | automação pontual | terminal | muitos são de uso único do brechó | Python, Node, bash |
| Delegação (subagentes) | paralelizar trabalho pesado | `delegate_task` | profundidade 1; sem aninhamento; modelo fixo `gemini-3.5-flash-lite` | chave Google |
| Memória em camadas | contexto durável | MEMORY.md, USER.md, OptMem, MCP `traqr-memory` | MEMORY em 62% e USER em ~99% do teto | Supabase + embeddings |
| RAG de memória | busca semântica sobre fatos | MCP `traqr-memory` (store/search/context/read/correct) | recuperação por similaridade, não por documento; sem índice de acervo | `GOOGLE_API_KEY`, pgvector no Supabase |
| Base de conhecimento dedicada | — | — | **AUSENTE**: não existe diretório de knowledge base; conhecimento vive em skills, memória e relatórios | — |
| Calendário editorial | — | — | **AUSENTE** como objeto com estado | — |
| Sistema de aprovação | — | — | **AUSENTE** | — |
| RBAC / permissão por pessoa | — | — | **AUSENTE** | — |
| Log unificado entre agentes | histórico de sessão por profile | SQLite `state.db` | visão fragmentada; sem consulta cruzada | motor |

### 2.2 Externas conectadas

| Serviço | Função | Tipo de acesso (oficial / webhook / navegador / CLI) | Limites conhecidos | Dependência |
|---|---|---|---|---|
| Instagram | publicar e ler conta | **API via CLI Composio** (intermediada, não direta) | escopo de app limita comentário e DM; sem coleta de métrica; 1 conta ACTIVE (@pexinxavel) | Composio, conta business Meta |
| LinkedIn | — | — | **AUSENTE** | — |
| Facebook / TikTok / YouTube | — | — | **AUSENTE** | — |
| Gmail | e-mail | CLI Composio + IMAP | 1 conexão ACTIVE e 1 EXPIRED (risco de escolher a morta) | Composio, senha de app IMAP |
| Google Sheets / Drive | planilha e arquivo | API oficial (service account) | depende de pasta compartilhada manualmente | service account |
| Supabase | banco, mídia, memória | API oficial REST + service role | 15 tabelas; service role vale o banco inteiro; sem RLS por tenant | projeto `ndmdcdijqxltctcwfoau` |
| WhatsApp | notificação e espelhamento | **automação de sessão por QR** (não oficial) | sessão cai; `@lid` devolve sucesso sem entregar; número único | bridge Baileys `:3000` |
| WhatsApp (grupos) | leitura de conversa | automação de sessão | sem base legal nem anonimização | bridge |
| Nuvemshop | admin da loja | API oficial via MCP (OAuth) | somente leitura | fora do escopo IAra |
| Mercado Pago / Enjoei / Shopee | painel de marketplace | **automação de navegador (CDP)** | quebra com mudança de layout; sem log auditável | Chromium `:9222` |
| Modelos de linguagem | geração e análise | API oficial | pago por token; sem cota por agente | DeepSeek, Google, OpenRouter |
| Piper TTS | narração | CLI local | voz única pt-BR; offline | `~/.venvs/piper` |
| Volito | motion graphics, som, render | MCP stdio | props só chegam via item de pack | Node 22.23.4 |
| ffmpeg / ffprobe | mídia | CLI local | — | binário do sistema |
| Pillow + fontes | composição gráfica | biblioteca local | — | Python |

---

## 3. MAPA DE REUTILIZAÇÃO POR SETOR DA IARA

Setoriais que você listou (12) + 3 que a varredura mostra como pertinentes: **Documentos e Editais**, **Marca e Design System**, **Publicação e Distribuição**.

| Agente setorial | Coberto hoje por | Precisa adaptar / estender | Não existe hoje |
|---|---|---|---|
| **IAra Marketing** | F29 (pauta e estratégia) + 14 skills `pluma-marketing` (conteúdo, copy, CRO, comunidade) | pauta precisa de fonte verificada; estratégia precisa de meta mensurável | plano de campanha com orçamento e metas; teste A/B real com dado de rede |
| **IAra Social Media** | F11 (Instagram), F14–F16 (peça e carrossel), F19–F21 (vídeo e legenda) | app Meta próprio; nomenclatura por rede; adaptação de formato por plataforma | LinkedIn, Facebook, TikTok, YouTube; comentário e DM |
| **IAra Gestão de Redes** | F23 (prova de render), F24 (relatório) | coletor de métrica não existe: começar do zero com Graph API | série temporal de alcance, impressão, seguidores, retenção |
| **IAra Atendimento** | F10 (leitura de grupo), F01 (triagem) | classificação por assunto e escalada; resposta de FAQ vem do agente de suporte, não da IAra | integração com o agente de suporte do Etnias; fila de intervenção humana |
| **IAra Conteúdo Estático** | F14, F15, F16, F17, F18, F23 | brand pack Etnias congelado (hoje há 8 variações de script) | versão por rede em 1:1 / 4:5 / 9:16 de forma nativa |
| **IAra Conteúdo Audiovisual** | F19, F20, F21, F22, F23 | registro de autorização por clipe; licença da voz Piper | biblioteca de trilha licenciada |
| **IAra Analytics / Relatórios** | F24 (relatório), F28 (auditoria), Supabase | precisa de métrica de rede para ter o que relatar | painel com visualização; comparativo entre períodos |
| **IAra Calendário Editorial** | F06 (cron), F29 (pauta) | cron executa, mas não guarda estado editorial | calendário como objeto: rascunho, revisão, aprovado, agendado, publicado, reaproveitado |
| **IAra Radar de Notícias** | F13 (pesquisa, dormente com erro), extração de página, F24 | fonte e tema precisam ser indígenas e verificados; hoje o tema padrão é moda | histórico de clipping; verificação de fonte como etapa obrigatória |
| **IAra Escuta Comunitária** | F10 (grupos), varredura de redes | taxonomia de dúvida/reclamação/sugestão; anonimização | base legal LGPD, retenção, painel de temas |
| **IAra Memória Institucional** | F27 (Supabase), F25 (PDF), F28 (integridade) | contrato com a biblioteca do Etnias: IAra guarda ID, não cópia | catálogo com crédito, autorização e ciclo de vida |
| **IAra Central de Solicitações** | F02 (PEF/PEC), F01 (triagem) | PEF é técnico; precisa virar intake com prazo e contrato de saída | fila por setor, SLA, painel de solicitação |
| **IAra Documentos e Editais** (novo) | F25, F26 | conferência de validade e captcha são manuais | repositório de certidão com data de validade e alerta de vencimento |
| **IAra Marca e Design System** (novo) | brand pack Etnias/Opy em `~/.hermes/assets` + motion em `~/motion/etnias-video` | congelar manual: paleta `#120D08`, `#2E251B`, `#C58B56`, `#B84A27`, fontes, uso do símbolo Opy | manual de marca versionado; nada além do protótipo |
| **IAra Publicação e Distribuição** (novo) | F06 (cron), F09 (entrega), F11 (IG) | isolamento de credencial por canal; log de publicação | agendador multicanal com estado de post |

---

## 4. ARQUITETURA DE REFERÊNCIA DA IARA

### 4.1 Camadas

```
+------------------------------------------------------------------------------------+
| L0  ORQUESTRACAO - IARA (profile `iara`)                                           |
|     mapa setorial | fila de solicitacao | aprovacao unica | log unificado           |
|     autonomia: PRODUCAO livre | OPERACIONAL sob autorizacao | INSTITUCIONAL humana  |
+---------+----------+----------+----------+----------+----------+----------+---------+
          |          |          |          |          |          |          |
      [mkt]     [social]   [redes]   [atend]   [estatico] [audiov]  [analytics]
          |          |          |          |          |          |          |
+---------v----------v----------v----------v----------v----------v----------v---------+
| L1  AGENTES SETORIAIS - 1 profile cada, com skills, namespace, credencial e cota     |
|     referenciam L2 e L3 por caminho, MCP ou CLI. Nao possuem copia de ferramenta.    |
+--------------------------------------+----------------------------------------------+
                                       |
+--------------------------------------v----------------------------------------------+
| L2  FERRAMENTAS COMPARTILHADAS (referencia, nao copia)                              |
|     Pillow+fontes | ffmpeg | Piper | Volito MCP | yt-dlp | gerador de PDF | prova   |
+--------------------------------------+----------------------------------------------+
                                       |
+--------------------------------------v----------------------------------------------+
| L3  INTEGRACOES EXTERNAS (credencial isolada por setorial)                          |
|     Instagram | LinkedIn (construir) | FB/TT/YT (preparar) | Supabase | Google      |
|     WhatsApp (notificacao) | modelos de LLM | imagem                                     |
+--------------------------------------+----------------------------------------------+
                                       |
+--------------------------------------v----------------------------------------------+
| L4  NUCLEO ETNIAS - dono do dado institucional                                      |
|     EtnIA | suporte | biblioteca | calendario | paginas, grupos, blogs, Mercado       |
|     REGRA: IAra referencia por ID. Nunca copia catalogo, nunca duplica calendario.   |
+------------------------------------------------------------------------------------+
```

### 4.2 Acesso sem mover ferramenta
- **Skill:** referência por nome (`skill_view`), nunca cópia para dentro do setorial. Uma skill de produção vive em `~/.hermes/skills/` e é lida por qualquer agente.
- **Script:** referência por caminho absoluto em `~/.hermes/scripts/`. O agente chama, não duplica.
- **MCP:** endpoint declarado no `config.yaml` de cada profile. Três já existem: memória, Nuvemshop (fora de escopo), Volito.
- **API interna:** Supabase e Google Workspace por chamada autenticada, com escopo mínimo.
- **CLI:** Composio e ffmpeg por execução de processo.

### 4.3 Aprovação, autonomia e auditoria
| Nível | Pode | Exige | Trilha |
|---|---|---|---|
| Produção | criar, editar, renderizar, versionar | nada além de cota | log de sessão + arquivo de saída |
| Operacional | publicar, agendar, notificar, responder FAQ | autorização prévia registrada | log de publicação com canal, hora e aprovador |
| Institucional | posicionamento oficial, denúncia, crise, tema sensível | aprovação humana nominal | ticket de aprovação + hash da peça aprovada |

**Trilha de auditoria mínima por publicação:** id da peça, versão, agente que produziu, aprovador, canal, hora, URL do post, métrica coletada em D+1 e D+7.
**Lacuna de auditoria hoje:** o log existe por profile, não por pessoa. Prova o fluxo, não o responsável.

### 4.4 Estratégia de replicação para o SEA
| Categoria | O que é | Como vai |
|---|---|---|
| Copiável por configuração | `config.yaml` de profile, mapa de roteamento, política de canal, escopo de skill, brand pack, prompts e skills neutras | cópia de arquivo + troca de nome e namespace |
| Adaptação de ambiente | caminho de Python/venv, Node/nvm, binário Volito, fontes instaladas, cron do host, porta da bridge, capacidade de disco | reinstalar e ajustar caminho; validar com prova de render |
| Reautenticação obrigatória | toda credencial: LLM, Supabase, Composio, Google, WhatsApp (QR) | nova emissão no destino, nunca transporte de chave |
| Nunca replicar | memória, histórico de sessão, acervo do brechó, tabelas e buckets atuais | criar namespace e bucket próprios no SEA |

---

## 5. LACUNAS E RISCOS

### 5.1 Ausente para cobrir o escopo do Hermes Etnias
1. RBAC multiusuário com 6 perfis e trilha por pessoa.
2. Fila de aprovação com estado e aprovador registrado.
3. Coletor de métricas de rede social.
4. LinkedIn, Facebook, TikTok, YouTube.
5. Calendário editorial como objeto.
6. Contrato com a biblioteca de arquivos do Etnias.
7. Registro de consentimento e direito de imagem.
8. Link rastreável e evento de conversão no site.
9. Log unificado entre agentes.
10. Base de conhecimento versionada (não existe diretório de knowledge base; o conhecimento está disperso em skills, memória e relatórios).

### 5.2 Riscos de dependência
| Risco | Onde | Impacto | Mitigação |
|---|---|---|---|
| Automação de navegador no lugar de API | Enjoei, Shopee, Nuvemshop, Mercado Pago | quebra silenciosa, sem log auditável | não replicar na IAra; API oficial ou processo assistido |
| Instagram intermediado por Composio | único canal social ativo | perda de canal e de métrica | app Meta próprio do Etnias |
| Sessão WhatsApp por QR | notificação e espelhamento | sessão cai, `@lid` entrega falsa | vigia já existe (F08); destino explícito |
| Conexão Gmail EXPIRED | Composio | fluxo pode escolher a conexão morta | remover a morta ou fixar alias |
| `SUPABASE_SERVICE_ROLE_KEY` em 6 profiles | dados | acesso total ao banco a partir de qualquer agente | chave restrita + RLS por namespace |
| Teto de memória | MEMORY 62%, USER ~99% | contexto institucional não cabe | nascer com namespace no Supabase |
| Rate limit e permissão de app | Meta, LinkedIn | publicação falha em lote | fila com retry e backoff |
| Licença de voz e de sample | Piper, Volito | uso institucional questionável | ler licença antes de publicar |
| Disco | host | 16 GB usados, 15 GB livres (53%) | produção de vídeo em lote planejada |

### 5.3 Recomendações priorizadas
1. **Reutilizar já:** F04, F06, F07, F14–F16, F19, F21, F23, F24, F25, F26, F28. São os fluxos com maior maturidade e menor esforço.
2. **Adaptar antes de escalar:** F01 (mapa setorial), F05 (namespace e RLS), F11 (app próprio), F19/F20 (brand pack Etnias e autorização de clipe).
3. **Construir:** aprovação, RBAC, métrica, calendário editorial, biblioteca por ID, log unificado.
4. **Buscar fora, porte moderado:** Langfuse (observabilidade de agente), Postiz (agendamento multicanal), Authentik ou Keycloak (identidade e RBAC), MinIO (S3 local para mídia), faster-whisper (transcrição local). n8n só se houver automação fora do agente — hoje é redundante com o cron.

---

## 6. PLANO DE REPLICAÇÃO PARA O SEA

### 6.1 Ordem por dependência
| Etapa | O que replicar | Tipo |
|---|---|---|
| 1 | motor Hermes no SEA + diretório `~/.hermes` próprio | ambiente |
| 2 | profiles dos setoriais, com `config.yaml` e mapa de roteamento | configuração |
| 3 | skills neutras + brand pack Etnias/Opy + assets | configuração + dado institucional |
| 4 | binários e venvs: ffmpeg, Piper, Node/Volito, fontes | ambiente |
| 5 | MCP servers: memória (namespace `iara-*`), Volito | configuração + reautenticação |
| 6 | Supabase do SEA: projeto, schema, bucket, RLS | ambiente + credencial nova |
| 7 | Composio / Meta / LinkedIn: nova conexão por canal | reautenticação |
| 8 | WhatsApp: número e instância próprios, novo QR | reautenticação |
| 9 | cron jobs, com fuso e canal de entrega conferidos | configuração |
| 10 | log unificado e fila de aprovação | construção nova no SEA |

### 6.2 O que vai por configuração, por exportação e por reautenticação
- **Configuração:** todos os `config.yaml` de profile, mapas de roteamento, políticas de canal, escopo de skill, `item.json` e `frame.js` do motion, templates de relatório.
- **Exportação de fluxo:** skill em markdown (texto puro, portátil), script Python/Node, definição de cron (nome, cron expression, script, destino), esquema SQL das tabelas novas.
- **Reautenticação:** toda chave de LLM, Supabase (URL + chave restrita nova), Composio (login e reconexão por conta), Google (service account nova), WhatsApp (QR novo), LinkedIn e Meta (app novo).
- **Transporte proibido:** `.env` com valor, dump de memória, histórico de sessão, acervo de cliente.

### 6.3 Checklist de validação pós-replicação
1. `hermes --version` no SEA confirma mesmo motor.
2. `iara -z "teste"` responde e grava memória apenas no namespace dela (prova: busca no namespace vizinho retorna vazio).
3. Skill neutra carrega e produz 1 card 1080x1350 medido por `ffprobe`/inspeção de pixel.
4. `volito mcp` responde a `motion_list`; 1 render de 5 s em webm VP9 com alpha confirma o formato.
5. Piper gera WAV de narração com duração esperada.
6. Cron de teste dispara, entrega no canal configurado e `cronjob list` mostra `last_status: ok`.
7. Instagram: 1 publicação de teste com registro de aprovador, hora e URL.
8. Supabase: escrita e leitura restritas ao schema da IAra; tentativa em tabela vizinha é negada.
9. Log unificado mostra o fluxo inteiro por `id` de solicitação.
10. Nenhuma credencial do Hermes original existe no SEA (verificação por nome de variável, sem imprimir valor).

---

# RESUMO EXECUTIVO (10 linhas)

1. A IAra pode nascer publicando conteúdo estático com identidade Etnias hoje: card, série, carrossel e prova de render já estão maduros e o brand pack oficial existe.
2. Pode nascer também produzindo vídeo dark completo: motion do Volito, narração local em Piper, trilha própria e mídia finalizada em ffmpeg, com render já comprovado em 4 arquivos de 30 a 35 segundos.
3. Pode nascer entregando documento, dossiê, portfólio e editais conferidos, com rastreabilidade de fonte.
4. Pode nascer agendando e notificando: o cron já é estável e o canal de entrega funciona, com vigia de sessão.
5. Pode nascer com memória separada por setorial: o MCP de memória já aceita namespace, basta nomear antes da primeira gravação.
6. Precisa de adaptação o roteamento: o mapa atual é do brechó e não dos setores do Etnias.
7. Precisa de adaptação a publicação: o Instagram é o único canal ativo, via intermediário, e sem métrica.
8. Precisa de construção nova: aprovação com aprovador registrado, RBAC por pessoa, calendário editorial com estado, biblioteca por ID e log unificado.
9. Precisa ser buscado fora: agendador multicanal, observabilidade de agente, identidade e licença de trilha; nada disso vale construir do zero.
10. O caminho de réplica para o SEA é configuração e reautenticação, nunca transporte de credencial ou de dado: o que viaja é o procedimento, não a chave.
