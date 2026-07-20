"""Caminhos de assets compatíveis com desktop e APK Android (Buildozer/p4a)."""
import os
import sys
from pathlib import Path

_RESOURCE_OK = False


def _app_dir():
    """Pasta do app (main.py / assets_paths.py), no APK = .../files/app/."""
    candidatos = []

    try:
        candidatos.append(Path(__file__).resolve().parent)
    except Exception:
        pass

    for env in ("ANDROID_ARGUMENT", "ANDROID_APP_PATH"):
        val = os.environ.get(env)
        if val:
            candidatos.append(Path(val))

    private = os.environ.get("ANDROID_PRIVATE")
    if private:
        candidatos.append(Path(private) / "app")
        candidatos.append(Path(private))

    if getattr(sys, "_MEIPASS", None):
        candidatos.append(Path(sys._MEIPASS))

    for base in candidatos:
        try:
            if base and (base / "assets").is_dir():
                return base
        except Exception:
            continue

    try:
        return Path(__file__).resolve().parent
    except Exception:
        return Path(".")


def registrar_recursos():
    """Registra pastas no Kivy resource path (ajuda o Image a achar arquivos)."""
    global _RESOURCE_OK
    if _RESOURCE_OK:
        return
    try:
        from kivy.resources import resource_add_path

        base = _app_dir()
        resource_add_path(str(base))
        resource_add_path(str(base / "assets"))
        cartas = base / "assets" / "cartas"
        if cartas.is_dir():
            resource_add_path(str(cartas))
        _RESOURCE_OK = True
    except Exception:
        pass


def assets_dir():
    registrar_recursos()
    return _app_dir() / "assets"


def caminho_asset(nome_arquivo):
    """Retorna Path do arquivo ou None."""
    if not nome_arquivo:
        return None
    registrar_recursos()

    nome = str(nome_arquivo).replace("\\", "/").lstrip("/")

    # Caminhos absolutos já válidos
    direto = Path(nome)
    if direto.is_file():
        return direto

    base = _app_dir()
    tentativas = [
        assets_dir() / nome,
        base / nome,
        base / "assets" / nome,
    ]
    # Se veio como assets/foo.png
    if nome.startswith("assets/"):
        tentativas.append(base / nome)

    for caminho in tentativas:
        try:
            if caminho.is_file():
                return caminho.resolve()
        except Exception:
            continue

    # Último recurso: kivy.resource_find
    try:
        from kivy.resources import resource_find

        for chave in (nome, f"assets/{nome}", Path(nome).name):
            achou = resource_find(chave)
            if achou and Path(achou).is_file():
                return Path(achou)
    except Exception:
        pass

    return None


def caminho_asset_str(nome_arquivo):
    caminho = caminho_asset(nome_arquivo)
    if not caminho:
        return ""
    # Sempre absoluto com barras normais (Android/Kivy)
    return str(caminho.resolve())


# Compatibilidade
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
