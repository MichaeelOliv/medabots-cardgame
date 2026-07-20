# Imagens e cartas do jogo

## Fotos originais

Coloque as fotos completas dos Medabots em `assets/partes/`:

| Arquivo | Medabot |
|---------|---------|
| `Metabee1.jpg` | Metabee (Kabuto) |
| `Rokusho1.jpg` | Rokusho (Kuwagata) |

## Gerar cartas

```bash
python gerar_cartas.py
```

O script recorta cada foto em 4 partes e cria cartas estilizadas em:

| Carta | Metabee | Rokusho |
|-------|---------|---------|
| Cabeça | `assets/cartas/metabee/cabeca.png` — Missile | `assets/cartas/rokusho/cabeca.png` — Antenna |
| Braço Dir. | `braco_dir.png` — Revolver | `braco_dir.png` — Sword |
| Braço Esq. | `braco_esq.png` — Submachine Gun | `braco_esq.png` — Pincer |
| Pernas | `pernas.png` — Ochitsuki | `pernas.png` — Tatasan |

Também gera retratos em `assets/metabee.jpg` e `assets/rokusho.jpg`.

## Jogar

```bash
python game.py
```

O painel exibe o retrato de cada Medabot e as 4 cartas de partes abaixo, destacando a carta em uso durante o ataque.

## Ajustar recortes

Se alguma carta cortar a parte errada, edite as proporções em `gerar_cartas.py` (dicionário `RECORTES`) e rode o gerador novamente.
