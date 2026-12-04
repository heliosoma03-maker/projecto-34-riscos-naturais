# Arquitetura e Modelagem — Projecto 34

## 1. Visão Geral da Arquitetura
O **Projecto 34 — Plataforma Inteligente de Gestão e Prevenção de Riscos e Desastres Naturais** adota uma arquitetura modular e orientada à integração, separando a gestão transacional do domínio, a interoperabilidade com serviços externos/notificações e a interface de visualização/operação.

### Módulos / Serviços Funcionalmente Distintos
1. **Módulo / Serviço Núcleo (`servico-nucleo`):**
   - Gere autenticação, perfis/permissões (RBAC) e trilha de auditoria.
   - Gere **Zonas de Risco**, **Instituições de Emergência**, **Equipas de Emergência**, **Ocorrências**, **Alertas**, análises e relatórios de risco.
   - Expõe endpoints REST/JSON e persiste dados na base relacional estruturada.
2. **Módulo / Serviço de Integrações (`servico-integracoes`):**
   - **Serviço meteorológico:** ingestão periódica ou via *webhook*, normalização de variáveis e verificação de limiares de risco.
   - **Serviço de mapas:** fornecimento/formatação de coordenadas, camadas georreferenciadas (zonas, ocorrências, alertas e recursos) e apoio espacial.
   - **Sistema de notificações:** despacho multicanal (ex.: *email*, *webhook*, SMS/push simulado), validação de destinatários, tratamento de falhas/retentativas e registo de entrega.
   - **Base de dados de instituições de emergência:** consulta e resolução de entidades e contactos operacionais para coordenação e alerta.
3. **Camada de Apresentação (`frontend`):**
   - Interface web para registo e acompanhamento de ocorrências e alertas, visualização geográfica em mapa, consulta meteorológica, análise de ocorrências e emissão de relatórios.

### Comunicação e Troca de Dados
- **Síncrona (REST/JSON):** chamadas HTTP estruturadas entre módulos/serviços com validação de entrada, códigos de estado adequados (`200`, `201`, `400`, `404`, `409`, `422`, `502`/`503`), tratamento padronizado de erros e rastreamento por identificador de requisição.
- **Assíncrona (Mensageria / Eventos — opcional/recomendado):** desacoplamento do disparo de notificações e do processamento de eventos de alerta/medição para melhorar resiliência e resposta sob carga.

---

## 2. Modelagem de Processos e Sistemas (UML 2.x e BPMN 2.0)

### Processo Principal (BPMN 2.0) — Deteção, Alerta e Resposta
1. **Início:** registo de ocorrência operacional ou ingestão de leitura meteorológica acima do limiar definido.
2. **Validação e Classificação:** o sistema valida os dados recebidos, associa ou identifica a zona de risco e determina a severidade.
3. **Emissão de Alerta:** operador/coordenador valida e emite o alerta georreferenciado.
4. **Integração e Notificação:** o módulo de integração obtém instituições/equipas relevantes, dispara notificações pelos canais configurados e regista o estado de envio (com retentativas e tratamento de erro caso um canal falhe).
5. **Acompanhamento e Encerramento:** equipas são alocadas/acompanhadas, o histórico e a auditoria são registados e os dados alimentam análises e relatórios de risco.

### Diagramas UML 2.x a Incluir no Relatório Técnico
- **Diagrama de Casos de Uso:** atores (*Administrador*, *Operador/Analista*, *Coordenador de Emergência*, *Serviços Externos/Integrações*) e casos de uso principais.
- **Diagrama de Classes / Domínio:** entidades centrais (`Utilizador`, `ZonaRisco`, `InstituicaoEmergencia`, `EquipaEmergencia`, `Ocorrencia`, `Alerta`, `LeituraMeteorologica`, `NotificacaoEnvio`, `LogAuditoria`) e interfaces/adaptadores de integração.
- **Diagrama de Sequência:** fluxo detalhado entre `Frontend`, `ServicoNucleo`, `ServicoIntegracoes`, `BaseDados` e serviços externos na criação de ocorrência/alerta e disparo de notificações.
- **Diagrama de Componentes e Implantação:** visão dos módulos distintos, interfaces de comunicação, base de dados e ambiente de execução.

---

## 3. Segurança, Validação e Dados Fictícios
- Autenticação via *token* (ex.: JWT), palavras-passe com *hash* seguro e controlo de acesso por perfil.
- Validação rigorosa de *payloads* (tipos, limites de coordenadas/valores, estados permitidos) e respostas de erro consistentes.
- Uso exclusivo de **dados fictícios ou anonimizados** em ambientes de desenvolvimento, testes e demonstração.