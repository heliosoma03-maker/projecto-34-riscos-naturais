import pytest
from fastapi.testclient import TestClient
from servico_integracoes.app import api as api_modulo
from servico_integracoes.app.api import app


@pytest.fixture
def client():
    return TestClient(app)


class _CursorConsultaEstadoFake:
    def __init__(self, estado_inicial="em_atendimento", outras_ativas=0, existe=True):
        self.estado_inicial = estado_inicial
        self.outras_ativas = outras_ativas
        self.existe = existe
        self._row = None
        self._rows = []
        self.queries_executadas = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        sql_upper = " ".join(sql.upper().split())
        self.queries_executadas.append((sql_upper, params))

        if "FROM ALERTAS A" in sql_upper:
            self._rows = [
                {
                    "id": 1,
                    "codigo": "ALT-202612070001",
                    "ocorrencia_id": None,
                    "zona_risco_id": 1,
                    "codigo_zona": "ZR-001",
                    "nome_zona": "Bacia Fluvial Norte",
                    "tipologia": "cheia",
                    "titulo": "Alerta de Cheia",
                    "mensagem": "Nível crítico atingido",
                    "severidade": "critico",
                    "estado": "ativo",
                    "emitido_por": 1,
                    "emitido_em": "2026-12-07 10:00:00",
                }
            ]
        elif "SELECT ID, ESTADO FROM OCORRENCIAS WHERE PROTOCOLO" in sql_upper:
            self._row = {"id": 5, "estado": self.estado_inicial} if self.existe else None
        elif "SELECT DISTINCT E.ID, E.CODIGO FROM OCORRENCIA_EQUIPAS" in sql_upper:
            self._rows = [{"id": 1, "codigo": "EQ-BM-01"}]
        elif "SELECT COUNT(*) AS TOTAL_ATIVAS" in sql_upper:
            self._row = {"total_ativas": self.outras_ativas}

    def fetchone(self):
        return self._row

    def fetchall(self):
        return self._rows


class _ConexaoConsultaEstadoFake:
    def __init__(self, cursor):
        self._cursor = cursor
        self.committed = False
        self.rolled_back = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def cursor(self, dictionary=False):
        return self._cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True


def test_listar_alertas_retorna_itens(client, monkeypatch):
    cursor = _CursorConsultaEstadoFake()
    conn = _ConexaoConsultaEstadoFake(cursor)
    monkeypatch.setattr(api_modulo, "get_conexao", lambda: conn)

    resp = client.get("/api/v1/integracoes/alertas?codigo_zona=ZR-001&severidade=critico")

    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["total"] == 1
    assert corpo["itens"][0]["codigo_zona"] == "ZR-001"


def test_encerrar_ocorrencia_liberta_equipa_disponivel(client, monkeypatch):
    cursor = _CursorConsultaEstadoFake(estado_inicial="em_atendimento", outras_ativas=0, existe=True)
    conn = _ConexaoConsultaEstadoFake(cursor)
    monkeypatch.setattr(api_modulo, "get_conexao", lambda: conn)

    resp = client.patch(
        "/api/v1/integracoes/ocorrencias/OCR-2026-0201/estado",
        headers={"X-Correlation-ID": "corr-encerrar-01"},
        json={
            "estado": "encerrada",
            "utilizador_id": 1,
            "observacoes": "Ocorrência concluída em teste.",
        },
    )

    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["estado"] == "encerrada"
    assert corpo["equipas_libertadas"] == ["EQ-BM-01"]
    assert conn.committed is True


def test_atualizar_estado_ocorrencia_inexistente_retorna_404(client, monkeypatch):
    cursor = _CursorConsultaEstadoFake(existe=False)
    conn = _ConexaoConsultaEstadoFake(cursor)
    monkeypatch.setattr(api_modulo, "get_conexao", lambda: conn)

    resp = client.patch(
        "/api/v1/integracoes/ocorrencias/OCR-INEXISTENTE/estado",
        json={"estado": "encerrada", "utilizador_id": 1},
    )

    assert resp.status_code == 404
    assert conn.rolled_back is True