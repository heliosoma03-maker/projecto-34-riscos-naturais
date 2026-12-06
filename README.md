### 2. Conteúdo completo para `README.md`

```markdown
# Projecto 34 — Plataforma Inteligente de Gestão e Prevenção de Riscos e Desastres Naturais

Plataforma modular de integração de sistemas voltada para a ingestão de telemetria meteorológica, avaliação automática de riscos naturais (cheias, deslizamentos, incêndios e secas), emissão de alertas, despacho de equipas de emergência e registo de auditoria com rastreabilidade via `X-Correlation-ID`.

---

## Arquitetura e Organização do Repositório

```text
projecto-34-riscos-naturais/
├── database/
│   ├── 01_schema.sql              # Esquema relacional MySQL/InnoDB (base projecto34_riscos)
│   └── 02_seed_ficticio.sql       # Dados iniciais fictícios para testes e demonstração
├── docs/
│   ├── api-especificacao.md       # Especificação detalhada dos endpoints REST
│   ├── arquitetura-e-uml.md       # Arquitetura do sistema e diagramas
│   └── requisitos.md              # Requisitos funcionais e não funcionais
├── frontend/                      # Camada de apresentação / interface (em evolução)
├── servico_nucleo/
│   └── app/
│       ├── db.py                  # Pool de ligações MySQL carregando variáveis do .env
│       ├── modelos.py             # Modelos Pydantic (TelemetriaZona, DecisaoAlerta)
│       ├── motor_risco.py         # Motor de avaliação de limiares por tipologia e risco
│       ├── ocorrencias_service.py # Registo transacional de ocorrências e despacho de equipas
│       └── repositorio.py         # Consultas, inserções e logs de auditoria no MySQL
├── servico_integracoes/
│   └── app/
│       ├── api.py                 # Endpoints FastAPI (/health, /telemetria, /ocorrencias)
│       ├── despachante.py         # Envio HTTP de webhooks com retentativas
│       └── fluxo_telemetria.py    # Orquestração da telemetria, alertas, webhooks e BD
├── tests/
│   ├── funcionais/                # Testes funcionais
│   ├── integracao/                # Testes dos endpoints REST e fluxos integrados
│   └── unitarios/                 # Testes unitários do motor de risco e despachante
├── .env.example                   # Exemplo de variáveis de ambiente
├── .gitignore                     # Regras de ignorados do Git
├── pytest.ini                     # Configuração do pytest (pythonpath e testpaths)
└── README.md