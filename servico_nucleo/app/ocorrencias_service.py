from datetime import datetime, timezone
from typing import Literal, Optional
import mysql.connector
from pydantic import BaseModel, Field

from .repositorio import registar_auditoria

SeveridadeRisco = Literal["baixo", "moderado", "alto", "critico"]
TipologiaRisco = Literal["cheia", "seca", "incendio", "deslizamento", "outro"]


class NovaOcorrenciaIn(BaseModel):
    protocolo: str = Field(min_length=4, max_length=40)
    codigo_zona: Optional[str] = None
    tipologia: TipologiaRisco
    severidade: SeveridadeRisco
    titulo: str = Field(min_length=3, max_length=160)
    descricao: str = Field(min_length=5)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    registada_por: int = Field(gt=0)
    codigo_equipa_despacho: Optional[str] = None
    observacoes_despacho: Optional[str] = None
    ocorrida_em: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


def criar_ocorrencia_e_despachar(conn, dados: NovaOcorrenciaIn, correlation_id: str) -> dict:
    try:
        with conn.cursor(dictionary=True) as cursor:
            zona_id = None
            if dados.codigo_zona:
                cursor.execute(
                    "SELECT id FROM zonas_risco WHERE codigo = %s AND ativa = 1",
                    (dados.codigo_zona,),
                )
                zona = cursor.fetchone()
                if not zona:
                    raise ValueError(f"Zona de risco '{dados.codigo_zona}' não encontrada ou inativa.")
                zona_id = zona["id"]

            cursor.execute(
                """
                INSERT INTO ocorrencias
                    (protocolo, zona_risco_id, tipologia, severidade, estado,
                     titulo, descricao, latitude, longitude, registada_por, ocorrida_em)
                VALUES (%s, %s, %s, %s, 'aberta', %s, %s, %s, %s, %s, %s)
                """,
                (
                    dados.protocolo,
                    zona_id,
                    dados.tipologia,
                    dados.severidade,
                    dados.titulo,
                    dados.descricao,
                    dados.latitude,
                    dados.longitude,
                    dados.registada_por,
                    dados.ocorrida_em.strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            ocorrencia_id = cursor.lastrowid

            registar_auditoria(
                cursor=cursor,
                acao="REGISTO_OCORRENCIA",
                entidade="ocorrencias",
                entidade_id=str(ocorrencia_id),
                detalhes=f"Ocorrência {dados.protocolo} ({dados.severidade}) registada",
                correlation_id=correlation_id,
                utilizador_id=dados.registada_por,
            )

            equipa_despachada = None
            if dados.codigo_equipa_despacho:
                cursor.execute(
                    """
                    SELECT id, codigo, nome, estado_disponibilidade
                    FROM equipas_emergencia
                    WHERE codigo = %s
                    """,
                    (dados.codigo_equipa_despacho,),
                )
                equipa = cursor.fetchone()
                if not equipa:
                    raise ValueError(f"Equipa '{dados.codigo_equipa_despacho}' não encontrada.")
                if equipa["estado_disponibilidade"] != "disponivel":
                    raise ValueError(
                        f"Equipa '{dados.codigo_equipa_despacho}' não está disponível "
                        f"(estado atual: {equipa['estado_disponibilidade']})."
                    )

                cursor.execute(
                    """
                    INSERT INTO ocorrencia_equipas (ocorrencia_id, equipa_id, observacoes)
                    VALUES (%s, %s, %s)
                    """,
                    (ocorrencia_id, equipa["id"], dados.observacoes_despacho),
                )
                cursor.execute(
                    """
                    UPDATE equipas_emergencia
                    SET estado_disponibilidade = 'em_despacho'
                    WHERE id = %s
                    """,
                    (equipa["id"],),
                )
                cursor.execute(
                    "UPDATE ocorrencias SET estado = 'em_atendimento' WHERE id = %s",
                    (ocorrencia_id,),
                )

                registar_auditoria(
                    cursor=cursor,
                    acao="DESPACHO_EQUIPA",
                    entidade="ocorrencia_equipas",
                    entidade_id=str(ocorrencia_id),
                    detalhes=f"Equipa {equipa['codigo']} despachada para {dados.protocolo}",
                    correlation_id=correlation_id,
                    utilizador_id=dados.registada_por,
                )
                equipa_despachada = equipa["codigo"]

        conn.commit()
        return {
            "correlation_id": correlation_id,
            "ocorrencia_id": ocorrencia_id,
            "protocolo": dados.protocolo,
            "equipa_despachada": equipa_despachada,
        }
    except mysql.connector.IntegrityError as exc:
        conn.rollback()
        if getattr(exc, "errno", None) == 1062:
            raise ValueError(f"O protocolo '{dados.protocolo}' já existe na base de dados.") from exc
        raise ValueError(f"Violação de integridade ao registar ocorrência: {exc}") from exc
    except Exception:
        conn.rollback()
        raise