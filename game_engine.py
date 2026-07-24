"""Motor do jogo — sem I/O de terminal ou UI."""
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

CHAVES_CARTA = {1: "cabeca", 2: "braco_dir", 3: "braco_esq", 4: "pernas"}
NOMES_PARTES = {1: "Cabeça", 2: "Braço Direito", 3: "Braço Esquerdo", 4: "Pernas"}
CHAVES_PARTE = {1: "cabeca", 2: "braco_dir", 3: "braco_esq", 4: "pernas"}


class ParteCorpo:
    def __init__(
        self,
        nome,
        hp,
        ataque=0,
        ataque_especial=None,
        limite_especial=0,
        robo_id=None,
        slot=None,
    ):
        self.nome = nome
        self.hp_max = hp
        self.hp = hp
        self.ataque = ataque
        self.ataque_especial = ataque_especial
        self.limite_especial = limite_especial if ataque_especial else 0
        self.usos_especial_restantes = self.limite_especial
        self.robo_id = robo_id
        self.slot = slot
        self.destruido = False

    @property
    def imagem(self):
        if self.robo_id and self.slot:
            return f"cartas/{self.robo_id}/{CHAVES_CARTA[self.slot]}.png"
        return None

    def receber_dano(self, quantidade):
        if self.destruido:
            return 0
        self.hp -= quantidade
        if self.hp <= 0:
            self.hp = 0
            self.destruido = True
        return quantidade

    def especial_disponivel(self):
        return bool(self.ataque_especial and self.usos_especial_restantes > 0)

    def consumir_uso_especial(self):
        if self.usos_especial_restantes > 0:
            self.usos_especial_restantes -= 1


class Medabot:
    def __init__(self, nome, medalha, cabeca, braco_dir, braco_esq, pernas, robo_id=None):
        self.nome = nome
        self.medalha = medalha
        self.robo_id = robo_id or nome.lower()
        self.partes = {1: cabeca, 2: braco_dir, 3: braco_esq, 4: pernas}
        self.defesa_ativa = False
        self.energia = 0

    @property
    def imagem(self):
        return f"{self.robo_id}.jpg"

    def esta_ativo(self):
        return not self.partes[1].destruido

    def ativar_defesa(self):
        self.defesa_ativa = True
        return self.defesa_ativa

    def receber_dano(self, quantidade):
        if self.defesa_ativa:
            quantidade = max(1, quantidade // 2)
            self.defesa_ativa = False
        for parte in self.partes.values():
            if parte.destruido:
                continue
            parte.receber_dano(quantidade)
            break
        return quantidade

    def concentrar(self):
        self.energia = min(self.energia + 1, 3)
        return self.energia


def _criar_parte(nome, hp, robo_id, slot, ataque=0, ataque_especial=None, limite_especial=0):
    return ParteCorpo(
        nome,
        hp,
        ataque=ataque,
        ataque_especial=ataque_especial,
        limite_especial=limite_especial,
        robo_id=robo_id,
        slot=slot,
    )


def criar_medabot(robo_id):
    if robo_id == "metabee":
        return Medabot(
            "Metabee",
            "Kabuto",
            _criar_parte(
                "Missile", 40, robo_id, 1,
                ataque=15, ataque_especial="Seeker Blast", limite_especial=2,
            ),
            _criar_parte("Revolver", 30, robo_id, 2, ataque=12),
            _criar_parte("Submachine Gun", 30, robo_id, 3, ataque=10),
            _criar_parte("Ochitsuki", 50, robo_id, 4),
            robo_id,
        )
    return Medabot(
        "Rokusho",
        "Kuwagata",
        _criar_parte(
            "Antenna", 35, robo_id, 1,
            ataque=12, ataque_especial="Antenna Search", limite_especial=2,
        ),
        _criar_parte("Sword", 35, robo_id, 2, ataque=15),
        _criar_parte("Pincer", 35, robo_id, 3, ataque=14),
        _criar_parte("Tatasan", 45, robo_id, 4),
        robo_id,
    )


def configurar_duelo(escolha_jogador: int) -> Tuple[Medabot, Medabot]:
    if escolha_jogador == 1:
        return criar_medabot("metabee"), criar_medabot("rokusho")
    return criar_medabot("rokusho"), criar_medabot("metabee")


def partes_atacaveis(atacante: Medabot) -> List[int]:
    return [
        num
        for num, p in atacante.partes.items()
        if not p.destruido and (p.ataque > 0 or num == 1)
    ]


def escolher_carta_cpu(atacante: Medabot, partes_disponiveis: List[int]) -> int:
    cabeca = atacante.partes[1]
    if 1 in partes_disponiveis and cabeca.especial_disponivel() and random.random() < 0.55:
        return 1
    return max(partes_disponiveis, key=lambda n: atacante.partes[n].ataque)


@dataclass
class ResultadoAtaque:
    carta_num: int = 0
    alvo_num: int = 0
    dano: int = 0
    especial_ativado: bool = False
    nome_especial: Optional[str] = None
    mensagens: List[str] = field(default_factory=list)
    acao: str = "atacar"
    energia: int = 0


def resolver_especial_cabeca(atacante, parte_atacante, dano, escolha):
    msg_visual = f"{atacante.nome} usa carta [{parte_atacante.nome}]"
    especial_ativado = False
    nome_especial = None
    mensagens = []

    if escolha != 1 or not parte_atacante.ataque_especial:
        return dano, msg_visual, especial_ativado, nome_especial, mensagens

    if parte_atacante.especial_disponivel():
        if random.random() < 0.4:
            dano = parte_atacante.ataque * 2
            parte_atacante.consumir_uso_especial()
            especial_ativado = True
            nome_especial = parte_atacante.ataque_especial
            msg_visual = f"ESPECIAL: {parte_atacante.ataque_especial}!"
            mensagens.append(
                f"Especial {parte_atacante.ataque_especial}! "
                f"Usos: {parte_atacante.usos_especial_restantes}/"
                f"{parte_atacante.limite_especial}"
            )
        else:
            mensagens.append("Especial não ativou — ataque normal.")
    else:
        mensagens.append(f"Especial {parte_atacante.ataque_especial} esgotado.")

    return dano, msg_visual, especial_ativado, nome_especial, mensagens


def rolar_alvo(defensor: Medabot) -> int:
    alvo_num = random.randint(1, 4)
    tentativas = 0
    while defensor.partes[alvo_num].destruido and tentativas < 4:
        alvo_num = (alvo_num % 4) + 1
        tentativas += 1
    return alvo_num


def executar_ataque(atacante: Medabot, defensor: Medabot, escolha: int) -> ResultadoAtaque:
    parte_atacante = atacante.partes[escolha]
    dano = parte_atacante.ataque
    msg_visual = f"{atacante.nome} usa [{parte_atacante.nome}]"

    dano, msg_visual, especial, nome_esp, msgs = resolver_especial_cabeca(
        atacante, parte_atacante, dano, escolha
    )

    bonus_energia = 0
    if atacante.energia > 0:
        bonus_energia = min(atacante.energia, 2)
        dano += bonus_energia
        atacante.energia = 0
        msgs.append(f"Concentração liberada: +{bonus_energia} de dano")

    alvo_num = rolar_alvo(defensor)
    parte_defensora = defensor.partes[alvo_num]
    if defensor.defesa_ativa:
        dano = max(1, dano // 2)
        defensor.defesa_ativa = False
        msgs.append(f"{defensor.nome} defendeu e recebeu menos dano.")
    parte_defensora.receber_dano(dano)

    msgs.append(f"Alvo: {NOMES_PARTES[alvo_num]} ({parte_defensora.nome}) — {dano} de dano")
    return ResultadoAtaque(
        carta_num=escolha,
        alvo_num=alvo_num,
        dano=dano,
        especial_ativado=especial,
        nome_especial=nome_esp,
        mensagens=msgs + [msg_visual],
        acao="atacar",
        energia=bonus_energia,
    )


def executar_acao(atacante: Medabot, defensor: Medabot, acao: str, escolha: Optional[int] = None) -> ResultadoAtaque:
    if acao == "atacar":
        return executar_ataque(atacante, defensor, escolha)
    if acao == "defender":
        atacante.ativar_defesa()
        return ResultadoAtaque(
            mensagens=[f"{atacante.nome} entrou em modo defesa!"],
            acao="defender",
        )
    if acao == "concentrar":
        energia = atacante.concentrar()
        return ResultadoAtaque(
            mensagens=[f"{atacante.nome} concentrou energia ({energia}/3)."],
            acao="concentrar",
            energia=energia,
        )
    raise ValueError(f"Ação desconhecida: {acao}")


def mensagem_vitoria(jogador: Medabot, cpu: Medabot) -> str:
    if jogador.esta_ativo() and not cpu.esta_ativo():
        return f"Você venceu com {jogador.nome}!"
    if cpu.esta_ativo() and not jogador.esta_ativo():
        return f"A CPU venceu com {cpu.nome}. Tente de novo!"
    return "Empate — ambos derrotados!"


class Batalha:
    def __init__(self):
        self.jogador: Optional[Medabot] = None
        self.cpu: Optional[Medabot] = None
        self.turno = 1
        self.vez_jogador = True
        self.terminada = False

    def iniciar(self, escolha_robo: int):
        self.jogador, self.cpu = configurar_duelo(escolha_robo)
        self.turno = 1
        self.vez_jogador = True
        self.terminada = False

    def atacante_atual(self) -> Medabot:
        return self.jogador if self.vez_jogador else self.cpu

    def defensor_atual(self) -> Medabot:
        return self.cpu if self.vez_jogador else self.jogador

    def partes_disponiveis(self) -> List[int]:
        return partes_atacaveis(self.atacante_atual())

    def agir_jogador(self, acao: str, escolha: Optional[int] = None) -> ResultadoAtaque:
        return self._resolver_turno(self.jogador, self.cpu, acao, escolha)

    def agir_cpu(self) -> ResultadoAtaque:
        if self.cpu.defesa_ativa is False and self.cpu.partes[1].hp <= 20 and random.random() < 0.35:
            return self._resolver_turno(self.cpu, self.jogador, "defender")
        if self.cpu.energia < 3 and random.random() < 0.3:
            return self._resolver_turno(self.cpu, self.jogador, "concentrar")
        disponiveis = partes_atacaveis(self.cpu)
        escolha = escolher_carta_cpu(self.cpu, disponiveis)
        return self._resolver_turno(self.cpu, self.jogador, "atacar", escolha)

    def _resolver_turno(self, atacante, defensor, acao: str, escolha: Optional[int] = None) -> ResultadoAtaque:
        resultado = executar_acao(atacante, defensor, acao, escolha=escolha)
        if not defensor.esta_ativo():
            self.terminada = True
            return resultado
        if self.vez_jogador:
            self.vez_jogador = False
        else:
            self.vez_jogador = True
            self.turno += 1
        return resultado

    def texto_status(self) -> str:
        if self.terminada:
            return mensagem_vitoria(self.jogador, self.cpu)
        if self.vez_jogador:
            return (
                f"Rodada {self.turno} — ataque, defenda-se ou concentre energia"
            )
        return f"Rodada {self.turno} — vez da CPU..."
