"""
App Medabots — Android (Kivy) e desktop com toque.
Execute: python main.py
APK: bash build_apk.sh (WSL Ubuntu)
"""
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import platform as kivy_platform
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView

from assets_paths import caminho_asset, caminho_asset_str, registrar_recursos
from game_engine import (
    CHAVES_PARTE,
    NOMES_PARTES,
    Batalha,
    ResultadoAtaque,
)

COR_FUNDO = (0.08, 0.09, 0.16, 1)
COR_DESTAQUE_J1 = (0.9, 0.69, 0.23, 1)
COR_DESTAQUE_J2 = (0.29, 0.44, 0.65, 1)
COR_DESTRUIDO = (0.35, 0.08, 0.08, 1)
COR_CARTA = (0.07, 0.18, 0.34, 1)
COR_CARTA_INATIVA = (0.15, 0.15, 0.2, 1)

NOMES_SLOT = {1: "Cabeça", 2: "Braço D.", 3: "Braço E.", 4: "Pernas"}
LARGURA_PAINEL = 440  # px lógicos do painel central no desktop


def uri_asset(nome_arquivo):
    """Caminho absoluto para Kivy Image."""
    return caminho_asset_str(nome_arquivo)


def definir_imagem(widget_img, nome_arquivo):
    """Aplica source e força reload (necessário no Android)."""
    src = uri_asset(nome_arquivo)
    if not src:
        widget_img.source = ""
        widget_img.opacity = 0.3
        return False
    widget_img.opacity = 1
    if widget_img.source != src:
        widget_img.source = src
        widget_img.reload()
    return True


def caminho_carta(medabot, num_parte):
    robo = medabot.robo_id
    chave = CHAVES_PARTE.get(num_parte)
    if chave:
        carta = f"cartas/{robo}/{chave}.png"
        if caminho_asset(carta):
            return carta
    parte = medabot.partes[num_parte]
    return parte.imagem or medabot.imagem


class CartaWidget(ButtonBehavior, BoxLayout):
    """Carta de parte — BoxLayout+ButtonBehavior (Image funciona no Android)."""

    def __init__(self, num_parte, on_tap=None, **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint=(None, None),
            size=(dp(100), dp(132)),
            padding=(dp(4), dp(4)),
            spacing=dp(1),
            **kwargs,
        )
        self.num_parte = num_parte
        self._on_tap = on_tap
        self._pode_atacar = False

        with self.canvas.before:
            self._cor_fundo = Color(*COR_CARTA)
            self._bg = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(8)]
            )
        self.bind(pos=self._sync_bg, size=self._sync_bg)

        self.lbl_slot = Label(
            text=NOMES_SLOT[num_parte],
            font_size=dp(9),
            bold=True,
            size_hint=(1, None),
            height=dp(14),
            color=(1, 0.82, 0.4, 1),
            halign="center",
        )
        self.img = Image(
            allow_stretch=True,
            keep_ratio=True,
            size_hint=(1, 1),
            nocache=True,
        )
        self.lbl_nome = Label(
            text="",
            font_size=dp(9),
            bold=True,
            size_hint=(1, None),
            height=dp(14),
            color=(0.95, 0.95, 0.95, 1),
            halign="center",
        )
        self.lbl_stat = Label(
            text="",
            font_size=dp(8),
            size_hint=(1, None),
            height=dp(14),
            color=(0.79, 0.94, 0.97, 1),
            halign="center",
        )
        for lbl in (self.lbl_slot, self.lbl_nome, self.lbl_stat):
            lbl.bind(size=lambda w, *_: setattr(w, "text_size", w.size))

        self.add_widget(self.lbl_slot)
        self.add_widget(self.img)
        self.add_widget(self.lbl_nome)
        self.add_widget(self.lbl_stat)

    def _sync_bg(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size

    def on_release(self):
        if self._on_tap and self._pode_atacar:
            self._on_tap(self.num_parte)

    def atualizar(self, medabot, parte, destaque=False, cor_destaque=None, clicavel=False):
        definir_imagem(self.img, caminho_carta(medabot, self.num_parte))
        self.lbl_nome.text = parte.nome

        pode = clicavel and not parte.destruido and (parte.ataque > 0 or self.num_parte == 1)
        self._pode_atacar = pode
        self.disabled = False
        self.opacity = 1.0

        if parte.destruido:
            self._cor_fundo.rgba = COR_DESTRUIDO
            self.lbl_stat.text = "DESTRUÍDO"
            self.opacity = 0.65
        else:
            hp = f"{parte.hp}/{parte.hp_max}"
            if parte.ataque > 0:
                self.lbl_stat.text = f"HP {hp}  ATK {parte.ataque}"
            else:
                self.lbl_stat.text = f"HP {hp}  (sem ATK)"

            if destaque and cor_destaque:
                self._cor_fundo.rgba = cor_destaque
            elif pode:
                self._cor_fundo.rgba = (0.1, 0.32, 0.22, 1)
            elif clicavel and parte.ataque == 0 and self.num_parte != 1:
                self._cor_fundo.rgba = COR_CARTA_INATIVA
                self.opacity = 0.75
            else:
                self._cor_fundo.rgba = COR_CARTA


class CorpoMedabot(BoxLayout):
    """
            [Cabeça]
      [Braço E.] [Braço D.]
            [Pernas]
    """

    def __init__(self, cor_destaque, on_carta_tap=None, **kwargs):
        super().__init__(
            orientation="vertical",
            spacing=dp(6),
            size_hint_y=None,
            padding=(dp(4), dp(4)),
            **kwargs,
        )
        self.bind(minimum_height=self.setter("height"))
        self.cor_destaque = cor_destaque
        self._on_carta_tap = on_carta_tap
        self._widgets = {}

        for num in (1, 2, 3, 4):
            self._widgets[num] = CartaWidget(num, on_tap=self._tocar)

        linha_cabeca = AnchorLayout(
            anchor_x="center", anchor_y="center",
            size_hint_y=None, height=dp(136),
        )
        linha_cabeca.add_widget(self._widgets[1])

        linha_bracos = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(136),
            spacing=dp(8),
        )
        esquerda = AnchorLayout(anchor_x="center", anchor_y="center")
        direita = AnchorLayout(anchor_x="center", anchor_y="center")
        esquerda.add_widget(self._widgets[3])
        direita.add_widget(self._widgets[2])
        linha_bracos.add_widget(esquerda)
        linha_bracos.add_widget(direita)

        linha_pernas = AnchorLayout(
            anchor_x="center", anchor_y="center",
            size_hint_y=None, height=dp(136),
        )
        linha_pernas.add_widget(self._widgets[4])

        self.add_widget(linha_cabeca)
        self.add_widget(linha_bracos)
        self.add_widget(linha_pernas)

    def _tocar(self, num):
        if self._on_carta_tap:
            self._on_carta_tap(num)

    def atualizar(self, medabot, destaque=None, clicavel=False):
        for num, w in self._widgets.items():
            parte = medabot.partes[num]
            w.atualizar(
                medabot,
                parte,
                destaque=(destaque == num),
                cor_destaque=self.cor_destaque,
                clicavel=clicavel,
            )
            w._on_tap = self._tocar if clicavel else None


class ColunaJogador(BoxLayout):
    def __init__(self, titulo_lado, cor_destaque, on_carta_tap=None, **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint_x=0.48,
            spacing=dp(2),
            padding=(dp(2), dp(2)),
            **kwargs,
        )
        self.cor_destaque = cor_destaque

        self.lbl_lado = Label(
            text=titulo_lado,
            font_size=dp(10),
            bold=True,
            size_hint_y=None,
            height=dp(18),
            color=cor_destaque,
            halign="center",
        )
        self.lbl_lado.bind(
            size=lambda *_: setattr(self.lbl_lado, "text_size", self.lbl_lado.size)
        )
        self.retrato = Image(
            size_hint=(1, None),
            height=dp(72),
            allow_stretch=True,
            keep_ratio=True,
            nocache=True,
        )
        self.nome = Label(
            font_size=dp(10),
            size_hint_y=None,
            height=dp(44),
            halign="center",
            valign="middle",
            color=(0.66, 0.85, 0.86, 1),
        )
        self.nome.bind(size=lambda *_: setattr(self.nome, "text_size", self.nome.size))

        self.corpo = CorpoMedabot(cor_destaque, on_carta_tap=on_carta_tap)
        scroll = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False,
            bar_width=dp(2),
            scroll_type=["bars", "content"],
        )
        scroll.add_widget(self.corpo)
        scroll.bind(width=lambda *_: setattr(self.corpo, "width", scroll.width))

        self.add_widget(self.lbl_lado)
        self.add_widget(self.retrato)
        self.add_widget(self.nome)
        self.add_widget(scroll)

    def atualizar(self, medabot, destaque=None, clicavel=False):
        retrato = f"{medabot.robo_id}.jpg"
        if not caminho_asset(retrato):
            retrato = medabot.imagem
        definir_imagem(self.retrato, retrato)

        cabeca = medabot.partes[1]
        estado = "ATIVO" if medabot.esta_ativo() else "DERROTADO"
        esp = ""
        if cabeca.ataque_especial:
            esp = (
                f"\nEsp: {cabeca.ataque_especial} "
                f"({cabeca.usos_especial_restantes}/{cabeca.limite_especial})"
            )
        self.nome.text = f"{medabot.nome} · {medabot.medalha}\n{estado}{esp}"
        self.corpo.atualizar(medabot, destaque=destaque, clicavel=clicavel)


def _envolver_centralizado(conteudo, largura_max=None):
    """Centraliza o conteúdo na tela (desktop largo ou celular)."""
    largura_max = largura_max or dp(LARGURA_PAINEL)
    shell = FloatLayout()
    with shell.canvas.before:
        Color(*COR_FUNDO)
        shell._bg = Rectangle(pos=shell.pos, size=shell.size)
    shell.bind(
        pos=lambda *_: setattr(shell._bg, "pos", shell.pos),
        size=lambda *_: setattr(shell._bg, "size", shell.size),
    )

    painel = AnchorLayout(anchor_x="center", anchor_y="center")
    conteudo.size_hint = (None, 1)
    conteudo.width = largura_max

    def _ajustar(*_):
        # No celular usa a largura toda; no PC limita e centra
        w = shell.width
        if w <= 0:
            return
        if kivy_platform == "android" or w < largura_max + dp(20):
            conteudo.width = w
        else:
            conteudo.width = largura_max

    shell.bind(size=_ajustar)
    painel.add_widget(conteudo)
    shell.add_widget(painel)
    Clock.schedule_once(lambda *_: _ajustar(), 0)
    return shell


class TelaMenu(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.robo_escolhido = 1
        root = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(10))

        titulo = Label(
            text="Campeonato Medabots",
            font_size=dp(24),
            bold=True,
            color=(0.91, 0.27, 0.38, 1),
            size_hint_y=None,
            height=dp(48),
            halign="center",
        )
        titulo.bind(size=lambda *_: setattr(titulo, "text_size", titulo.size))
        subtitulo = Label(
            text="Monte o duelo · agora com defesa e foco",
            font_size=dp(13),
            color=(0.85, 0.85, 0.85, 1),
            size_hint_y=None,
            height=dp(28),
            halign="center",
        )
        subtitulo.bind(size=lambda *_: setattr(subtitulo, "text_size", subtitulo.size))

        self.lbl_estado = Label(
            text="Seleção: Metabee",
            font_size=dp(12),
            color=(0.95, 0.93, 0.7, 1),
            size_hint_y=None,
            height=dp(28),
            halign="center",
        )
        self.lbl_estado.bind(size=lambda *_: setattr(self.lbl_estado, "text_size", self.lbl_estado.size))
        self.lbl_dica = Label(
            text="Defender reduz dano e concentrar gera energia para golpes mais fortes.",
            font_size=dp(11),
            color=(0.7, 0.75, 0.8, 1),
            size_hint_y=None,
            height=dp(52),
            halign="center",
        )
        self.lbl_dica.bind(size=lambda *_: setattr(self.lbl_dica, "text_size", self.lbl_dica.size))

        opcoes = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        self._botoes_robo = {}
        for robo_id, label, descricao, cor in [
            (1, "Metabee", "Ataque à distância · Missile / Revolver", COR_DESTAQUE_J1),
            (2, "Rokusho", "Combate corpo a corpo · Antenna / Sword", COR_DESTAQUE_J2),
            (3, "Aleatório", "Escolha do sistema para variar o duelo", (0.16, 0.3, 0.42, 1)),
        ]:
            btn = ButtonLike(
                text=f"{label}\n{descricao}",
                cor=cor,
                cor_texto=(0.1, 0.1, 0.1, 1) if robo_id == 1 else (1, 1, 1, 1),
                on_press=lambda _, rid=robo_id: self._selecionar_robo(rid),
            )
            self._botoes_robo[robo_id] = btn
            opcoes.add_widget(btn)

        btn_comecar = ButtonLike(
            text="Começar duelo",
            cor=(0.91, 0.27, 0.38, 1),
            cor_texto=(1, 1, 1, 1),
            on_press=self._começar_duelo,
            altura=dp(54),
        )
        btn_tutorial = ButtonLike(
            text="Regras rápidas",
            cor=(0.16, 0.24, 0.28, 1),
            on_press=self._mostrar_tutorial,
            altura=dp(46),
        )

        root.add_widget(titulo)
        root.add_widget(subtitulo)
        root.add_widget(self.lbl_estado)
        root.add_widget(self.lbl_dica)
        root.add_widget(opcoes)
        root.add_widget(btn_comecar)
        root.add_widget(btn_tutorial)
        if kivy_platform != "android":
            aviso = Label(
                text="Antes do APK: python gerar_cartas.py",
                font_size=dp(10),
                color=(0.55, 0.55, 0.55, 1),
                size_hint_y=None,
                height=dp(36),
                halign="center",
            )
            aviso.bind(size=lambda *_: setattr(aviso, "text_size", aviso.size))
            root.add_widget(Label())
            root.add_widget(aviso)
        self.add_widget(_envolver_centralizado(root))
        self._atualizar_estado()

    def _selecionar_robo(self, escolha):
        self.robo_escolhido = escolha
        self._atualizar_estado()

    def _mostrar_tutorial(self, *_):
        self.lbl_dica.text = "Toque nas cartas para atacar. Defender reduz o dano do próximo golpe e concentrar cria energia para ataques mais fortes."
        self.lbl_estado.text = "Novas ações: defesa e foco"

    def _atualizar_estado(self):
        nomes = {1: "Metabee", 2: "Rokusho", 3: "Aleatório"}
        self.lbl_estado.text = f"Robo selecionado: {nomes[self.robo_escolhido]}"
        self.lbl_dica.text = (
            "Defender reduz dano e concentrar gera energia para golpes mais fortes."
            if self.robo_escolhido != 3 else
            "O modo aleatório troca o adversário para deixar cada partida diferente."
        )

    def _começar_duelo(self, *_):
        escolha = self.robo_escolhido
        if escolha == 3:
            escolha = 1 if random.random() < 0.5 else 2
        app = App.get_running_app()
        app.iniciar_batalha(escolha)
        self.manager.current = "batalha"


class ButtonLike(ButtonBehavior, BoxLayout):
    def __init__(self, text="", cor=(0.2, 0.2, 0.3, 1), cor_texto=(1, 1, 1, 1),
                 on_press=None, altura=dp(80), **kwargs):
        super().__init__(
            size_hint_y=None, height=altura, padding=dp(8), **kwargs
        )
        self._callback = on_press
        with self.canvas.before:
            self._cor = Color(*cor)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)])
        self.bind(pos=self._sync, size=self._sync)
        lbl = Label(
            text=text, font_size=dp(13), color=cor_texto,
            halign="center", valign="middle",
        )
        lbl.bind(size=lambda *_: setattr(lbl, "text_size", lbl.size))
        self.add_widget(lbl)

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size

    def on_release(self):
        if self._callback:
            self._callback()


class TelaBatalha(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.batalha = Batalha()
        self._cpu_agendado = None

        root = BoxLayout(orientation="vertical", padding=dp(6), spacing=dp(4))

        self.lbl_acao = Label(
            text="",
            font_size=dp(12),
            bold=True,
            color=(1, 0.82, 0.4, 1),
            size_hint_y=None,
            height=dp(52),
            halign="center",
            valign="middle",
        )
        self.lbl_acao.bind(
            size=lambda *_: setattr(self.lbl_acao, "text_size", self.lbl_acao.size)
        )

        arena = BoxLayout(size_hint_y=1, spacing=dp(4))
        self.col_jogador = ColunaJogador(
            "VOCÊ", COR_DESTAQUE_J1, on_carta_tap=self._jogador_atacou
        )
        self.lbl_vs = Label(
            text="VS",
            font_size=dp(14),
            bold=True,
            size_hint_x=None,
            width=dp(28),
            color=(0.9, 0.9, 0.9, 1),
            halign="center",
        )
        self.col_cpu = ColunaJogador("CPU", COR_DESTAQUE_J2)

        arena.add_widget(self.col_jogador)
        arena.add_widget(self.lbl_vs)
        arena.add_widget(self.col_cpu)

        self.acoes = BoxLayout(orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(44))
        self.btn_defender = ButtonLike(
            text="Defender",
            cor=(0.13, 0.32, 0.2, 1),
            altura=dp(40),
            on_press=self._defender_jogador,
        )
        self.btn_concentrar = ButtonLike(
            text="Concentrar",
            cor=(0.22, 0.4, 0.5, 1),
            altura=dp(40),
            on_press=self._concentrar_jogador,
        )
        self.acoes.add_widget(self.btn_defender)
        self.acoes.add_widget(self.btn_concentrar)

        self.btn_voltar = ButtonLike(
            text="Menu",
            cor=(0.2, 0.22, 0.32, 1),
            altura=dp(42),
            on_press=self._voltar_menu,
        )

        root.add_widget(self.lbl_acao)
        root.add_widget(arena)
        root.add_widget(self.acoes)
        root.add_widget(self.btn_voltar)
        self.add_widget(_envolver_centralizado(root, largura_max=dp(560)))

    def iniciar(self, escolha):
        self.batalha.iniciar(escolha)
        self._atualizar_tela(msg="Novo duelo iniciado — ataca, defenda-se ou concentre energia.")

    def _voltar_menu(self, *_):
        if self._cpu_agendado:
            Clock.unschedule(self._cpu_agendado)
            self._cpu_agendado = None
        self.manager.current = "menu"

    def _atualizar_tela(self, msg=None, destaque_j1=None, destaque_j2=None):
        b = self.batalha
        clicavel = b.vez_jogador and not b.terminada
        self.col_jogador.atualizar(b.jogador, destaque_j1, clicavel=clicavel)
        self.col_cpu.atualizar(b.cpu, destaque_j2, clicavel=False)
        self.lbl_acao.text = msg or b.texto_status()
        self.btn_defender._callback = None if b.terminada or not b.vez_jogador else self._defender_jogador
        self.btn_concentrar._callback = None if b.terminada or not b.vez_jogador else self._concentrar_jogador
        self.btn_defender.opacity = 1 if not b.terminada and b.vez_jogador else 0.6
        self.btn_concentrar.opacity = 1 if not b.terminada and b.vez_jogador else 0.6

    def _jogador_atacou(self, num):
        self._processar_acao("atacar", num)

    def _defender_jogador(self, *_):
        self._processar_acao("defender")

    def _concentrar_jogador(self, *_):
        self._processar_acao("concentrar")

    def _processar_acao(self, acao, escolha=None):
        b = self.batalha
        if b.terminada or not b.vez_jogador:
            return
        if acao == "atacar":
            if escolha not in b.partes_disponiveis():
                parte = b.jogador.partes[escolha]
                if parte.destruido:
                    self.lbl_acao.text = f"{NOMES_SLOT[escolha]} destruída — escolha outra."
                else:
                    self.lbl_acao.text = f"{NOMES_SLOT[escolha]} não pode atacar (sem ATK)."
                return
        resultado = b.agir_jogador(acao, escolha)
        self._mostrar_resultado(resultado, atacante_jogador=True)
        if not b.terminada:
            self._cpu_agendado = Clock.schedule_once(lambda *_: self._turno_cpu(), 1.0)

    def _turno_cpu(self):
        self._cpu_agendado = None
        b = self.batalha
        if b.terminada:
            return
        self.lbl_acao.text = f"CPU ({b.cpu.nome}) analisando a jogada..."
        self.col_cpu.atualizar(b.cpu)
        Clock.schedule_once(lambda *_: self._executar_cpu(), 0.7)

    def _executar_cpu(self):
        b = self.batalha
        if b.terminada:
            return
        resultado = b.agir_cpu()
        self._mostrar_resultado(resultado, atacante_jogador=False)

    def _mostrar_resultado(self, resultado: ResultadoAtaque, atacante_jogador: bool):
        b = self.batalha
        if atacante_jogador:
            destaque_j1, destaque_j2 = resultado.carta_num, resultado.alvo_num
            atacante = b.jogador
        else:
            destaque_j1, destaque_j2 = resultado.alvo_num, resultado.carta_num
            atacante = b.cpu

        defensor = b.cpu if atacante_jogador else b.jogador

        if resultado.acao == "atacar":
            parte_atk = atacante.partes[resultado.carta_num]
            alvo_slot = NOMES_PARTES[resultado.alvo_num]
            parte_alvo = defensor.partes[resultado.alvo_num]
            msg = (
                f"{atacante.nome} · {parte_atk.nome}\n"
                f"→ {alvo_slot} ({parte_alvo.nome}): {resultado.dano} de dano"
            )
            if resultado.especial_ativado:
                msg = f"ESPECIAL {resultado.nome_especial}!\n{msg}"
        else:
            msg = "\n".join(resultado.mensagens)
            if resultado.acao == "concentrar":
                msg += f"\nEnergia atual: {resultado.energia}/3"
            destaque_j1 = destaque_j2 = None

        self._atualizar_tela(msg=msg, destaque_j1=destaque_j1, destaque_j2=destaque_j2)

        if b.terminada:
            Clock.schedule_once(
                lambda *_: self._atualizar_tela(msg=b.texto_status()),
                1.4,
            )


def _centralizar_janela():
    if kivy_platform == "android":
        return
    try:
        w, h = Window.size
        sw, sh = Window.system_size
        Window.left = max(0, int((sw - w) / 2))
        Window.top = max(0, int((sh - h) / 2))
    except Exception:
        pass


class MedabotsApp(App):
    title = "Medabots Cardgame"

    def build(self):
        registrar_recursos()
        Window.clearcolor = COR_FUNDO
        if kivy_platform != "android":
            Window.size = (LARGURA_PAINEL, 780)
            Clock.schedule_once(lambda *_: _centralizar_janela(), 0)
        sm = ScreenManager()
        self.tela_menu = TelaMenu(name="menu")
        self.tela_batalha = TelaBatalha(name="batalha")
        sm.add_widget(self.tela_menu)
        sm.add_widget(self.tela_batalha)
        return sm

    def iniciar_batalha(self, escolha):
        self.tela_batalha.iniciar(escolha)
        self.root.current = "batalha"


if __name__ == "__main__":
    MedabotsApp().run()
