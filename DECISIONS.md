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
