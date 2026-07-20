# Medabots Cardgame

Jogo de cartas em Python inspirado em Medabots. Cada Medabot mostra **4 partes do corpo** (cabeça, braço esquerdo, braço direito e pernas) no formato do robô. Batalha por turnos contra a CPU.

## Requisitos

- Python 3.10–3.12 (recomendado para Kivy no Windows)
- [Pillow](https://pypi.org/project/Pillow/) (gerar cartas)
- [Kivy](https://kivy.org/) (app com toque / Android)

```bash
pip install -r requirements.txt
```

## Como jogar (Android / toque)

```bash
python main.py
```

1. Escolha Metabee ou Rokusho  
2. As partes aparecem no corpo: cabeça em cima, braços no meio, pernas embaixo  
3. Toque na **cabeça** ou nos **braços** para atacar (pernas só têm HP)

## Android (APK)

Ponto de entrada: `main.py` (Kivy). Guia completo: [ANDROID.md](ANDROID.md).

```powershell
# 1) Gerar cartas PNG
python gerar_cartas.py

# 2) Compilar APK (WSL Ubuntu)
wsl -d Ubuntu-22.04 -u root bash "/mnt/c/Users/Desktop/Documents/FACULDADE ADS/Jornada Python/medabots cardgame/build_apk.sh"
```

O APK sai em `bin/`.

## Versão terminal (opcional)

```bash
python game.py
```

Abre o console + painel Tkinter com as mesmas partes no formato do corpo.

## Imagens e cartas

Fotos em `assets/partes/` → gere as cartas:

```bash
python gerar_cartas.py
```

Detalhes em [IMAGENS.md](IMAGENS.md).

## Estrutura

| Arquivo | Função |
|---------|--------|
| `main.py` | **App principal** (Android + desktop com toque) |
| `game_engine.py` | Regras e estado da batalha |
| `assets_paths.py` | Caminhos de imagens no PC e no APK |
| `gerar_cartas.py` | Recorte das fotos em cartas PNG |
| `buildozer.spec` | Configuração do APK Android |
| `game.py` / `ui_imagens.py` | Versão terminal + Tkinter (desktop) |
| `assets/` | Retratos, fotos e cartas das partes |
