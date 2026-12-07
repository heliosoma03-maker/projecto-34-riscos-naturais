from datetime import datetime, timezone
import os
from typing import Callable

import httpx

from servico_nucleo.app.modelos import TelemetriaZona
from servico_nucleo.app.motor_risco import avaliar_telemetria
from servico_nucleo.app.repositorio import (
    obter_zona_por_codigo,
    obter_instituicoes_ativas_por_siglas,
    registar_leitura_meteorologica,
    registar_alerta,
    registar_notificacao,
    registar_auditoria,
)
from .despachante import enviar_webhook_com_retentativa, FalhaEntregaWebhook


def executar_fluxo_telemetria(
    conn,
    dados: TelemetriaZona,
    fonte_servico: str,
    correlation_id: str,
    post_fn: Callable[[str, dict], int],
) -> dict:
    decisao = avaliar_telemetria(dados)
    entregas = []

    try:
        with conn.cursor(dictionary=True) as cursor:
            zona = obter_zona_por_codigo(cursor, dados.codigo_zona)
            zona_id = zona["id"] if zona else None

            leitura_id = registar_leitura_meteorologica(
                cursor=cursor,
                zona_id=zona_id,
                fonte_servico=fonte_servico,
                dados=dados,
                nivel_risco=decisao.nivel_risco,
            )
            registar_auditoria(
                cursor=cursor,
                acao="INGESTAO_TELEMETRIA",
                entidade="leituras_meteorologicas",
                entidade_id=str(leitura_id),
                detalhes=f"Leitura {decisao.nivel_risco} para {dados.codigo_zona}",
                correlation_id=correlation_id,
            )

            alerta_id = None
            if decisao.gerar_alerta:
                sufixo = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
                codigo_alerta = f"ALT-{sufixo}"
                alerta_id = registar_alerta(
                    cursor=cursor,
                    codigo_alerta=codigo_alerta,
                    zona_id=zona_id,
                    decisao=decisao,
                )
                registar_auditoria(
                    cursor=cursor,
                    acao="EMISSAO_ALERTA",
                    entidade="alertas",
                    entidade_id=str(alerta_id),
                    detalhes=f"Alerta {codigo_alerta} emitido para {dados.codigo_zona}",
                    correlation_id=correlation_id,
                )

                instituicoes = obter_instituicoes_ativas_por_siglas(cursor, decisao.instituicoes_alvo)
                payload = {
                    "correlation_id": correlation_id,
                    "codigo_alerta": codigo_alerta,
                    **decisao.model_dump(mode="json"),
                }

                for inst in instituicoes:
                    url = inst.get("webhook_url")
                    if not url:
                        continue
                    try:
                        resultado = enviar_webhook_com_retentativa(url, payload, post_fn)
                        registar_notificacao(
                            cursor=cursor,
                            alerta_id=alerta_id,
                            instituicao_id=inst["id"],
                            canal="webhook",
                            destino=url,
                            estado_envio="enviada",
                            tentativas=resultado["tentativas"],
                            detalhe_resposta=f"HTTP {resultado['status_http']}",
                        )
                        entregas.append({"instituicao": inst["sigla"], **resultado})
                    except FalhaEntregaWebhook as exc:
                        registar_notificacao(
                            cursor=cursor,
                            alerta_id=alerta_id,
                            instituicao_id=inst["id"],
                            canal="webhook",
                            destino=url,
                            estado_envio="falhada",
                            tentativas=3,
                            detalhe_resposta=str(exc),
                        )
                        entregas.append(
                            {
                                "instituicao": inst["sigla"],
                                "url": url,
                                "entregue": False,
                                "erro": str(exc),
                            }
                        )

        conn.commit()
        return {
            "correlation_id": correlation_id,
            "leitura_id": leitura_id,
            "alerta_id": alerta_id,
            "decisao": decisao.model_dump(mode="json"),
            "entregas_webhook": entregas,
        }
    except Exception:
        conn.rollback()
        raise


def processar_telemetria_e_alertas(conn, telemetria: TelemetriaZona, correlation_id: str) -> dict:
    fonte_servico = getattr(telemetria, "fonte_servico", None) or "ESTACAO-METEO-SIM"
    timeout_seg = float(os.getenv("WEBHOOK_TIMEOUT_SEG", "5.0"))

    def _post_json(url: str, payload: dict) -> int:
        response = httpx.post(url, json=payload, timeout=timeout_seg)
        return response.status_code

    return executar_fluxo_telemetria(
        conn=conn,
        dados=telemetria,
        fonte_servico=fonte_servico,
        correlation_id=correlation_id,
        post_fn=_post_json,
    )