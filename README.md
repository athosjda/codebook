# Codebook — Programação Competitiva

[![Build Codebook PDF](https://github.com/athosjda/codebook/actions/workflows/build.yml/badge.svg)](https://github.com/athosjda/codebook/actions/workflows/build.yml)
[![Download PDF](https://img.shields.io/badge/PDF-Baixar%20Última%20Versão-1D4ED8?style=flat&logo=adobeacrobatreader&logoColor=white)](https://github.com/athosjda/codebook/releases/latest/download/codebook.pdf)

Repositório automatizado para gerar um **codebook em PDF** pronto para impressão (layout paisagem em colunas, cabeçalho ICPC, syntax highlighting via `minted` e hash de verificação estilo KACTL).

> **Download direto:** o PDF sempre atualizado fica disponível em **[`codebook.pdf` (Release `latest`)](https://github.com/athosjda/codebook/releases/latest/download/codebook.pdf)**.

## Fluxo de uso (zero esforço)

1. Crie ou edite qualquer arquivo dentro de `code/<categoria>/` (ex.: `code/grafos/lca.cpp`).
2. Opcionalmente, adicione metadados no topo do arquivo (veja abaixo).
3. Faça `git push` na branch `main`.
4. O GitHub Actions executa `scripts/build_tex.py`, compila o PDF com XeLaTeX + `minted` e atualiza automaticamente o arquivo `codebook.pdf` na Release `latest`.

## Estrutura do repositório

```text
codebook/
├── code/
│   ├── 00_template/
│   │   └── template.cpp
│   ├── estruturas/
│   │   ├── dsu.cpp
│   │   └── segtree.cpp
│   ├── grafos/
│   │   ├── dijkstra.cpp
│   │   └── dinic.cpp
│   └── matematica/
│       └── crivo.cpp
├── scripts/
│   ├── build_tex.py          # Varre code/ e gera contents.tex e codebook.tex
│   └── hash.py               # Calcula o hash curto de verificação de um código
├── config.json               # Título, autor, número de colunas e nomes de seções
├── template.tex              # Preâmbulo LaTeX, margens, cabeçalho e estilo minted
└── .github/workflows/
    └── build.yml             # Compila e publica codebook.pdf na Release latest
```

## Metadados no topo dos códigos

Você não precisa editar LaTeX para documentar algoritmos. Basta colocar comentários reconhecidos no topo do arquivo (`//` em C++/Java/Rust/Go, `#` em Python/Bash, `%` em `.tex`):

```cpp
// Title: Dijkstra
// Desc: Encontra o menor caminho de uma origem em grafos com pesos não-negativos.
// Time: $O((V + E) \log V)$
// Space: $O(V + E)$
// Note: Requer pesos >= 0.
```

- **Tags aceitas** (maiúsculas/minúsculas indiferentes): `Title` (`Titulo`), `Desc` (`Description`/`Descricao`), `Time` (`Tempo`/`Complexity`), `Space` (`Espaco`/`Memory`), `Note` (`Nota`/`Usage`).
- **Remoção automática no PDF:** essas linhas de metadados são extraídas e exibidas formatadas logo abaixo do título do algoritmo — e omitidas da caixa de código para economizar espaço na impressão.
- **LaTeX seguro:** trechos entre `$ ... $` são renderizados como matemática; fora de `$ ... $`, caracteres especiais (`_`, `%`, `&`, `^`) são escapados automaticamente.
- **Ordenação opcional:** pastas ou arquivos com prefixo numérico (ex.: `00_template/`, `01_dijkstra.cpp`) controlam a ordem no PDF, e o prefixo é removido automaticamente do título exibido.
- **Fórmulas em LaTeX:** arquivos `.tex` dentro de `code/<categoria>/` também são incluídos automaticamente via `\input`.

## Linguagens suportadas

`.cpp`, `.cc`, `.cxx`, `.hpp`, `.h`, `.c`, `.py`, `.java`, `.rs`, `.go`, `.sh`, `.bash`, `.vim` e `.tex`.

## Personalização (`config.json`)

Edite `config.json` para alterar:

- `title`, `subtitle`, `author`: cabeçalho da capa e das páginas.
- `columns`: quantidade de colunas (`2` ou `3` recomendados em paisagem).
- `section_newpage`: inicia cada nova seção em uma nova página (`true` por padrão).
- `keep_together`: mantém cada código inteiro na mesma coluna sem quebrar no meio (`true` por padrão).
- `keep_together_max_lines`: limite máximo de linhas visuais para manter em um único bloco indivisível (`68` por padrão; códigos maiores iniciam em nova coluna e fluem até a margem inferior sem cortar).
- `one_per_column`: se `true`, força uma quebra de coluna antes de cada algoritmo.
- `show_toc`: exibir ou ocultar o sumário (`true`/`false`).
- `show_hash`: exibir o hash curto `[#xxxxxx]` de verificação estilo KACTL.
- `minted_style`: tema do Pygments (ex.: `friendly`, `tango`, `xcode`, `bw`).
- `section_names`: mapeia nomes de pastas para títulos com acentuação (ex.: `"matematica": "Matemática"`).

## Uso local (opcional)

Para testar apenas a geração dos arquivos `.tex` (sem precisar de LaTeX instalado):

```bash
python scripts/build_tex.py
```

Para compilar o PDF localmente (requer TeX Live / MiKTeX com XeLaTeX e `pygments`):

```bash
python scripts/build_tex.py
latexmk -xelatex -shell-escape codebook.tex
```

Para conferir o hash de um código digitado durante treino/maratona:

```bash
python scripts/hash.py code/grafos/dijkstra.cpp
```
