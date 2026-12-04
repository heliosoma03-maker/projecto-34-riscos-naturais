-- ============================================================================
-- Projecto 34 — Plataforma Inteligente de Gestão e Prevenção de Riscos
-- Script de Criação da Base de Dados (01_schema.sql)
-- ============================================================================

CREATE TABLE utilizadores (
    id INT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    perfil VARCHAR(30) NOT NULL CHECK (perfil IN ('admin', 'operador', 'coordenador', 'consulta')),
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE zonas_risco (
    id INT PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nome VARCHAR(150) NOT NULL,
    tipologia VARCHAR(40) NOT NULL CHECK (tipologia IN ('cheia', 'seca', 'incendio', 'deslizamento', 'outro')),
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    raio_km DECIMAL(6, 2) NOT NULL DEFAULT 5.00,
    nivel_vulnerabilidade VARCHAR(20) NOT NULL CHECK (nivel_vulnerabilidade IN ('baixo', 'moderado', 'alto', 'critico')),
    ativa BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE instituicoes_emergencia (
    id INT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    sigla VARCHAR(30) NOT NULL,
    categoria VARCHAR(40) NOT NULL CHECK (categoria IN ('protecao_civil', 'bombeiros', 'saude', 'autoridade_local', 'outro')),
    area_atuacao VARCHAR(120) NOT NULL,
    contacto_email VARCHAR(150),
    contacto_telefone VARCHAR(40),
    webhook_url VARCHAR(255),
    ativa BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE equipas_emergencia (
    id INT PRIMARY KEY,
    instituicao_id INT NOT NULL,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nome VARCHAR(120) NOT NULL,
    especialidade VARCHAR(80) NOT NULL,
    efetivo INT NOT NULL DEFAULT 4,
    estado_disponibilidade VARCHAR(30) NOT NULL CHECK (estado_disponibilidade IN ('disponivel', 'em_despacho', 'indisponivel')),
    CONSTRAINT fk_equipa_instituicao FOREIGN KEY (instituicao_id) REFERENCES instituicoes_emergencia(id)
);

CREATE TABLE ocorrencias (
    id INT PRIMARY KEY,
    protocolo VARCHAR(40) NOT NULL UNIQUE,
    zona_risco_id INT,
    tipologia VARCHAR(40) NOT NULL CHECK (tipologia IN ('cheia', 'seca', 'incendio', 'deslizamento', 'outro')),
    severidade VARCHAR(20) NOT NULL CHECK (severidade IN ('baixa', 'moderada', 'alta', 'critica')),
    estado VARCHAR(30) NOT NULL CHECK (estado IN ('aberta', 'em_atendimento', 'contida', 'encerrada')),
    titulo VARCHAR(160) NOT NULL,
    descricao TEXT NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    registada_por INT NOT NULL,
    ocorrida_em TIMESTAMP NOT NULL,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_ocorrencia_zona FOREIGN KEY (zona_risco_id) REFERENCES zonas_risco(id),
    CONSTRAINT fk_ocorrencia_utilizador FOREIGN KEY (registada_por) REFERENCES utilizadores(id)
);

CREATE TABLE alertas (
    id INT PRIMARY KEY,
    codigo VARCHAR(40) NOT NULL UNIQUE,
    ocorrencia_id INT,
    zona_risco_id INT,
    titulo VARCHAR(160) NOT NULL,
    mensagem TEXT NOT NULL,
    severidade VARCHAR(20) NOT NULL CHECK (severidade IN ('baixa', 'moderada', 'alta', 'critica')),
    estado VARCHAR(20) NOT NULL CHECK (estado IN ('rascunho', 'ativo', 'atualizado', 'encerrado')),
    emitido_por INT NOT NULL,
    emitido_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alerta_ocorrencia FOREIGN KEY (ocorrencia_id) REFERENCES ocorrencias(id),
    CONSTRAINT fk_alerta_zona FOREIGN KEY (zona_risco_id) REFERENCES zonas_risco(id),
    CONSTRAINT fk_alerta_utilizador FOREIGN KEY (emitido_por) REFERENCES utilizadores(id)
);

CREATE TABLE leituras_meteorologicas (
    id INT PRIMARY KEY,
    zona_risco_id INT,
    fonte_servico VARCHAR(100) NOT NULL,
    temperatura_c DECIMAL(5, 2),
    precipitacao_mm DECIMAL(6, 2),
    humidade_pct DECIMAL(5, 2),
    vento_kmh DECIMAL(6, 2),
    nivel_risco_calculado VARCHAR(20) NOT NULL CHECK (nivel_risco_calculado IN ('baixo', 'moderado', 'alto', 'critico')),
    registada_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_leitura_zona FOREIGN KEY (zona_risco_id) REFERENCES zonas_risco(id)
);

CREATE TABLE notificacoes_envio (
    id INT PRIMARY KEY,
    alerta_id INT NOT NULL,
    instituicao_id INT,
    canal VARCHAR(30) NOT NULL CHECK (canal IN ('email', 'webhook', 'sms_simulado', 'push_simulado')),
    destino VARCHAR(180) NOT NULL,
    estado_envio VARCHAR(20) NOT NULL CHECK (estado_envio IN ('pendente', 'enviada', 'falhada')),
    tentativas INT NOT NULL DEFAULT 1,
    detalhe_resposta VARCHAR(255),
    enviada_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_notificacao_alerta FOREIGN KEY (alerta_id) REFERENCES alertas(id),
    CONSTRAINT fk_notificacao_instituicao FOREIGN KEY (instituicao_id) REFERENCES instituicoes_emergencia(id)
);

CREATE TABLE logs_auditoria (
    id INT PRIMARY KEY,
    utilizador_id INT,
    acao VARCHAR(80) NOT NULL,
    entidade VARCHAR(60) NOT NULL,
    entidade_id VARCHAR(60),
    detalhes VARCHAR(255),
    correlation_id VARCHAR(80),
    registado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_auditoria_utilizador FOREIGN KEY (utilizador_id) REFERENCES utilizadores(id)
);