# Clima App

[![CI](https://github.com/luisvictor2000/clima-app/actions/workflows/ci.yml/badge.svg)](https://github.com/luisvictor2000/clima-app/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

> 🇧🇷 Português · [🇬🇧 English](#-english)

Aplicação em Python que consulta o **clima atual e a previsão** de qualquer
cidade usando a API do [OpenWeather](https://openweathermap.org/api). Tem duas
interfaces: uma de **terminal** (`clima.py`) e uma **gráfica em tkinter**
(`gui_clima.py`) com ícone do tempo, previsão por dia, escolha de unidades
(°C/°F) e memória da última cidade consultada.

## Pré-requisitos

- Python 3.10+ (tkinter já vem incluído)
- Uma chave gratuita da API OpenWeather: <https://home.openweathermap.org/api_keys>

## Instalação

```bash
git clone https://github.com/luisvictor2000/clima-app.git
cd clima-app
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configurar a chave da API

Escolha uma das opções (a variável de ambiente tem prioridade se o JSON estiver vazio):

```bash
# Opção 1 — variável de ambiente
export OPENWEATHER_API_KEY="sua-chave"        # Windows: set OPENWEATHER_API_KEY=sua-chave

# Opção 2 — pela própria interface gráfica (menu Configurações)
# grava em clima_app_settings.json, que está no .gitignore
```

> ⚠️ Nunca faça commit da sua chave. O ficheiro `clima_app_settings.json` já é ignorado pelo git.

## Uso

```bash
python gui_clima.py    # interface gráfica
python clima.py        # terminal: pergunta a cidade e mostra o clima atual
```

No Windows, `executar_projeto.bat` faz o mesmo com duplo clique.

## Testes e lint

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

## Estrutura

```
.
├── clima.py              # versão de terminal
├── gui_clima.py          # versão gráfica (tkinter)
├── app_settings.py       # persistência de chave, unidades e última cidade
├── executar_projeto.bat  # atalho para Windows
├── tests/                # testes do módulo de configuração
└── .github/workflows/    # CI (ruff + pytest)
```

## Licença

[MIT](LICENSE) © Luis Victor

---

## 🇬🇧 English

Python app that shows the **current weather and forecast** for any city using
the [OpenWeather](https://openweathermap.org/api) API. Two front-ends: a
**terminal** script (`clima.py`) and a **tkinter GUI** (`gui_clima.py`) with
weather icon, daily forecast, °C/°F switch and last-city memory.

```bash
pip install -r requirements.txt
export OPENWEATHER_API_KEY="your-key"   # or set it from the GUI settings
python gui_clima.py                      # GUI
python clima.py                          # terminal
```

Tests: `pip install -r requirements-dev.txt && pytest`. License: [MIT](LICENSE).
