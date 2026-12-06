from .modelos import TelemetriaZona, DecisaoAlerta, NivelRisco

MAPA_INSTITUICOES = {
    "cheia": ["PROCIV-SIM", "BOMBEIROS-SIM"],
    "deslizamento": ["PROCIV-SIM", "BOMBEIROS-SIM", "SAUDE-COE-SIM"],
    "incendio": ["BOMBEIROS-SIM", "PROCIV-SIM", "SAUDE-COE-SIM"],
    "seca": ["PROCIV-SIM", "SAUDE-COE-SIM"],
}


def avaliar_telemetria(dados: TelemetriaZona) -> DecisaoAlerta:
    nivel: NivelRisco = "baixo"
    motivos: list[str] = []

    if dados.tipologia == "cheia":
        if dados.precipitacao_mm >= 65 or (dados.nivel_rio_m is not None and dados.nivel_rio_m >= 4.5):
            nivel = "critico"
            motivos.append("Limiar crítico de chuva/cota fluvial para cheia")
        elif dados.precipitacao_mm >= 35:
            nivel = "alto"
            motivos.append("Precipitação elevada na bacia")
        elif dados.precipitacao_mm >= 15:
            nivel = "moderado"
            motivos.append("Chuva moderada em monitorização")

    elif dados.tipologia == "deslizamento":
        if dados.precipitacao_mm >= 50 and dados.humidade_relativa >= 80:
            nivel = "critico"
            motivos.append("Solo saturado com chuva intensa em encosta")
        elif dados.precipitacao_mm >= 25:
            nivel = "alto"
            motivos.append("Acumulação de chuva em zona de encosta")

    elif dados.tipologia == "incendio":
        if dados.temperatura_c >= 38 and dados.velocidade_vento_kmh >= 30 and dados.humidade_relativa <= 30:
            nivel = "critico"
            motivos.append("Condições meteorológicas extremas de propagação de incêndio")
        elif dados.temperatura_c >= 34 and dados.velocidade_vento_kmh >= 20:
            nivel = "alto"
            motivos.append("Temperatura alta e vento moderado/forte em corredor florestal")

    elif dados.tipologia == "seca":
        if dados.humidade_relativa <= 20 and dados.temperatura_c >= 35:
            nivel = "alto"
            motivos.append("Deficit hídrico severo e calor persistente")
        elif dados.humidade_relativa <= 35:
            nivel = "moderado"
            motivos.append("Humidade baixa em área agrícola")

    gerar_alerta = nivel in ("alto", "critico")
    instituicoes = MAPA_INSTITUICOES[dados.tipologia] if gerar_alerta else []
    descricao = "; ".join(motivos) if motivos else "Parâmetros dentro da normalidade"

    return DecisaoAlerta(
        codigo_zona=dados.codigo_zona,
        tipologia=dados.tipologia,
        nivel_risco=nivel,
        gerar_alerta=gerar_alerta,
        mensagem=f"[{dados.codigo_zona} | {nivel.upper()}] {descricao}",
        instituicoes_alvo=instituicoes,
    )