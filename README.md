# MC-Assets

[![Version](https://img.shields.io/pypi/v/maria-cacau-assets?label=version&color=orange)](https://pypi.org/project/maria-cacau-assets/)
[![CI](https://img.shields.io/github/actions/workflow/status/Maria-Cacau/MC-Assets/release.yml?branch=main&event=push&label=CI)](https://github.com/Maria-Cacau/MC-Assets/actions/workflows/release.yml?query=branch%3Amain)
![Python](https://img.shields.io/badge/python-3.13+-blue?logo=python)
[![License](https://img.shields.io/badge/license-CC%20BY--NC%204.0-brightgreen)](https://github.com/Maria-Cacau/MC-Assets/blob/main/LICENSE)

Imagens, ícones e fontes da Maria Cacau num lugar só, para todos os projetos usarem os mesmos arquivos.

<details>
<summary>Índice</summary>

- [Overview](#overview)
- [Requisitos](#requisitos)
- [Instalar](#instalar)
- [Uso rápido](#uso-rápido)
- [O que tem aqui](#o-que-tem-aqui)
- [Adicionar um arquivo](#adicionar-um-arquivo)

</details>

## Overview

Este repositório é genérico: guarda só os arquivos, sem depender de linguagem. O código que dá acesso a eles é gerado no
bootstrap, para cada linguagem ou tecnologia que usa os assets. Hoje, o Python.

## Requisitos

| Ferramenta | Versão |
|---|---|
| Python | 3.13 ou mais novo |

## Instalar

```bash
pip install maria-cacau-assets
```

## Uso rápido

```python
from maria_cacau_assets import MCFont, MCImage

MCImage.LOGO_ICONE_PNG.path()        # caminho do arquivo
MCImage.LOGO_ICONE_PNG.read_bytes()  # conteúdo do arquivo

MCFont.CASCADIA_CODE.path()          # caminho da fonte
MCFont.CASCADIA_CODE.family          # "Cascadia Code", o nome que o Qt registra
```

## O que tem aqui

| Pasta | Conteúdo | No código |
|---|---|---|
| [`resources/assets/`](https://github.com/Maria-Cacau/MC-Assets/tree/main/resources/assets) | Imagens e ícones do app | `MCImage` |
| [`resources/fonts/`](https://github.com/Maria-Cacau/MC-Assets/tree/main/resources/fonts) | Uma pasta por fonte | `MCFont` |
| [`resources/svg/`](https://github.com/Maria-Cacau/MC-Assets/tree/main/resources/svg) | Ícones em vetor | Só os arquivos |

## Adicionar um arquivo

O repositório é público: só entra fonte cuja licença permite redistribuir.

```bash
# Prepara o ambiente
python -m venv .venv && source .venv/bin/activate
pip install -e ".[test]"

# Depois de pôr o arquivo na pasta: gera os nomes e roda os testes
python scripts/generate.py --language python
pytest
```

## Autor

<table>
    <tr>
        <td align="center">
            <a href="https://github.com/Gui25Reis">
                <img src="https://avatars1.githubusercontent.com/u/48360732" width="100px;" alt="Foto do Gui Reis no GitHub"/><br>
                <sub>
                    <b>Gui Reis</b>
                </sub>
            </a>
        </td>
    </tr>
</table>
