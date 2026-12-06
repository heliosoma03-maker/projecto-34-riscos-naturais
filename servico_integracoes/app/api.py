import os
import uuid
from fastapi import FastAPI, HTTPException, Header, status
import httpx
from pydantic import BaseModel, Field

from servico_nucleo.app.db import get_connection
from servico_nucleo.app.modelos import TelemetriaZona
from servico_nucleo.app.ocorrencias_service import (
    NovaOcorrenciaIn,
    criar_ocorrencia_e_despachar,
)
from .fluxo_telemetria import executar_fluxo_telemetria

app = FastAPI(title="Projecto 34 — API de Integração e Riscos")


class TelemetriaRequest(TelemetriaZona):
    fonte_servico: str = Field(default="ESTACAO-METEO-SIM", min_length=2, max_length=100)


class TelemetriaResponse(BaseModel):
    correlation_id: str
    leitura_id: int
    alerta_id: int | None
    decisao: dict
    entregas_webhook: list[dict]


class OcorrenciaResponse(BaseModel):
    correlation_id: str
    ocorrencia_id: int
    protocolo: str
    equipa_despachada: str | None


def _post_http_json(url: str, payload: dict) -> int:
    timeout_seg = float(os.getenv("WEBHOOK_TIMEOUT_SEG", "5.0"))
    try:
        with httpx.Client(timeout=timeout_seg) as client:
            resposta = client.post(url, json=payload)
            return resposta.status_code
    except httpx.RequestError:
        return 503


@app.get("/health")
def verificar_saude():
    return {"status": "ok", "servico": "projecto-34-integracoes"}


@app.post(
    "/api/v1/integracoes/telemetria",
    response_model=TelemetriaResponse,
    status_code=status.HTTP_201_CREATED,
)
def receber_telemetria(
    dados: TelemetriaRequest,
    x_correlation_id: str | None = Header(default=None, alias="X-Correlation-ID"),
):
    correlation_id = x_correlation_id or f"corr-{uuid.uuid4().hex[:12]}"
    conn = None
    try:
        conn = get_connection()
        resultado = executar_fluxo_telemetria(
            conn=conn,
            dados=dados,
            fonte_servico=dados.fonte_servico,
            correlation_id=correlation_id,
            post_fn=_post_http_json,
        )
        return resultado
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar telemetria ({correlation_id}): {exc}",
        ) from exc
    finally:
        if conn is not None:
            conn.close()


@app.post(
    "/api/v1/integracoes/ocorrencias",
    response_model=OcorrenciaResponse,
    status_code=status.HTTP_201_CREATED,
)
def registar_ocorrencia(
    dados: NovaOcorrenciaIn,
    x_correlation_id: str | None = Header(default=None, alias="X-Correlation-ID"),
):
    correlation_id = x_correlation_id or f"corr-{uuid.uuid4().hex[:12]}"
    conn = None
    try:
        conn = get_connection()
        return criar_ocorrencia_e_despachar(
            conn=conn,
            dados=dados,
            correlation_id=correlation_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao registar ocorrência ({correlation_id}): {exc}",
        ) from exc
    finally:
        if conn is not None:
            conn.close()