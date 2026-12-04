-- ============================================================================
-- Projecto 34 — Plataforma Inteligente de Gestão e Prevenção de Riscos
-- Dados Fictícios / Anonimizados de Demonstração (02_seed_ficticio.sql)
-- ============================================================================

INSERT INTO utilizadores (id, nome, email, senha_hash, perfil, ativo) VALUES
(1, 'Utilizador Admin Demo', 'admin.demo@exemplo.local', 'hash_ficticio_admin_123', 'admin', TRUE),
(2, 'Operador Riscos Demo', 'operador.demo@exemplo.local', 'hash_ficticio_op_123', 'operador', TRUE),
(3, 'Coordenador Emergencia Demo', 'coordenador.demo@exemplo.local', 'hash_ficticio_coord_123', 'coordenador', TRUE);

INSERT INTO zonas_risco (id, codigo, nome, tipologia, latitude, longitude, raio_km, nivel_vulnerabilidade, ativa) VALUES
(1, 'ZR-001', 'Bacia Fluvial Norte (Simulada)', 'cheia', -14.917700, 13.492500, 8.50, 'alto', TRUE),
(2, 'ZR-002', 'Encosta Sul de Pedra (Simulada)', 'deslizamento', -14.945000, 13.510000, 4.20, 'critico', TRUE),
(3, 'ZR-003', 'Corredor Florestal Leste (Simulada)', 'incendio', -14.901000, 13.560000, 12.00, 'alto', TRUE),
(4, 'ZR-004', 'Planície Agrícola Oeste (Simulada)', 'seca', -14.980000, 13.440000, 18.00, 'moderado', TRUE);

INSERT INTO instituicoes_emergencia (id, nome, sigla, categoria, area_atuacao, contacto_email, contacto_telefone, webhook_url, ativa) VALUES
(1, 'Serviço de Proteção Civil Simulado', 'PROCIV-SIM', 'protecao_civil', 'Regional Norte e Sul', 'prociv.sim@exemplo.local', '+244-900-000-101', 'https://exemplo.local/hooks/prociv', TRUE),
(2, 'Corpo de Bombeiros Municipal Simulado', 'BOMBEIROS-SIM', 'bombeiros', 'Área Urbana e Florestal', 'bombeiros.sim@exemplo.local', '+244-900-000-102', 'https://exemplo.local/hooks/bombeiros', TRUE),
(3, 'Centro Operacional de Saúde Simulado', 'SAUDE-COE-SIM', 'saude', 'Resposta a Emergências', 'coe.saude.sim@exemplo.local', '+244-900-000-103', NULL, TRUE);

INSERT INTO equipas_emergencia (id, instituicao_id, codigo, nome, especialidade, efetivo, estado_disponibilidade) VALUES
(1, 1, 'EQ-PC-01', 'Equipa Alfa Resgate', 'Busca e Salvamento em Cheias', 6, 'disponivel'),
(2, 2, 'EQ-BM-01', 'Equipa Bravo Combate', 'Incêndios Florestais e Urbanos', 8, 'disponivel'),
(3, 1, 'EQ-PC-02', 'Equipa Charlie Avaliação', 'Vistoria Estrutural e Encostas', 4, 'em_despacho');

INSERT INTO ocorrencias (id, protocolo, zona_risco_id, tipologia, severidade, estado, titulo, descricao, latitude, longitude, registada_por, ocorrida_em) VALUES
(1, 'OC-2026-0001', 1, 'cheia', 'alta', 'em_atendimento', 'Transbordo em trecho ribeirinho simulado', 'Elevação rápida do nível da água com alagamento parcial de via vicinal fictícia.', -14.918200, 13.493100, 2, '2026-12-04 08:15:00'),
(2, 'OC-2026-0002', 3, 'incendio', 'critica', 'aberta', 'Foco de incêndio em vegetação seca simulado', 'Deteção de foco ativo próximo à borda da área florestal em cenário de teste.', -14.902500, 13.562000, 2, '2026-12-04 09:05:00');

INSERT INTO alertas (id, codigo, ocorrencia_id, zona_risco_id, titulo, mensagem, severidade, estado, emitido_por) VALUES
(1, 'AL-2026-0001', 1, 1, 'Alerta de Cheia — Bacia Fluvial Norte', 'Evitar travessia em zonas ribeirinhas assinaladas e manter equipas em prontidão.', 'alta', 'ativo', 3),
(2, 'AL-2026-0002', 2, 3, 'Alerta Crítico de Incêndio — Corredor Leste', 'Acionamento de prevenção reforçada e restrição de acesso na zona afetada.', 'critica', 'ativo', 3);

INSERT INTO leituras_meteorologicas (id, zona_risco_id, fonte_servico, temperatura_c, precipitacao_mm, humidade_pct, vento_kmh, nivel_risco_calculado) VALUES
(1, 1, 'API-METEO-DEMO', 23.40, 68.50, 91.00, 28.00, 'alto'),
(2, 3, 'API-METEO-DEMO', 36.20, 0.00, 24.00, 34.50, 'critico');

INSERT INTO notificacoes_envio (id, alerta_id, instituicao_id, canal, destino, estado_envio, tentativas, detalhe_resposta) VALUES
(1, 1, 1, 'webhook', 'https://exemplo.local/hooks/prociv', 'enviada', 1, 'HTTP 200 OK (simulado)'),
(2, 2, 2, 'email', 'bombeiros.sim@exemplo.local', 'falhada', 2, 'Timeout na ligação externa simulada');

INSERT INTO logs_auditoria (id, utilizador_id, acao, entidade, entidade_id, detalhes, correlation_id) VALUES
(1, 3, 'EMITIR_ALERTA', 'alertas', '1', 'Emissão inicial do alerta AL-2026-0001 em ambiente de demonstração', 'corr-demo-0001'),
(2, 3, 'EMITIR_ALERTA', 'alertas', '2', 'Emissão inicial do alerta AL-2026-0002 em ambiente de demonstração', 'corr-demo-0002');