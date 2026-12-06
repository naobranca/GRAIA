# Politica de Privacidade e Governanca de Dados (LGPD)

Este documento descreve **como o sistema trata dado pessoal por desenho**, nao
como promessa de marketing. Ele vale para a IAra e para qualquer transplante do
fluxo (ver `REUSE-GUIDE.md`). Nao e parecer juridico: e a declaracao tecnica do
que o codigo faz, para que um encarregado de dados possa auditar.

Regra que organiza o resto: **o sistema guarda o minimo e recusa o resto**.

---

## 1. Local-first por padrao, sem telemetria

- O adaptador grava em arquivos JSON locais (`~/.hermes/iara-data/`), com
  permissao `0600` e escrita atomica (`.tmp` + `os.replace`): queda no meio da
  escrita nao deixa registro pela metade.
- **Nao ha telemetria.** Nenhum evento de uso, contador, crash report ou ping
  sai da maquina. Nao existe analytics embutido, nem coleta de "metricas de
  produto".
- **O adaptador nao importa rede**: nada de `requests`, `urllib`, `socket` ou
  `http.client`. Sem rede no modulo significa que nao ha caminho silencioso de
  exfiltracao - se algo sair, saiu por outro lugar, e da para provar.
- **Sem credencial no modulo**: o adaptador nao le `.env` nem
  `~/.hermes/credentials/`. Nenhum token passa por ele.
- Banco e **opcional** e trocado por uma linha de configuracao
  (`config.json` -> `"storage": "supabase"`). Enquanto o modulo do banco nao
  existe, a resposta e `needs_install` (exit 5), nao um envio pela metade.

Principios da LGPD que essa escolha atende, na pratica: **finalidade**
(registro existe para provar aprovacao e publicacao), **necessidade**
(minimizacao: o campo que nao tem uso nao existe), **transparencia** (o JSON e
legivel por qualquer pessoa autorizada) e **prestacao de contas** (uma linha por
evento, com hora).

## 2. Que dado existe (superficie minima)

| Arquivo | Conteudo | Por que existe |
|---|---|---|
| `aprovacoes.json` | `solicitacao_id`, `aprovador`, `peca_hash`, `canal`, estado, hora | provar quem autorizou qual arquivo exato |
| `publicacoes.json` | `peca_id`, canal, url, hash conferido | provar que o que saiu e o que foi aprovado |
| `metricas.json` | numeros agregados de D+1 e D+7 | medir alcance sem perfil de pessoa |
| `calendario.json` | pauta, canal, data, historico de estados | saber em que etapa a peca esta |
| `biblioteca.json` | `item_id`, tipo, titulo, metadado, caminho de referencia | acervo por ID |

`biblioteca` merece destaque: guarda **referencia**, nao o arquivo. Nao abre,
nao copia, nao converte para base64, nao calcula hash de imagem; metadado com
chave de binario e recusado. O acervo fica onde esta, com os direitos de quem e.

`aprovador` e nome de gente **de proposito**: aprovacao anonima nao vale como
aprovacao. E o unico campo nominal do sistema, e ele existe para
responsabilizacao, nao para perfil.

## 3. A trava de PII (`verificar_pii`) - exit 4

Toda escrita passa pelo adaptador, e o adaptador tem um guarda de PII. A regra
e simples: **texto com dado pessoal cru nao entra em registro nenhum**.

| Dado | Padrao detectado |
|---|---|
| telefone | `\d{10,11}` (cru, sem mascara) |
| e-mail | `\S+@\S+` |
| CPF | `\d{3}\.\d{3}\.\d{3}-\d{2}` |

Comportamento:

- a funcao `verificar_pii(texto)` devolve `{tem_pii, achados: [telefone |
  email | cpf]}` - ela nao "corrige" o texto, ela informa;
- a escrita e **recusada** com `PiiNaoAnonimizada` quando o texto vem cru, e a
  skill traduz para **exit 4**;
- o texto tratado pode ser aceito com `anonimizado=True` - a decisao e
  explicita, nao automatica. Ninguem "esquece" de anonimizar sem quebrar a
  chamada;
- vale para `aprovacao`, `publicacao`, `metrica`, `calendario` e `biblioteca`:
  **PII nao entra em log nenhum, nem em titulo de pauta**.

Por que a recusa e dura: log de aprovacao circula (relatorio, portfolio,
auditoria). PII em log e vazamento com data marcada, e o vazamento nao
"desacontece" quando alguem apaga o arquivo depois.

## 4. Escuta comunitaria: anonimizar antes de contar

O modulo de escuta (`iara-escuta`) transforma um lote de mensagens em leitura de
conjunto. A anonimizacao acontece **antes de qualquer conta**:

| Dado | Vira |
|---|---|
| CPF | `[ANONIMIZADO]` |
| e-mail | `[ANONIMIZADO]` |
| telefone com mascara (`(11) 98765-4321`, `+55 11 ...`) | `[ANONIMIZADO]` |
| telefone cru (`\d{10,11}`) | `[ANONIMIZADO]` |

Ordem importa: CPF e e-mail primeiro (tem formato proprio), telefone depois -
senao o regex de 10-11 digitos come pedaco do CPF e sobra sujeira.

O que fica gravado e **so o agregado**: total de mensagens, distribuicao por
tema, distribuicao por sentimento, top 5 palavras e ate 3 recomendacoes, mais a
contagem de substituicoes feitas (`anonimizacoes`). **As mensagens em si nao sao
gravadas em lugar nenhum.** O JSON tem `0600`.

Se a contagem de anonimizacoes vier `0` num lote com telefone, a regex falhou -
isso e incidente de processo, nao detalhe (ver `SECURITY.md`, secao 10).

## 5. Nome de pessoa e nome de aprovador sao coisas diferentes

- A escuta **nao tenta identificar nome**: se o lote trouxer nome proprio no
  corpo, ele nao e extraido para campo nenhum.
- O registro de aprovacao guarda o nome de **quem autorizou**, porque e isso que
  torna a autorizacao auditavel. Nao guarda nome de pessoa retratada.
- Imagem de pessoa exige autorizacao escrita registrada na biblioteca
  (`autorizacao {autor, tipo, documento}`). Ausente, incompleta ou `revogada` =
  **bloqueio**, nao aviso. Nao existe autorizacao presumida.

## 6. Retencao e descarte

- Nao existe expiracao automatica: apagar sozinho destruiria a prova de
  auditoria. A retencao e decisao do projeto, registrada em ata.
- Descarte e por comando explicito (`--acao limpar`, funcoes `apagar_*`), um
  registro por vez, e a remocao e registrada como evento novo - nao se reescreve
  historico.
- Arquivo corrompido **nao se sobrescreve**: o adaptador levanta erro em vez de
  zerar o historico "para fazer passar".

## 7. Compartilhamento com terceiro

- Por padrao: **nenhum**. Local-first significa que o dado nao sai da maquina.
- Se o destino `supabase` for habilitado, os mesmos campos vao para as tabelas
  `iara_aprovacoes`, `iara_publicacoes` e `iara_metricas`, com a credencial lida
  **somente** pelo adaptador. Antes de ligar, o projeto deve declarar: operador,
  regiao do servidor, base legal e prazo de retencao.
- O acervo citado nos documentos (PDFs de terceiros, fotos, design kit, vozes
  clonadas) tem direitos proprios e **nao** esta coberto pela licenca do codigo.
  Ficam fora do repositorio ou com licenca explicita.

## 8. Direitos do titular, na pratica

Pedido de acesso, correcao ou eliminacao se resolve em um lugar so, porque a
escrita e uma porta unica:

1. localizar os registros do titular nas cinco bases (o `aprovador` e o unico
   campo nominal, entao a busca e curta e verificavel);
2. se for dado de escuta, ele **nao existe** em forma individual - so agregado.
   Isso e minimizacao funcionando: nao ha o que vazar;
3. correcao ou eliminacao por comando explicito, com registro do que foi feito;
4. resposta ao titular sai em texto, sem expor dado de outra pessoa.

## 9. Incidente

Suspeita de vazamento ou de PII em log e **incidente de processo**: registrar o
que aconteceu, qual trava deveria ter pegado, o alcance medido e qual teste
adversarial passa a existir. Procedimento em `SECURITY.md`, secao 10.

## 10. Contato e escopo deste documento

Responsavel: Vytorya Terena (owner do projeto), canal publico do etnias.site.

Este documento descreve o desenho implementado no kit `etnias-iara-v1.0` e
declara o que **nao** esta coberto: nao ha certificacao, nao ha auditoria
externa, e o ambiente local registrou zero eventos de producao. Pendencia
declarada e informacao (ver `README.md`, secao 8).
