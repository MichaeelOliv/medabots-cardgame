[app]

title = Medabots Cardgame
package.name = medabotscardgame
package.domain = org.medabots

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf,json
source.include_patterns = assets/*,assets/**/*

version = 1.1.2

requirements = python3,kivy==2.3.0

orientation = portrait
fullscreen = 0

[android]

api = 33
minapi = 24
android.permissions =
# arm64 = celulares atuais; armeabi-v7a = aparelhos 32-bit mais antigos
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True
android.entrypoint = org.kivy.android.PythonActivity
android.apptheme = "@android:style/Theme.NoTitleBar"

[buildozer]

log_level = 2
warn_on_root = 0
