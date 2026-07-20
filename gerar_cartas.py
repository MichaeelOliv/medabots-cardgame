"""Gera cartas de partes a partir das fotos completas em assets/partes/."""
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    raise SystemExit("Instale Pillow: pip install Pillow")

ASSETS = Path(__file__).parent / "assets"
PARTES_DIR = ASSETS / "partes"
CARTAS_DIR = ASSETS / "cartas"

CARD_W, CARD_H = 200, 280
ART_H = 200

# Recortes em proporção (x0, y0, x1, y1) relativos à imagem fonte
RECORTES = {
    "metabee": {
        "fonte": "Metabee1.jpg",
        "cor_borda": "#E5B13A",
        "cor_fundo": "#2a2418",
        "cor_texto": "#FFD966",
        "partes": {
            "cabeca": (0.18, 0.00, 0.82, 0.28),
            "braco_dir": (0.00, 0.20, 0.48, 0.58),
            "braco_esq": (0.52, 0.20, 1.00, 0.58),
            "pernas": (0.12, 0.52, 0.88, 1.00),
        },
    },
    "rokusho": {
        "fonte": "Rokusho1.jpg",
        "cor_borda": "#4A6FA5",
        "cor_fundo": "#1a1f2e",
        "cor_texto": "#A8DADC",
        "partes": {
            "cabeca": (0.10, 0.00, 0.90, 0.30),
            "braco_dir": (0.45, 0.22, 1.00, 0.55),
            "braco_esq": (0.00, 0.18, 0.55, 0.55),
            "pernas": (0.08, 0.50, 0.92, 1.00),
        },
    },
}

NOMES_PARTE = {
    "cabeca": "Cabeça",
    "braco_dir": "Braço Dir.",
    "braco_esq": "Braço Esq.",
    "pernas": "Pernas",
}


def _fonte(tamanho):
    for nome in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def recortar(img, box_rel):
    w, h = img.size
    x0, y0, x1, y1 = box_rel
    return img.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def montar_carta(recorte, nome_parte, nome_carta, config):
    carta = Image.new("RGBA", (CARD_W, CARD_H), config["cor_fundo"])
    draw = ImageDraw.Draw(carta)

    arte = recorte.convert("RGBA")
    arte.thumbnail((CARD_W - 16, ART_H - 8), Image.Resampling.LANCZOS)
    ox = (CARD_W - arte.width) // 2
    oy = 8 + (ART_H - 8 - arte.height) // 2
    carta.paste(arte, (ox, oy), arte)

    draw.rectangle((0, 0, CARD_W - 1, CARD_H - 1), outline=config["cor_borda"], width=3)
    draw.rectangle((0, ART_H, CARD_W, CARD_H), fill="#0d1117")

    font_slot = _fonte(11)
    font_nome = _fonte(13)
    draw.text((10, ART_H + 6), NOMES_PARTE[nome_parte], fill="#888888", font=font_slot)
    draw.text((10, ART_H + 24), nome_carta, fill=config["cor_texto"], font=font_nome)

    return carta


def gerar_robo(robo_id, cartas_info):
    config = RECORTES[robo_id]
    fonte_path = PARTES_DIR / config["fonte"]
    if not fonte_path.is_file():
        print(f"  [AVISO] Fonte não encontrada: {fonte_path}")
        return

    img = Image.open(fonte_path).convert("RGB")
    destino = CARTAS_DIR / robo_id
    destino.mkdir(parents=True, exist_ok=True)

    for chave, box in config["partes"].items():
        recorte = recortar(img, box)
        nome_carta = cartas_info.get(chave, chave)
        carta = montar_carta(recorte, chave, nome_carta, config)
        saida = destino / f"{chave}.png"
        carta.save(saida, "PNG")
        print(f"  OK {saida.relative_to(ASSETS.parent)}")

    retrato = img.copy()
    retrato.thumbnail((360, 480), Image.Resampling.LANCZOS)
    retrato.save(ASSETS / f"{robo_id}.jpg", "JPEG", quality=92)
    print(f"  OK assets/{robo_id}.jpg")


def main():
    print("Gerando cartas a partir de assets/partes/...\n")

    cartas_metabee = {
        "cabeca": "Missile",
        "braco_dir": "Revolver",
        "braco_esq": "Submachine Gun",
        "pernas": "Ochitsuki",
    }
    cartas_rokusho = {
        "cabeca": "Antenna",
        "braco_dir": "Sword",
        "braco_esq": "Pincer",
        "pernas": "Tatasan",
    }

    print("Metabee:")
    gerar_robo("metabee", cartas_metabee)
    print("\nRokusho:")
    gerar_robo("rokusho", cartas_rokusho)
    print("\nConcluído! Execute: python game.py")


if __name__ == "__main__":
    main()
