# Especificação da API REST — Projecto 34

**Serviço:** API de Integração e Gestão de Riscos Naturais (`servico_integracoes`)  
**Versão:** v1  
**Base URL (Ambiente Local):** `http://127.0.0.1:8000`  
**Swagger UI (Documentação Interativa):** `http://127.0.0.1:8000/docs`  
**Base de Dados Associada:** `projecto34_riscos` (MySQL 8.0+ / InnoDB no WampServer)

---

## 1. Convenções Gerais

* **Formato de Troca de Dados:** `application/json; charset=utf-8`
* **Rastreabilidade (`X-Correlation-ID`):** Cabeçalho HTTP opcional aceite nos endpoints `POST`. Quando não enviado pelo cliente, o servidor gera automaticamente um identificador no formato `corr-<hex>` e devolve-o na resposta JSON e na coluna `correlation_id` da tabela `logs_auditoria`.
* **Tipologias de Risco (`TipologiaRisco`):** `cheia`, `deslizamento`, `incendio`, `seca`, `outro`
* **Níveis de Risco / Severidade (`NivelRisco` / `SeveridadeRisco`):** `baixo`, `moderado`, `alto`, `critico`
* **Transações e Resiliência:**
  * Operações de escrita na base de dados executam com `commit` em caso de sucesso e `rollback` automático em caso de falha.
  * Entregas de *webhook* para instituições de emergência utilizam política de retentativas configurável (`max_tentativas = 3`, espera progressiva) e registam o resultado (`enviada` ou `falhada`) em `notificacoes_envio`.
  * Falhas de rede (`httpx.RequestError`) na chamada a *webhooks* são convertidas em estado de falha de entrega (`503`) para permitir o registo da tentativa sem abortar a persistência da leitura e do alerta.

---

## 2. Endpoints

### 2.1. Verificação de Estado (`GET /health`)

* **Método e Caminho:** `GET /health`
* **Descrição:** Verifica se o serviço FastAPI está em execução e pronto a receber pedidos.
* **Resposta de Sucesso (`200 OK`):**
```json
{
  "status": "ok",
  "servico": "projecto-34-integracoes"
}