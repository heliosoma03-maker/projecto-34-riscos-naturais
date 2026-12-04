# Especificação de Requisitos — Projecto 34

## Enquadramento e Objetivo
Plataforma Inteligente de Gestão e Prevenção de Riscos e Desastres Naturais (cheias, secas, incêndios e outros fenómenos naturais), integrando informação entre serviços meteorológicos, autoridades locais, equipas e instituições de emergência para apoiar a monitorização, emissão de alertas e coordenação de resposta.

## Funcionalidades Principais
- Registo de ocorrências
- Cadastro de zonas de risco
- Monitorização de condições meteorológicas
- Gestão de equipas de emergência
- Registo de alertas
- Visualização geográfica
- Análise de ocorrências
- Relatórios de risco

## Integrações Obrigatórias
- Serviço meteorológico
- Serviço de mapas
- Sistema de notificações
- Base de dados de instituições de emergência

## Requisitos Não Funcionais e Privacidade
- Comunicação entre módulos/serviços funcionalmente distintos (ex.: API REST/JSON e/ou mensageria), com validação de dados e tratamento de erros.
- Autenticação, controlo de acesso por perfil e registo de auditoria.
- Utilização exclusiva de dados fictícios ou anonimizados para demonstração e testes.