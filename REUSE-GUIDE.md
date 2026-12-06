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
