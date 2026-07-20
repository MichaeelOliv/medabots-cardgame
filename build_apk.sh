#!/bin/bash
set -eu

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="/root/medabots-build"

echo "==> Preparando build em $DEST"
mkdir -p "$DEST"

if [ -d "$DEST/.buildozer" ]; then
    echo "    Reutilizando cache do buildozer (build incremental)"
    for item in *.py buildozer.spec requirements.txt assets; do
        cp -r "$SRC/$item" "$DEST/"
    done
else
    echo "    Primeiro build — copiando projeto completo"
    rm -rf "$DEST"
    cp -r "$SRC" "$DEST"
    rm -rf "$DEST/.git" "$DEST/bin" "$DEST/__pycache__"
fi

cd "$DEST"

echo "==> Verificando assets"
test -f assets/cartas/metabee/cabeca.png || {
    echo "ERRO: Rode 'python gerar_cartas.py' no PC antes do build."
    exit 1
}

echo "==> buildozer android debug"
buildozer android debug

echo "==> Copiando APK para bin/"
mkdir -p "$SRC/bin"
cp -fv bin/*.apk "$SRC/bin/"
ls -lh "$SRC/bin/"*.apk

echo "==> APK pronto em: $SRC/bin/"
