CREATE DATABASE IF NOT EXISTS projecto34_riscos
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE projecto34_riscos;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE TABLE utilizadores (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    perfil VARCHAR(30) NOT NULL,
    ativo TINYINT(1) NOT NULL DEFAULT 1,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_utilizadores_perfil CHECK (perfil IN ('admin', 'operador', 'coordenador', 'consulta'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE zonas_risco (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nome VARCHAR(150) NOT NULL,
    tipologia VARCHAR(40) NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    raio_km DECIMAL(6, 2) NOT NULL DEFAULT 5.00,
    nivel_vulnerabilidade VARCHAR(20) NOT NULL,
    ativa TINYINT(1) NOT NULL DEFAULT 1,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_zonas_tipologia CHECK (tipologia IN ('cheia', 'seca', 'incendio', 'deslizamento', 'outro')),
    CONSTRAINT chk_zonas_vulnerabilidade CHECK (nivel_vulnerabilidade IN ('baixo', 'moderado', 'alto', 'critico'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE instituicoes_emergencia (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    sigla VARCHAR(30) NOT NULL UNIQUE,
    categoria VARCHAR(40) NOT NULL,
    area_atuacao VARCHAR(120) NOT NULL,
    contacto_email VARCHAR(150) NULL,
    contacto_telefone VARCHAR(40) NULL,
    webhook_url VARCHAR(255) NULL,
    ativa TINYINT(1) NOT NULL DEFAULT 1,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_instituicoes_categoria CHECK (categoria IN ('protecao_civil', 'bombeiros', 'saude', 'autoridade_local', 'outro'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE equipas_emergencia (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    instituicao_id INT UNSIGNED NOT NULL,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nome VARCHAR(120) NOT NULL,
    especialidade VARCHAR(80) NOT NULL,
    efetivo INT UNSIGNED NOT NULL DEFAULT 4,
    estado_disponibilidade VARCHAR(30) NOT NULL DEFAULT 'disponivel',
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_equipas_estado CHECK (estado_disponibilidade IN ('disponivel', 'em_despacho', 'indisponivel')),
    CONSTRAINT fk_equipa_instituicao FOREIGN KEY (instituicao_id) REFERENCES instituicoes_emergencia(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ocorrencias (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    protocolo VARCHAR(40) NOT NULL UNIQUE,
    zona_risco_id INT UNSIGNED NULL,
    tipologia VARCHAR(40) NOT NULL,
    severidade VARCHAR(20) NOT NULL,
    estado VARCHAR(30) NOT NULL DEFAULT 'aberta',
    titulo VARCHAR(160) NOT NULL,
    descricao TEXT NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    registada_por INT UNSIGNED NOT NULL,
    ocorrida_em DATETIME NOT NULL,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_ocorrencias_tipologia CHECK (tipologia IN ('cheia', 'seca', 'incendio', 'deslizamento', 'outro')),
    CONSTRAINT chk_ocorrencias_severidade CHECK (severidade IN ('baixo', 'moderado', 'alto', 'critico')),
    CONSTRAINT chk_ocorrencias_estado CHECK (estado IN ('aberta', 'em_atendimento', 'contida', 'encerrada')),
    CONSTRAINT fk_ocorrencia_zona FOREIGN KEY (zona_risco_id) REFERENCES zonas_risco(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_ocorrencia_utilizador FOREIGN KEY (registada_por) REFERENCES utilizadores(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_ocorrencias_estado (estado),
    INDEX idx_ocorrencias_zona (zona_risco_id),
    INDEX idx_ocorrencias_ocorrida_em (ocorrida_em)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ocorrencia_equipas (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ocorrencia_id INT UNSIGNED NOT NULL,
    equipa_id INT UNSIGNED NOT NULL,
    despachada_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    concluida_em DATETIME NULL,
    observacoes VARCHAR(255) NULL,
    UNIQUE KEY uq_ocorrencia_equipa (ocorrencia_id, equipa_id),
    CONSTRAINT fk_oe_ocorrencia FOREIGN KEY (ocorrencia_id) REFERENCES ocorrencias(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_oe_equipa FOREIGN KEY (equipa_id) REFERENCES equipas_emergencia(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE alertas (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(40) NOT NULL UNIQUE,
    ocorrencia_id INT UNSIGNED NULL,
    zona_risco_id INT UNSIGNED NULL,
    titulo VARCHAR(160) NOT NULL,
    mensagem TEXT NOT NULL,
    severidade VARCHAR(20) NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'ativo',
    emitido_por INT UNSIGNED NOT NULL,
    emitido_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_alertas_severidade CHECK (severidade IN ('baixo', 'moderado', 'alto', 'critico')),
    CONSTRAINT chk_alertas_estado CHECK (estado IN ('rascunho', 'ativo', 'atualizado', 'encerrado')),
    CONSTRAINT fk_alerta_ocorrencia FOREIGN KEY (ocorrencia_id) REFERENCES ocorrencias(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_alerta_zona FOREIGN KEY (zona_risco_id) REFERENCES zonas_risco(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_alerta_utilizador FOREIGN KEY (emitido_por) REFERENCES utilizadores(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_alertas_estado (estado),
    INDEX idx_alertas_zona (zona_risco_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE leituras_meteorologicas (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    zona_risco_id INT UNSIGNED NULL,
    fonte_servico VARCHAR(100) NOT NULL,
    temperatura_c DECIMAL(5, 2) NULL,
    precipitacao_mm DECIMAL(6, 2) NULL,
    humidade_pct DECIMAL(5, 2) NULL,
    vento_kmh DECIMAL(6, 2) NULL,
    nivel_risco_calculado VARCHAR(20) NOT NULL,
    registada_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_leituras_risco CHECK (nivel_risco_calculado IN ('baixo', 'moderado', 'alto', 'critico')),
    CONSTRAINT fk_leitura_zona FOREIGN KEY (zona_risco_id) REFERENCES zonas_risco(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    INDEX idx_leituras_zona_data (zona_risco_id, registada_em)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE notificacoes_envio (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    alerta_id INT UNSIGNED NOT NULL,
    instituicao_id INT UNSIGNED NULL,
    canal VARCHAR(30) NOT NULL,
    destino VARCHAR(180) NOT NULL,
    estado_envio VARCHAR(20) NOT NULL DEFAULT 'pendente',
    tentativas INT UNSIGNED NOT NULL DEFAULT 1,
    detalhe_resposta VARCHAR(255) NULL,
    enviada_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_notificacoes_canal CHECK (canal IN ('email', 'webhook', 'sms_simulado', 'push_simulado')),
    CONSTRAINT chk_notificacoes_estado CHECK (estado_envio IN ('pendente', 'enviada', 'falhada')),
    CONSTRAINT fk_notificacao_alerta FOREIGN KEY (alerta_id) REFERENCES alertas(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_notificacao_instituicao FOREIGN KEY (instituicao_id) REFERENCES instituicoes_emergencia(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    INDEX idx_notificacoes_estado (estado_envio)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE logs_auditoria (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    utilizador_id INT UNSIGNED NULL,
    acao VARCHAR(80) NOT NULL,
    entidade VARCHAR(60) NOT NULL,
    entidade_id VARCHAR(60) NULL,
    detalhes VARCHAR(255) NULL,
    correlation_id VARCHAR(80) NULL,
    registado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_auditoria_utilizador FOREIGN KEY (utilizador_id) REFERENCES utilizadores(id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    INDEX idx_auditoria_correlation (correlation_id),
    INDEX idx_auditoria_entidade (entidade, entidade_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;