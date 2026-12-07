import httpx
from fastapi.testclient import TestClient
from servico_integracoes.app import api as api_modulo
from servico_integracoes.app.api import app

client = TestClient(app)


class _RespostaHttpFake:
    def __init__(self, status_code: int = 200):
        self.status_code = status_code


class _CursorFake:
    def __init__(self):
        self.lastrowid = 10
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        sql_upper = sql.upper()
        if "FROM ZONAS_RISCO" in sql_upper:
            self._row = {
                "id": 1,
                "codigo": "ZR-001",
                "nome": "Bacia Fluvial Norte (Simulada)",
                "tipologia": "cheia",
                "nivel_vulnerabilidade": "alto",
                "ativa": 1,
            }
        elif "FROM INSTITUICOES_EMERGENCIA" in sql_upper:
            self._row = [
                {
                    "id": 1,
                    "nome": "Serviço de Proteção Civil Simulado",
                    "sigla": "PROCIV-SIM",
                    "webhook_url": "https://exemplo.local/hooks/prociv",
                }
            ]
        else:
            self.lastrowid += 1

    def fetchone(self):
        return self._row

    def fetchall(self):
        return self._row if isinstance(self._row, list) else []


class _ConexaoFake:
    def __init__(self):
        self.committed = False
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

    def cursor(self, dictionary=False):
        return _CursorFake()

    def commit(self):
        self.committed = True

    def rollback(self):
        pass

    def close(self):
        self.closed = True


def test_endpoint_telemetria_retorna_201_e_rastreia_correlation_id(monkeypatch):
    conexao_fake = _ConexaoFake()
    monkeypatch.setattr(api_modulo, "get_conexao", lambda: conexao_fake)
    monkeypatch.setattr(
        httpx,
        "post",
        lambda url, json=None, timeout=5.0: _RespostaHttpFake(200),
    )

    resposta = client.post(
        "/api/v1/integracoes/telemetria",
        headers={"X-Correlation-ID": "corr-teste-integracao-01"},
        json={
            "codigo_zona": "ZR-001",
            "tipologia": "cheia",
            "precipitacao_mm": 68.0,
            "temperatura_c": 24.0,
            "humidade_relativa": 86.0,
            "velocidade_vento_kmh": 20.0,
            "nivel_rio_m": 4.6,
            "fonte_servico": "ESTACAO-METEO-SIM-01",
        },
    )

    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["correlation_id"] == "corr-teste-integracao-01"
    assert dados["decisao"]["gerar_alerta"] is True
    assert conexao_fake.committed is True
    assert conexao_fake.closed is True