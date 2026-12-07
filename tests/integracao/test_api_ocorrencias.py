import pytest
from fastapi.testclient import TestClient
from servico_integracoes.app import api as api_modulo
from servico_integracoes.app.api import app


@pytest.fixture
def client():
    return TestClient(app)


class _CursorOcorrenciaFake:
    def __init__(self):
        self.lastrowid = 20
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        sql_upper = sql.upper()
        if "FROM ZONAS_RISCO" in sql_upper:
            self._row = {"id": 1}
        elif "FROM EQUIPAS_EMERGENCIA" in sql_upper:
            self._row = {
                "id": 1,
                "codigo": "EQ-PC-01",
                "nome": "Equipa de Resgate Aquático Alfa",
                "estado_disponibilidade": "disponivel",
            }
        else:
            self.lastrowid += 1

    def fetchone(self):
        return self._row


class _ConexaoOcorrenciaFake:
    def __init__(self):
        self.committed = False
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

    def cursor(self, dictionary=False):
        return _CursorOcorrenciaFake()

    def commit(self):
        self.committed = True

    def rollback(self):
        pass

    def close(self):
        self.closed = True


def test_endpoint_ocorrencias_cria_e_despacha_equipa(client, monkeypatch):
    conexao_fake = _ConexaoOcorrenciaFake()
    monkeypatch.setattr(api_modulo, "get_conexao", lambda: conexao_fake)

    resposta = client.post(
        "/api/v1/integracoes/ocorrencias",
        headers={"X-Correlation-ID": "corr-ocorrencia-01"},
        json={
            "protocolo": "OCR-2026-0099",
            "codigo_zona": "ZR-001",
            "tipologia": "cheia",
            "severidade": "critico",
            "titulo": "Transbordo Localizado na ZR-001",
            "descricao": "Cota fluvial a subir rapidamente após chuva intensa.",
            "latitude": -14.918000,
            "longitude": 13.492800,
            "registada_por": 2,
            "codigo_equipa_despacho": "EQ-PC-01",
            "observacoes_despacho": "Despacho imediato para monitorização.",
        },
    )

    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["correlation_id"] == "corr-ocorrencia-01"
    assert corpo["protocolo"] == "OCR-2026-0099"
    assert corpo["equipa_despachada"] == "EQ-PC-01"
    assert conexao_fake.committed is True
    assert conexao_fake.closed is True