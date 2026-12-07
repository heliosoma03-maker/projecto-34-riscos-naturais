from typing import Literal, Optional
from uuid import uuid4

from fastapi import FastAPI, Header, HTTPException, Query, status
from pydantic import BaseModel, Field

from servico_nucleo.app.db import get_conexao
from servico_nucleo.app.modelos import TelemetriaZona
from servico_nucleo.app.ocorrencias_service import (
    NovaOcorrenciaIn,
    criar_ocorrencia_e_despachar,
)
from servico_nucleo.app.repositorio import registar_auditoria
from servico_integracoes.app.fluxo_telemetria import processar_telemetria_e_alertas

app = FastAPI(
    title="Projecto 34 — API de Integração",
    version="1.0.0",
)

EstadoOcorrenciaAtualizacao = Literal["em_atendimento", "contida", "encerrada"]


class AtualizarEstadoOcorrenciaIn(BaseModel):
    estado: EstadoOcorrenciaAtualizacao
    utilizador_id: int = Field(gt=0)
    observacoes: Optional[str] = Field(default=None, max_length=255)


def _resolver_correlation_id(x_correlation_id: Optional[str]) -> str:
    if x_correlation_id and x_correlation_id.strip():
        return x_correlation_id.strip()
    return f"corr-{uuid4().hex[:12]}"


@app.get("/health")
def healthcheck():
    return {"status": "ok", "servico": "projecto-34-integracoes"}


@app.post("/api/v1/integracoes/telemetria", status_code=status.HTTP_201_CREATED)
def ingerir_telemetria(
    payload: TelemetriaZona,
    x_correlation_id: Optional[str] = Header(default=None, alias="X-Correlation-ID"),
):
    correlation_id = _resolver_correlation_id(x_correlation_id)
    try:
        with get_conexao() as conn:
            return processar_telemetria_e_alertas(
                conn=conn,
                telemetria=payload,
                correlation_id=correlation_id,
            )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao processar telemetria: {exc}",
        ) from exc


@app.post("/api/v1/integracoes/ocorrencias", status_code=status.HTTP_201_CREATED)
def registar_ocorrencia(
    payload: NovaOcorrenciaIn,
    x_correlation_id: Optional[str] = Header(default=None, alias="X-Correlation-ID"),
):
    correlation_id = _resolver_correlation_id(x_correlation_id)
    try:
        with get_conexao() as conn:
            return criar_ocorrencia_e_despachar(
                conn=conn,
                dados=payload,
                correlation_id=correlation_id,
            )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao registar ocorrência: {exc}",
        ) from exc


@app.get("/api/v1/integracoes/alertas")
def listar_alertas(
    codigo_zona: Optional[str] = Query(default=None),
    severidade: Optional[str] = Query(default=None),
    estado: Optional[str] = Query(default=None),
    limite: int = Query(default=20, ge=1, le=100),
):
    sql = """
        SELECT
            a.id,
            a.codigo,
            a.ocorrencia_id,
            a.zona_risco_id,
            z.codigo AS codigo_zona,
            z.nome AS nome_zona,
            z.tipologia,
            a.titulo,
            a.mensagem,
            a.severidade,
            a.estado,
            a.emitido_por,
            a.emitido_em
        FROM alertas a
        LEFT JOIN zonas_risco z ON z.id = a.zona_risco_id
        WHERE 1=1
    """
    params = []

    if codigo_zona:
        sql += " AND z.codigo = %s"
        params.append(codigo_zona)

    if severidade:
        sql += " AND a.severidade = %s"
        params.append(severidade)

    if estado:
        sql += " AND a.estado = %s"
        params.append(estado)

    sql += " ORDER BY a.id DESC LIMIT %s"
    params.append(limite)

    try:
        with get_conexao() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, tuple(params))
                registos = cursor.fetchall()
        return {"total": len(registos), "itens": registos}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao consultar alertas: {exc}",
        ) from exc


@app.get("/api/v1/integracoes/ocorrencias")
def listar_ocorrencias(
    estado: Optional[str] = Query(default=None),
    severidade: Optional[str] = Query(default=None),
    limite: int = Query(default=20, ge=1, le=100),
):
    sql = """
        SELECT
            o.id,
            o.protocolo,
            o.zona_risco_id,
            z.codigo AS codigo_zona,
            o.tipologia,
            o.severidade,
            o.estado,
            o.titulo,
            o.latitude,
            o.longitude,
            o.ocorrida_em,
            o.criado_em,
            o.atualizado_em
        FROM ocorrencias o
        LEFT JOIN zonas_risco z ON z.id = o.zona_risco_id
        WHERE 1=1
    """
    params = []

    if estado:
        sql += " AND o.estado = %s"
        params.append(estado)

    if severidade:
        sql += " AND o.severidade = %s"
        params.append(severidade)

    sql += " ORDER BY o.id DESC LIMIT %s"
    params.append(limite)

    try:
        with get_conexao() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(sql, tuple(params))
                registos = cursor.fetchall()
        return {"total": len(registos), "itens": registos}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao consultar ocorrências: {exc}",
        ) from exc


@app.get("/api/v1/integracoes/ocorrencias/{protocolo}")
def obter_ocorrencia_por_protocolo(protocolo: str):
    try:
        with get_conexao() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """
                    SELECT
                        o.id,
                        o.protocolo,
                        o.zona_risco_id,
                        z.codigo AS codigo_zona,
                        z.nome AS nome_zona,
                        o.tipologia,
                        o.severidade,
                        o.estado,
                        o.titulo,
                        o.descricao,
                        o.latitude,
                        o.longitude,
                        o.registada_por,
                        o.ocorrida_em,
                        o.criado_em,
                        o.atualizado_em
                    FROM ocorrencias o
                    LEFT JOIN zonas_risco z ON z.id = o.zona_risco_id
                    WHERE o.protocolo = %s
                    """,
                    (protocolo,),
                )
                ocorrencia = cursor.fetchone()
                if not ocorrencia:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Ocorrência com protocolo '{protocolo}' não encontrada.",
                    )

                cursor.execute(
                    """
                    SELECT
                        oe.id AS despacho_id,
                        oe.equipa_id,
                        e.codigo AS codigo_equipa,
                        e.nome AS nome_equipa,
                        e.especialidade,
                        e.estado_disponibilidade,
                        oe.despachada_em,
                        oe.concluida_em,
                        oe.observacoes
                    FROM ocorrencia_equipas oe
                    INNER JOIN equipas_emergencia e ON e.id = oe.equipa_id
                    WHERE oe.ocorrencia_id = %s
                    ORDER BY oe.id ASC
                    """,
                    (ocorrencia["id"],),
                )
                equipas = cursor.fetchall()

        ocorrencia["equipas_associadas"] = equipas
        return ocorrencia
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao obter detalhe da ocorrência: {exc}",
        ) from exc


@app.patch("/api/v1/integracoes/ocorrencias/{protocolo}/estado")
def atualizar_estado_ocorrencia(
    protocolo: str,
    payload: AtualizarEstadoOcorrenciaIn,
    x_correlation_id: Optional[str] = Header(default=None, alias="X-Correlation-ID"),
):
    correlation_id = _resolver_correlation_id(x_correlation_id)
    try:
        with get_conexao() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT id, estado FROM ocorrencias WHERE protocolo = %s",
                    (protocolo,),
                )
                ocorrencia = cursor.fetchone()
                if not ocorrencia:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Ocorrência com protocolo '{protocolo}' não encontrada.",
                    )

                ocorrencia_id = ocorrencia["id"]
                cursor.execute(
                    "UPDATE ocorrencias SET estado = %s WHERE id = %s",
                    (payload.estado, ocorrencia_id),
                )

                equipas_libertadas = []
                if payload.estado == "encerrada":
                    cursor.execute(
                        """
                        UPDATE ocorrencia_equipas
                        SET concluida_em = COALESCE(concluida_em, CURRENT_TIMESTAMP),
                            observacoes = COALESCE(%s, observacoes)
                        WHERE ocorrencia_id = %s
                        """,
                        (payload.observacoes, ocorrencia_id),
                    )

                    cursor.execute(
                        """
                        SELECT DISTINCT e.id, e.codigo
                        FROM ocorrencia_equipas oe
                        INNER JOIN equipas_emergencia e ON e.id = oe.equipa_id
                        WHERE oe.ocorrencia_id = %s
                        """,
                        (ocorrencia_id,),
                    )
                    equipas = cursor.fetchall()

                    for equipa in equipas:
                        cursor.execute(
                            """
                            SELECT COUNT(*) AS total_ativas
                            FROM ocorrencia_equipas oe
                            INNER JOIN ocorrencias o ON o.id = oe.ocorrencia_id
                            WHERE oe.equipa_id = %s
                              AND oe.ocorrencia_id <> %s
                              AND o.estado <> 'encerrada'
                            """,
                            (equipa["id"], ocorrencia_id),
                        )
                        ativas = cursor.fetchone()["total_ativas"]
                        if ativas == 0:
                            cursor.execute(
                                """
                                UPDATE equipas_emergencia
                                SET estado_disponibilidade = 'disponivel'
                                WHERE id = %s
                                """,
                                (equipa["id"],),
                            )
                            equipas_libertadas.append(equipa["codigo"])

                detalhes_auditoria = (
                    f"Estado da ocorrência {protocolo} alterado para '{payload.estado}'"
                )
                if equipas_libertadas:
                    detalhes_auditoria += f"; equipas libertadas: {', '.join(equipas_libertadas)}"
                if payload.observacoes and payload.estado != "encerrada":
                    detalhes_auditoria += f" | obs: {payload.observacoes}"

                registar_auditoria(
                    cursor=cursor,
                    acao="ATUALIZACAO_OCORRENCIA",
                    entidade="ocorrencias",
                    entidade_id=str(ocorrencia_id),
                    detalhes=detalhes_auditoria,
                    correlation_id=correlation_id,
                    utilizador_id=payload.utilizador_id,
                )

            conn.commit()

        return {
            "correlation_id": correlation_id,
            "protocolo": protocolo,
            "ocorrencia_id": ocorrencia_id,
            "estado": payload.estado,
            "equipas_libertadas": equipas_libertadas,
        }
    except HTTPException:
        conn.rollback()
        raise
    except ValueError as exc:
        conn.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        conn.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao atualizar estado da ocorrência: {exc}",
        ) from exc