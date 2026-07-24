"""Versão desktop: terminal + painel Tkinter (opcional)."""
import time

from game_engine import (
    NOMES_PARTES,
    Batalha,
    configurar_duelo,
    escolher_carta_cpu,
    executar_acao,
    partes_atacaveis,
)
from ui_imagens import PainelBatalha

painel = None
medabot_j1 = None
medabot_j2 = None


def menu_escolher_robo():
    print("\n" + "=" * 40)
    print("       CAMPEONATO MEDABOTS — VS CPU")
    print("=" * 40)
    print("\nEscolha seu Medabot:")
    print("  [1] Metabee  (Kabuto)  — ataque à distância")
    print("  [2] Rokusho  (Kuwagata) — combate corpo a corpo")
    print()

    while True:
        try:
            escolha = int(input("Digite 1 ou 2: "))
        except ValueError:
            print("Entrada inválida. Digite 1 ou 2.")
            continue
        if escolha in (1, 2):
            break
        print("Opção inválida. Digite 1 ou 2.")

    medabot_j1, medabot_j2 = configurar_duelo(escolha)
    print(f"\n✅ Você escolheu: {medabot_j1.nome}")
    print(f"🤖 CPU controlará: {medabot_j2.nome}")
    return medabot_j1, medabot_j2


def _kwargs_destaque(atacante, defensor, parte_atk=None, parte_alvo=None):
    kw = {}
    if atacante is medabot_j1 and parte_atk is not None:
        kw["parte_j1"] = parte_atk
    elif atacante is medabot_j2 and parte_atk is not None:
        kw["parte_j2"] = parte_atk
    if defensor is medabot_j1 and parte_alvo is not None:
        kw["parte_j1"] = parte_alvo
    elif defensor is medabot_j2 and parte_alvo is not None:
        kw["parte_j2"] = parte_alvo
    return kw


def atualizar_painel(mensagem="", atacante=None, defensor=None, parte_atk=None, parte_alvo=None):
    if not painel:
        return
    kw = {}
    if atacante is not None and defensor is not None:
        kw = _kwargs_destaque(atacante, defensor, parte_atk, parte_alvo)
    painel.atualizar(medabot_j1, medabot_j2, mensagem, **kw)


def _escolher_carta_jogador(atacante, partes_disponiveis):
    print(f"Cartas disponíveis para atacar: {partes_disponiveis}")
    for num in partes_disponiveis:
        p = atacante.partes[num]
        print(f"  [{num}] {NOMES_PARTES[num]} — {p.nome} (ATK {p.ataque})")

    escolha = int(input(f"Escolha a carta para atacar {partes_disponiveis}: "))
    while escolha not in partes_disponiveis:
        escolha = int(input("Escolha inválida. Tente novamente: "))
    return escolha


def _escolher_acao_jogador():
    print("\nOpções de ação:")
    print("  [1] Atacar")
    print("  [2] Defender")
    print("  [3] Concentrar")
    while True:
        try:
            escolha = int(input("Escolha 1, 2 ou 3: "))
        except ValueError:
            print("Entrada inválida.")
            continue
        if escolha in (1, 2, 3):
            return {1: "atacar", 2: "defender", 3: "concentrar"}[escolha]
        print("Opção inválida.")


def realizar_ataque(atacante, defensor):
    eh_cpu = atacante is medabot_j2

    if eh_cpu:
        print(f"\n🤖 Turno da CPU ({atacante.nome})...")
        atualizar_painel(f"CPU ({atacante.nome}) está escolhendo a ação...")
        time.sleep(0.8)
    else:
        print(f"\n👉 Seu turno com {atacante.nome}!")
        atualizar_painel("Sua vez — ataque, defenda-se ou concentre")

    if eh_cpu:
        if atacante.defesa_ativa is False and atacante.partes[1].hp <= 20 and time.time() % 2 < 1:
            acao = "defender"
        elif atacante.energia < 3 and time.time() % 3 < 1:
            acao = "concentrar"
        else:
            acao = "atacar"
    else:
        acao = _escolher_acao_jogador()

    if acao == "atacar":
        partes_disponiveis = partes_atacaveis(atacante)
        if not partes_disponiveis:
            print(f"{atacante.nome} não tem cartas funcionais para atacar!")
            return

        if eh_cpu:
            escolha = escolher_carta_cpu(atacante, partes_disponiveis)
            parte_atacante = atacante.partes[escolha]
            print(
                f"🤖 CPU usa [{escolha}] {NOMES_PARTES[escolha]} — "
                f"{parte_atacante.nome} (ATK {parte_atacante.ataque})"
            )
        else:
            escolha = _escolher_carta_jogador(atacante, partes_disponiveis)
            parte_atacante = atacante.partes[escolha]

        atualizar_painel(
            f"Atacando com {NOMES_PARTES[escolha]} — carta {parte_atacante.nome}",
            atacante,
            defensor,
            parte_atk=escolha,
        )

        print("🎲 Rolando o dado para definir o alvo...")
        atualizar_painel(
            f"🎲 {atacante.nome} rola o dado...",
            atacante,
            defensor,
            parte_atk=escolha,
        )
        time.sleep(1)

        resultado = executar_acao(atacante, defensor, acao, escolha=escolha)
        parte_defensora = defensor.partes[resultado.alvo_num]

        for msg in resultado.mensagens:
            print(msg)

        print(
            f"🎯 Alvo: {NOMES_PARTES[resultado.alvo_num]} (carta {parte_defensora.nome})!"
        )
        atualizar_painel(
            f"🎯 Alvo: {NOMES_PARTES[resultado.alvo_num]} — {resultado.dano} de dano",
            atacante,
            defensor,
            parte_atk=escolha,
            parte_alvo=resultado.alvo_num,
        )
        time.sleep(0.6)

        alvo_label = "seu" if defensor is medabot_j1 else "do oponente"
        print(
            f"💥 Dano de {resultado.dano} na carta "
            f"{NOMES_PARTES[resultado.alvo_num]} {alvo_label}!"
        )
        if parte_defensora.destruido:
            print(f"💥 A carta [{parte_defensora.nome}] foi DESTRUÍDA!")

        atualizar_painel(
            f"{resultado.dano} de dano em {defensor.nome} ({NOMES_PARTES[resultado.alvo_num]})",
            atacante,
            defensor,
            parte_alvo=resultado.alvo_num,
        )
        return

    if acao == "defender":
        resultado = executar_acao(atacante, defensor, acao)
        print(f"🛡️ {atacante.nome} entrou em modo defesa.")
        for msg in resultado.mensagens:
            print(msg)
        atualizar_painel(f"🛡️ {atacante.nome} se defendeu", atacante, defensor)
        return

    resultado = executar_acao(atacante, defensor, acao)
    print(f"⚡ {atacante.nome} concentrou energia.")
    for msg in resultado.mensagens:
        print(msg)
    atualizar_painel(f"⚡ {atacante.nome} concentrou energia", atacante, defensor)


def iniciar_painel():
    global painel
    try:
        painel = PainelBatalha()
        return True
    except Exception as e:
        print(f"(Painel visual indisponível: {e}. Rode: python gerar_cartas.py)")
        painel = None
        return False


def main():
    global medabot_j1, medabot_j2

    print("✨ BEM-VINDO AO CAMPEONATO MEDABOTS! ✨")
    print("Dica: execute 'python gerar_cartas.py' se as cartas ainda não existirem")
    print("App Android/touch: python main.py")

    medabot_j1, medabot_j2 = menu_escolher_robo()

    iniciar_painel()
    atualizar_painel(f"Batalha: {medabot_j1.nome} (você) vs {medabot_j2.nome} (CPU)")

    turno = 1
    while medabot_j1.esta_ativo() and medabot_j2.esta_ativo():
        print(f"\n=================== RODADA {turno} ===================")

        for m in (medabot_j1, medabot_j2):
            _exibir_status(m)
        atualizar_painel(f"Rodada {turno} — sua vez")

        realizar_ataque(medabot_j1, medabot_j2)
        if not medabot_j2.esta_ativo():
            break

        print("\n" + "~" * 40)
        for m in (medabot_j1, medabot_j2):
            _exibir_status(m)
        atualizar_painel(f"Rodada {turno} — vez da CPU")

        realizar_ataque(medabot_j2, medabot_j1)
        turno += 1
        time.sleep(0.5)

    batalha = Batalha()
    batalha.jogador, batalha.cpu = medabot_j1, medabot_j2
    batalha.terminada = True
    vencedor = batalha.texto_status()

    print("\n=================== FIM DE JOGO ===================")
    print(vencedor)
    if painel:
        atualizar_painel(vencedor)
        input("\nPressione Enter para fechar a janela de imagens...")
        painel.fechar()


def _exibir_status(medabot):
    print(f"\n🤖 {medabot.nome} (Medalha: {medabot.medalha})")
    print("-" * 30)
    nomes = {1: "Cabeça", 2: "Braço Dir.", 3: "Braço Esq.", 4: "Pernas"}
    for num, parte in medabot.partes.items():
        status = "❌ DESTRUIDO" if parte.destruido else f"❤️ HP: {parte.hp}/{parte.hp_max}"
        atq = f" | ⚔️ Atq: {parte.ataque}" if parte.ataque > 0 else ""
        if num == 1 and parte.ataque_especial:
            atq += (
                f" (Especial: {parte.ataque_especial} — "
                f"{parte.usos_especial_restantes}/{parte.limite_especial} usos)"
            )
        print(f"[{num}] {nomes[num]} — Carta: {parte.nome} | {status}{atq}")
    print("-" * 30)


if __name__ == "__main__":
    main()
