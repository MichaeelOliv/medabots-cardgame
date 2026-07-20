# Medabots Cardgame — Android

O jogo usa **Kivy** na interface e **Buildozer** para gerar o APK. A lógica fica em `game_engine.py`; o ponto de entrada do app é `main.py`.

## 1. Preparar assets (no PC)

As cartas PNG precisam existir antes do build:

```bash
pip install pillow
python gerar_cartas.py
```

Confirme que existem `assets/cartas/metabee/*.png`, `assets/cartas/rokusho/*.png` e `assets/metabee.jpg`, `assets/rokusho.jpg`.

## 2. Testar no PC (mesma UI do celular)

Use **Python 3.10–3.12** (o Kivy ainda não suporta bem o 3.14 no Windows).

```bash
pip install -r requirements.txt
python main.py
```

Toque na **cabeça** ou nos **braços** para atacar; a CPU joga sozinha após sua jogada. As partes ficam no formato do corpo (ver seção 4).

## 3. Gerar APK

O Buildozer **não roda nativamente no Windows**. Use uma destas opções:

### Opção A — WSL2 (Ubuntu no Windows) — script automático

Se ainda não tiver Ubuntu no WSL:

```powershell
wsl --install -d Ubuntu-22.04
```

Depois, **uma vez**, instale as dependências no Ubuntu:

```powershell
wsl -d Ubuntu-22.04 -u root bash -lc "apt-get update && apt-get install -y python3-pip git zip unzip openjdk-17-jdk ant autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev cmake libffi-dev libssl-dev && pip3 install buildozer 'cython<3.0'"
```

Para gerar o APK (30–60 min na primeira vez):

```powershell
wsl -d Ubuntu-22.04 -u root bash "/mnt/c/Users/Desktop/Documents/FACULDADE ADS/Jornada Python/medabots cardgame/build_apk.sh"
```

O APK sai em:

`bin/medabotscardgame-1.0.0-arm64-v8a_armeabi-v7a-debug.apk`

### Opção B — Linux ou GitHub Actions

Clone o repositório em Linux, instale as dependências acima e rode `buildozer android debug`.

### Instalar no celular

```bash
adb install bin/*.apk
```

Ou copie o `.apk` para o telefone e instale manualmente (ative “fontes desconhecidas” se necessário).

## 4. O que o jogador vê no celular

Na tela de batalha, as **4 partes** ficam no formato do corpo:

```
        [Cabeça]
  [Braço E.] [Braço D.]
        [Pernas]
```

Cada carta mostra: slot, imagem, nome da peça (Missile, Sword…) e HP/ATK. Toque na cabeça ou nos braços para atacar.

## 5. Publicar na Play Store

Para release:

```bash
buildozer android release
```

Assine o APK/AAB com sua keystore. Ajuste `version`, ícone e `package.name` em `buildozer.spec` antes de publicar.

## Estrutura relevante

| Arquivo | Função |
|---------|--------|
| `main.py` | App Kivy (Android + desktop) |
| `game_engine.py` | Regras da batalha |
| `buildozer.spec` | Configuração do APK |
| `assets_paths.py` | Caminhos de imagens no APK |
| `game.py` | Versão antiga terminal + Tkinter |

## Problemas comuns

- **Imagens em branco no APK**: desinstale a versão antiga e instale a nova. O app procura assets em `files/app/assets/` (corrigido em `assets_paths.py`). Confirme também que rodou `gerar_cartas.py` antes do build.
- **Buildozer no Windows**: use WSL2 ou uma VM Linux.
- **Primeiro build lento**: o Buildozer baixa SDK/NDK; pode levar 30–60 minutos.
