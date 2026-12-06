from datetime import datetime, timezone
from typing import Literal, Optional
from pydantic import BaseModel, Field

NivelRisco = Literal["baixo", "moderado", "alto", "critico"]
TipologiaRisco = Literal["cheia", "deslizamento", "incendio", "seca"]


class TelemetriaZona(BaseModel):
    codigo_zona: str
    tipologia: TipologiaRisco
    precipitacao_mm: float = Field(ge=0)
    temperatura_c: float
    humidade_relativa: float = Field(ge=0, le=100)
    velocidade_vento_kmh: float = Field(ge=0)
    nivel_rio_m: Optional[float] = Field(default=None, ge=0)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DecisaoAlerta(BaseModel):
    codigo_zona: str
    tipologia: TipologiaRisco
    nivel_risco: NivelRisco
    gerar_alerta: bool
    mensagem: str
    instituicoes_alvo: list[str]