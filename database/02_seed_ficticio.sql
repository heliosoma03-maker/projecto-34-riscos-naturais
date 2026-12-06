-- ============================================================================
-- Projecto 34 — Plataforma Inteligente de Gestão e Prevenção de Riscos
-- Script de Dados Fictícios para Testes e Demonstração (02_seed_ficticio.sql)
-- Compatível com MySQL 8.0+ (WampServer) e 01_schema.sql atualizado
-- ============================================================================

USE projecto34_riscos;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE logs_auditoria;
TRUNCATE TABLE notificacoes_envio;
TRUNCATE TABLE alertas;
TRUNCATE TABLE ocorrencia_equipas;
TRUNCATE TABLE ocorrencias;
TRUNCATE TABLE leituras_meteorologicas;
TRUNCATE TABLE equipas_emergencia;
TRUNCATE TABLE instituicoes_emergencia;
TRUNCATE TABLE zonas_risco;
TRUNCATE TABLE utilizadores;

SET FOREIGN_KEY_CHECKS = 1;

-- ----------------------------------------------------------------------------
-- 1. Utilizadores
-- ----------------------------------------------------------------------------
INSERT INTO utilizadores (id, nome, email, senha_hash, perfil, ativo) VALUES
(1, 'Administrador Sistema Demo', 'admin.demo@exemplo.local', 'hash_ficticio_admin_123', 'admin', 1),
(2, 'Operador Monitorizacao Demo', 'operador.demo@exemplo.local', 'hash_ficticio_oper_123', 'operador', 1),
(3, 'Coordenador Emergencia Demo', 'coordenador.demo@exemplo.local', 'hash_ficticio_coord_123', 'coordenador', 1),
(4, 'Analista Consulta Demo', 'consulta.demo@exemplo.local', 'hash_ficticio_cons_123', 'consulta', 1);

-- ----------------------------------------------------------------------------
-- 2. Zonas de Risco
-- ----------------------------------------------------------------------------
INSERT INTO zonas_risco (id, codigo, nome, tipologia, latitude, longitude, raio_km, nivel_vulnerabilidade, ativa) VALUES
(1, 'ZR-001', 'Bacia Fluvial Norte (Simulada)', 'cheia', -14.917700, 13.492500, 8.50, 'alto', 1),
(2, 'ZR-002', 'Encosta Sul de Pedra (Simulada)', 'deslizamento', -14.945000, 13.510000, 4.20, 'critico', 1),
(3, 'ZR-003', 'Corredor Florestal Leste (Simulada)', 'incendio', -14.901000, 13.560000, 12.00, 'alto', 1),
(4, 'ZR-004', 'Planície Agrícola Oeste (Simulada)', 'seca', -14.980000, 13.440000, 18.00, 'moderado', 1);

-- ----------------------------------------------------------------------------
-- 3. Instituições de Emergência
-- ----------------------------------------------------------------------------
INSERT INTO instituicoes_emergencia (id, nome, sigla, categoria, area_atuacao, contacto_email, contacto_telefone, webhook_url, ativa) VALUES
(1, 'Serviço de Proteção Civil Simulado', 'PROCIV-SIM', 'protecao_civil', 'Regional Norte e Sul', 'prociv.sim@exemplo.local', '+244-900-000-101', 'https://exemplo.local/hooks/prociv', 1),
(2, 'Corpo de Bombeiros Municipal Simulado', 'BOMBEIROS-SIM', 'bombeiros', 'Área Urbana e Florestal', 'bombeiros.sim@exemplo.local', '+244-900-000-102', 'https://exemplo.local/hooks/bombeiros', 1),
(3, 'Centro Operacional de Saúde Simulado', 'SAUDE-COE-SIM', 'saude', 'Resposta a Emergências', 'coe.saude.sim@exemplo.local', '+244-900-000-103', 'https://exemplo.local/hooks/saude-coe', 1),
(4, 'Administração Local de Risco Simulada', 'ADMIN-RISCO-SIM', 'autoridade_local', 'Coordenação Territorial', 'admin.risco.sim@exemplo.local', '+244-900-000-104', NULL, 1);

-- ----------------------------------------------------------------------------
-- 4. Equipas de Emergência
-- ----------------------------------------------------------------------------
INSERT INTO equipas_emergencia (id, instituicao_id, codigo, nome, especialidade, efetivo, estado_disponibilidade) VALUES
(1, 1, 'EQ-PC-01', 'Equipa de Resgate Aquático Alfa', 'Cheias e Evacuação', 6, 'disponivel'),
(2, 1, 'EQ-PC-02', 'Equipa de Avaliação Estrutural e Encostas', 'Deslizamentos e Vistorias', 5, 'em_despacho'),
(3, 2, 'EQ-BM-01', 'Brigada Florestal Bravo', 'Combate a Incêndios Florestais', 8, 'disponivel'),
(4, 3, 'EQ-SM-01', 'Unidade Móvel Pré-Hospitalar Charlie', 'Triagem e Apoio Médico', 4, 'disponivel');

-- ----------------------------------------------------------------------------
-- 5. Leituras Meteorológicas
-- ----------------------------------------------------------------------------
INSERT INTO leituras_meteorologicas (id, zona_risco_id, fonte_servico, temperatura_c, precipitacao_mm, humidade_pct, vento_kmh, nivel_risco_calculado, registada_em) VALUES
(1, 1, 'ESTACAO-METEO-SIM-01', 23.50, 74.20, 89.00, 22.00, 'critico', '2026-12-06 12:15:00'),
(2, 2, 'ESTACAO-METEO-SIM-02', 22.10, 46.50, 85.00, 15.00, 'alto', '2026-12-06 12:30:00'),
(3, 3, 'ESTACAO-METEO-SIM-03', 39.20, 0.00, 24.00, 34.50, 'critico', '2026-12-06 13:00:00'),
(4, 4, 'ESTACAO-METEO-SIM-04', 36.40, 0.00, 28.00, 14.00, 'moderado', '2026-12-06 13:10:00');

-- ----------------------------------------------------------------------------
-- 6. Ocorrências
-- ----------------------------------------------------------------------------
INSERT INTO ocorrencias (id, protocolo, zona_risco_id, tipologia, severidade, estado, titulo, descricao, latitude, longitude, registada_por, ocorrida_em) VALUES
(1, 'OCR-2026-0001', 1, 'cheia', 'critico', 'em_atendimento', 'Transbordo Parcial na Bacia Norte (Simulado)', 'Nível do rio acima do limiar crítico após chuva intensa contínua na bacia.', -14.918200, 13.493100, 2, '2026-12-06 12:20:00'),
(2, 'OCR-2026-0002', 3, 'incendio', 'critico', 'aberta', 'Foco de Incêndio no Corredor Leste (Simulado)', 'Foco ativo em vegetação seca com vento forte favorecendo propagação.', -14.902400, 13.561800, 2, '2026-12-06 13:05:00'),
(3, 'OCR-2026-0003', 2, 'deslizamento', 'alto', 'contida', 'Pequeno Escorregamento de Terra na Encosta Sul (Simulado)', 'Deslizamento parcial junto a via secundária, sem vítimas registadas.', -14.945600, 13.510800, 3, '2026-12-06 11:40:00');

-- ----------------------------------------------------------------------------
-- 7. Despacho de Equipas em Ocorrências
-- ----------------------------------------------------------------------------
INSERT INTO ocorrencia_equipas (id, ocorrencia_id, equipa_id, concluida_em, observacoes) VALUES
(1, 1, 1, NULL, 'Equipa em operação de monitorização e apoio à evacuação preventiva.'),
(2, 3, 2, '2026-12-06 12:50:00', 'Via sinalizada e avaliação geotécnica preliminar concluída.'),
(3, 2, 3, NULL, 'Acionamento prioritário para contenção de frente de fogo.');

-- ----------------------------------------------------------------------------
-- 8. Alertas
-- ----------------------------------------------------------------------------
INSERT INTO alertas (id, codigo, ocorrencia_id, zona_risco_id, titulo, mensagem, severidade, estado, emitido_por) VALUES
(1, 'ALT-2026-0001', 1, 1, 'Alerta Crítico de Cheia — ZR-001', 'Risco crítico de cheia na Bacia Fluvial Norte (Simulada). Evitar margens e vias ribeirinhas.', 'critico', 'ativo', 3),
(2, 'ALT-2026-0002', 2, 3, 'Alerta Crítico de Incêndio — ZR-003', 'Risco crítico de incêndio no Corredor Florestal Leste (Simulada) devido a calor e vento forte.', 'critico', 'ativo', 3),
(3, 'ALT-2026-0003', 3, 2, 'Alerta Alto de Deslizamento — ZR-002', 'Atenção redobrada em encostas da Zona ZR-002 após acumulação de chuva.', 'alto', 'atualizado', 2);

-- ----------------------------------------------------------------------------
-- 9. Notificações de Envio
-- ----------------------------------------------------------------------------
INSERT INTO notificacoes_envio (id, alerta_id, instituicao_id, canal, destino, estado_envio, tentativas, detalhe_resposta) VALUES
(1, 1, 1, 'webhook', 'https://exemplo.local/hooks/prociv', 'enviada', 1, 'HTTP 200 OK (simulado)'),
(2, 1, 2, 'webhook', 'https://exemplo.local/hooks/bombeiros', 'enviada', 1, 'HTTP 200 OK (simulado)'),
(3, 2, 2, 'webhook', 'https://exemplo.local/hooks/bombeiros', 'enviada', 2, 'HTTP 200 OK após 1 retentativa (simulado)'),
(4, 2, 3, 'webhook', 'https://exemplo.local/hooks/saude-coe', 'falhada', 3, 'Timeout de ligação simulado');

-- ----------------------------------------------------------------------------
-- 10. Logs de Auditoria
-- ----------------------------------------------------------------------------
INSERT INTO logs_auditoria (id, utilizador_id, acao, entidade, entidade_id, detalhes, correlation_id) VALUES
(1, 2, 'INGESTAO_TELEMETRIA', 'leituras_meteorologicas', '1', 'Leitura crítica registada para ZR-001', 'corr-p34-0001'),
(2, 3, 'EMISSAO_ALERTA', 'alertas', '1', 'Alerta crítico ALT-2026-0001 emitido para ZR-001', 'corr-p34-0001'),
(3, 2, 'REGISTO_OCORRENCIA', 'ocorrencias', '2', 'Ocorrência OCR-2026-0002 aberta na ZR-003', 'corr-p34-0002'),
(4, 3, 'DESPACHO_EQUIPA', 'ocorrencia_equipas', '3', 'Equipa EQ-BM-01 associada à ocorrência OCR-2026-0002', 'corr-p34-0002');

-- Ajusta os contadores AUTO_INCREMENT após inserções com IDs explícitos
ALTER TABLE utilizadores AUTO_INCREMENT = 5;
ALTER TABLE zonas_risco AUTO_INCREMENT = 5;
ALTER TABLE instituicoes_emergencia AUTO_INCREMENT = 5;
ALTER TABLE equipas_emergencia AUTO_INCREMENT = 5;
ALTER TABLE leituras_meteorologicas AUTO_INCREMENT = 5;
ALTER TABLE ocorrencias AUTO_INCREMENT = 4;
ALTER TABLE ocorrencia_equipas AUTO_INCREMENT = 4;
ALTER TABLE alertas AUTO_INCREMENT = 4;
ALTER TABLE notificacoes_envio AUTO_INCREMENT = 5;
ALTER TABLE logs_auditoria AUTO_INCREMENT = 5;