import time
from typing import Callable


class FalhaEntregaWebhook(Exception):
    pass


def enviar_webhook_com_retentativa(
    url_destino: str,
    payload: dict,
    post_fn: Callable[[str, dict], int],
    max_tentativas: int = 3,
    espera_base_seg: float = 0.5,
) -> dict:
    ultimo_codigo = None

    for tentativa in range(1, max_tentativas + 1):
        codigo_http = post_fn(url_destino, payload)
        ultimo_codigo = codigo_http

        if 200 <= codigo_http < 300:
            return {
                "url": url_destino,
                "entregue": True,
                "tentativas": tentativa,
                "status_http": codigo_http,
            }

        if tentativa < max_tentativas:
            time.sleep(espera_base_seg * tentativa)

    raise FalhaEntregaWebhook(
        f"Falha ao entregar alerta em {url_destino} após {max_tentativas} tentativas (último HTTP {ultimo_codigo})"
    )