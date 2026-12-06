from typing import Optional
from .modelos import TelemetriaZona, DecisaoAlerta


def obter_zona_por_codigo(cursor, codigo_zona: str) -> Optional[dict]:
    cursor.execute(
        """
        SELECT id, codigo, nome, tipologia, nivel_vulnerabilidade, ativa
        FROM zonas_risco
        WHERE codigo = %s AND ativa = 1
        """,
        (codigo_zona,),
    )
    return cursor.fetchone()


def obter_instituicoes_ativas_por_siglas(cursor, siglas: list[str]) -> list[dict]:
    if not siglas:
        return []
    placeholders = ", ".join(["%s"] * len(siglas))
    cursor.execute(
        f"""
        SELECT id, nome, sigla, webhook_url
        FROM instituicoes_emergencia
        WHERE sigla IN ({placeholders}) AND ativa = 1
        """,
        tuple(siglas),
    )
    return cursor.fetchall()


def registar_leitura_meteorologica(
    cursor,
    zona_id: Optional[int],
    fonte_servico: str,
    dados: TelemetriaZona,
    nivel_risco: str,
) -> int:
    cursor.execute(
        """
        INSERT INTO leituras_meteorologicas
            (zona_risco_id, fonte_servico, temperatura_c, precipitacao_mm, humidade_pct, vento_kmh, nivel_risco_calculado)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            zona_id,
            fonte_servico,
            dados.temperatura_c,
            dados.precipitacao_mm,
            dados.humidade_relativa,
            dados.velocidade_vento_kmh,
            nivel_risco,
        ),
    )
    return cursor.lastrowid


def registar_alerta(
    cursor,
    codigo_alerta: str,
    zona_id: Optional[int],
    decisao: DecisaoAlerta,
    emitido_por: int = 2,
) -> int:
    cursor.execute(
        """
        INSERT INTO alertas
            (codigo, ocorrencia_id, zona_risco_id, titulo, mensagem, severidade, estado, emitido_por)
        VALUES (%s, NULL, %s, %s, %s, %s, 'ativo', %s)
        """,
        (
            codigo_alerta,
            zona_id,
            f"Alerta {decisao.nivel_risco.capitalize()} — {decisao.codigo_zona}",
            decisao.mensagem,
            decisao.nivel_risco,
            emitido_por,
        ),
    )
    return cursor.lastrowid


def registar_notificacao(
    cursor,
    alerta_id: int,
    instituicao_id: Optional[int],
    canal: str,
    destino: str,
    estado_envio: str,
    tentativas: int,
    detalhe_resposta: str,
) -> int:
    cursor.execute(
        """
        INSERT INTO notificacoes_envio
            (alerta_id, instituicao_id, canal, destino, estado_envio, tentativas, detalhe_resposta)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            alerta_id,
            instituicao_id,
            canal,
            destino,
            estado_envio,
            tentativas,
            detalhe_resposta[:255],
        ),
    )
    return cursor.lastrowid


def registar_auditoria(
    cursor,
    acao: str,
    entidade: str,
    entidade_id: str,
    detalhes: str,
    correlation_id: str,
    utilizador_id: Optional[int] = 2,
) -> None:
    cursor.execute(
        """
        INSERT INTO logs_auditoria
            (utilizador_id, acao, entidade, entidade_id, detalhes, correlation_id)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            utilizador_id,
            acao,
            entidade,
            str(entidade_id),
            detalhes[:255],
            correlation_id,
        ),
    )