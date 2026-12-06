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
