"""Painel visual da batalha (desktop Tkinter) — partes no formato do corpo."""
from tkinter import Tk, Label, Frame, font as tkfont

from assets_paths import caminho_asset
from game_engine import CHAVES_PARTE

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

TAMANHO_CARTA = (100, 140)
TAMANHO_RETRATO = (140, 180)
NOMES_SLOT = {1: "Cabeça", 2: "Braço D.", 3: "Braço E.", 4: "Pernas"}


def carregar_foto(nome_arquivo, tamanho=TAMANHO_CARTA):
    if Image is None or ImageTk is None:
        return None
    caminho = caminho_asset(nome_arquivo)
    if caminho is None:
        return None
    img = Image.open(caminho).convert("RGBA")
    img.thumbnail(tamanho, Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)


class PainelBatalha:
    def __init__(self):
        self.root = Tk()
        self.root.title("Medabots — Arena")
        self.root.configure(bg="#141624")
        self.root.geometry("980x720")
        self.root.resizable(True, True)

        self._fotos = {}
        titulo_font = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        status_font = tkfont.Font(family="Segoe UI", size=9)

        topo = Label(
            self.root,
            text="Campeonato Medabots",
            font=titulo_font,
            fg="#e94560",
            bg="#141624",
        )
        topo.pack(pady=(8, 2))

        arena = Frame(self.root, bg="#141624")
        arena.pack(fill="both", expand=True, padx=10)

        self._col_j1 = self._criar_coluna_jogador(arena, 0, "VOCÊ · Metabee", "#E5B13A")
        self.lbl_vs = Label(arena, text="VS", font=titulo_font, fg="#f5f5f5", bg="#141624")
        self.lbl_vs.grid(row=0, column=1, rowspan=3, padx=8)
        self._col_j2 = self._criar_coluna_jogador(arena, 2, "CPU · Rokusho", "#4A6FA5")

        self.lbl_acao = Label(
            self.root,
            text="Aguardando turno...",
            font=status_font,
            fg="#ffd166",
            bg="#141624",
            wraplength=940,
        )
        self.lbl_acao.pack(pady=(4, 10))

        self.root.update()

    def _criar_coluna_jogador(self, parent, col, titulo, cor_borda):
        col_frame = Frame(parent, bg="#141624")
        col_frame.grid(row=0, column=col, sticky="n")

        Label(
            col_frame,
            text=titulo,
            font=tkfont.Font(family="Segoe UI", size=9, weight="bold"),
            fg=cor_borda,
            bg="#141624",
        ).pack()

        col_data = {
            "retrato": Label(col_frame, bg="#1c2238"),
            "nome": Label(
                col_frame,
                text="",
                font=tkfont.Font(family="Segoe UI", size=9),
                fg="#a8dadc",
                bg="#141624",
                justify="center",
            ),
            "cartas": {},
            "stats": {},
            "cor_borda": cor_borda,
            "frame_corpo": Frame(col_frame, bg="#141624"),
        }

        col_data["retrato"].pack(pady=(4, 2))
        col_data["nome"].pack()
        col_data["frame_corpo"].pack(pady=6)

        corpo = col_data["frame_corpo"]

        # Cabeça (centro)
        linha_cabeca = Frame(corpo, bg="#141624")
        linha_cabeca.pack()
        self._montar_carta(col_data, linha_cabeca, 1)

        # Braços: E. | D.
        linha_bracos = Frame(corpo, bg="#141624")
        linha_bracos.pack(pady=4)
        self._montar_carta(col_data, linha_bracos, 3)
        self._montar_carta(col_data, linha_bracos, 2)

        # Pernas (centro)
        linha_pernas = Frame(corpo, bg="#141624")
        linha_pernas.pack()
        self._montar_carta(col_data, linha_pernas, 4)

        return col_data

    def _montar_carta(self, col_data, parent, num):
        frame = Frame(
            parent,
            bg="#122a4a",
            highlightthickness=2,
            highlightbackground="#122a4a",
        )
        frame.pack(side="left", padx=4)

        Label(
            frame,
            text=NOMES_SLOT[num],
            font=tkfont.Font(family="Segoe UI", size=7, weight="bold"),
            fg="#ffd166",
            bg="#122a4a",
        ).pack()

        lbl_img = Label(frame, bg="#1c2238")
        lbl_img.pack(padx=2, pady=2)

        lbl_stat = Label(
            frame,
            text="",
            font=tkfont.Font(family="Consolas", size=7),
            fg="#caf0f8",
            bg="#122a4a",
            justify="center",
            width=16,
        )
        lbl_stat.pack(pady=(0, 2))

        col_data["cartas"][num] = (frame, lbl_img)
        col_data["stats"][num] = lbl_stat

    def _caminho_carta(self, medabot, num_parte):
        robo = medabot.robo_id
        chave = CHAVES_PARTE.get(num_parte)
        if chave:
            carta = f"cartas/{robo}/{chave}.png"
            if caminho_asset(carta):
                return carta
        parte = medabot.partes[num_parte]
        return parte.imagem or medabot.imagem

    def _definir_imagem(self, label, chave, nome_arquivo, tamanho=TAMANHO_CARTA):
        foto = carregar_foto(nome_arquivo, tamanho)
        if foto is not None:
            self._fotos[chave] = foto
            label.configure(image=foto, text="")
        else:
            label.configure(
                image="",
                text=f"[{nome_arquivo or '?'}]\nRode:\npython gerar_cartas.py",
                fg="#888",
                font=tkfont.Font(size=7),
            )

    def _texto_stat_carta(self, parte, num):
        if parte.destruido:
            return f"{parte.nome}\nDESTRUIDO"
        linha = f"{parte.nome}\n{parte.hp}/{parte.hp_max}"
        if parte.ataque > 0:
            linha += f" ATK{parte.ataque}"
        else:
            linha += " (sem ATK)"
        return linha

    def _cabecalho_medabot(self, medabot):
        cabeca = medabot.partes[1]
        estado = "ATIVO" if medabot.esta_ativo() else "DERROTADO"
        especial = ""
        if cabeca.ataque_especial:
            especial = (
                f"\nEsp: {cabeca.ataque_especial} "
                f"{cabeca.usos_especial_restantes}/{cabeca.limite_especial}"
            )
        return f"{medabot.nome} ({medabot.medalha})\n{estado}{especial}"

    def _atualizar_jogador(self, col, medabot, destaque=None):
        robo = medabot.robo_id
        retrato = f"{robo}.jpg"
        if not caminho_asset(retrato):
            retrato = medabot.imagem

        self._definir_imagem(
            col["retrato"],
            f"retrato_{robo}",
            retrato,
            TAMANHO_RETRATO,
        )
        col["nome"].configure(text=self._cabecalho_medabot(medabot))

        for num in (1, 2, 3, 4):
            frame, lbl_img = col["cartas"][num]
            parte = medabot.partes[num]
            caminho = self._caminho_carta(medabot, num)
            self._definir_imagem(lbl_img, f"carta_{robo}_{num}", caminho)

            if destaque == num:
                frame.configure(highlightbackground=col["cor_borda"], highlightthickness=3)
                lbl_img.configure(bg="#1a3a1a" if not parte.destruido else "#4a1010")
            else:
                cor_frame = "#4a1010" if parte.destruido else "#122a4a"
                frame.configure(highlightbackground=cor_frame, highlightthickness=2)
                lbl_img.configure(bg="#1c2238" if not parte.destruido else "#2a1010")

            col["stats"][num].configure(text=self._texto_stat_carta(parte, num))

    def atualizar(
        self,
        medabot_j1,
        medabot_j2,
        mensagem="",
        parte_j1=None,
        parte_j2=None,
    ):
        self._atualizar_jogador(self._col_j1, medabot_j1, parte_j1)
        self._atualizar_jogador(self._col_j2, medabot_j2, parte_j2)
        if mensagem:
            self.lbl_acao.configure(text=mensagem)
        self._refresh()

    def fechar(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def _refresh(self):
        self.root.update_idletasks()
        self.root.update()
