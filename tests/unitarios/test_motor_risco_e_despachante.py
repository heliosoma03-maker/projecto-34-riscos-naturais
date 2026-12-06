from servico_nucleo.app.modelos import TelemetriaZona
from servico_nucleo.app.motor_risco import avaliar_telemetria
from servico_integracoes.app.despachante import (
    enviar_webhook_com_retentativa,
    FalhaEntregaWebhook,
)
import pytest


def test_cheia_critica_gera_alerta_para_prociv_e_bombeiros():
    telemetria = TelemetriaZona(
        codigo_zona="ZR-001",
        tipologia="cheia",
        precipitacao_mm=74.2,
        temperatura_c=23.5,
        humidade_relativa=89.0,
        velocidade_vento_kmh=22.0,
        nivel_rio_m=4.7,
    )

    decisao = avaliar_telemetria(telemetria)

    assert decisao.nivel_risco == "critico"
    assert decisao.gerar_alerta is True
    assert decisao.instituicoes_alvo == ["PROCIV-SIM", "BOMBEIROS-SIM"]


def test_seca_moderada_nao_dispara_alerta_critico():
    telemetria = TelemetriaZona(
        codigo_zona="ZR-004",
        tipologia="seca",
        precipitacao_mm=0.0,
        temperatura_c=31.0,
        humidade_relativa=32.0,
        velocidade_vento_kmh=12.0,
    )

    decisao = avaliar_telemetria(telemetria)

    assert decisao.nivel_risco == "moderado"
    assert decisao.gerar_alerta is False
    assert decisao.instituicoes_alvo == []


def test_webhook_recupera_apos_falha_temporaria():
    tentativas = iter([503, 200])

    def fake_post(url: str, payload: dict) -> int:
        return next(tentativas)

    resultado = enviar_webhook_com_retentativa(
        url_destino="https://exemplo.local/hooks/bombeiros",
        payload={"alerta": "ALT-TESTE"},
        post_fn=fake_post,
        max_tentativas=3,
        espera_base_seg=0.01,
    )

    assert resultado["entregue"] is True
    assert resultado["tentativas"] == 2
    assert resultado["status_http"] == 200


def test_webhook_lanca_excecao_quando_esgota_tentativas():
    def fake_post_falha(url: str, payload: dict) -> int:
        return 500

    with pytest.raises(FalhaEntregaWebhook):
        enviar_webhook_com_retentativa(
            url_destino="https://exemplo.local/hooks/saude-coe",
            payload={"alerta": "ALT-FALHA"},
            post_fn=fake_post_falha,
            max_tentativas=2,
            espera_base_seg=0.01,
        )