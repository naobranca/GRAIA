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
