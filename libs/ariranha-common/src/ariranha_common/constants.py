"""Constantes do dominio anticorrupcao brasileiro."""

# Qualificacoes de socio mais comuns (tabela Receita Federal)
QUALIFICACAO_SOCIO: dict[str, str] = {
    "05": "Administrador",
    "08": "Conselheiro de Administracao",
    "10": "Diretor",
    "16": "Presidente",
    "22": "Socio",
    "49": "Socio-Administrador",
    "50": "Socio PJ Domiciliado no Exterior",
    "52": "Socio PF Domiciliado no Exterior",
    "54": "Fundador",
    "55": "Socio Comanditado",
    "56": "Socio Comanditario",
}

# Situacoes cadastrais de empresa
SITUACAO_CADASTRAL: dict[str, str] = {
    "01": "NULA",
    "02": "ATIVA",
    "03": "SUSPENSA",
    "04": "INAPTA",
    "08": "BAIXADA",
}

# UFs brasileiras
UFS: list[str] = [
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA",
    "MG", "MS", "MT", "PA", "PB", "PE", "PI", "PR", "RJ", "RN",
    "RO", "RR", "RS", "SC", "SE", "SP", "TO",
]

# Codigo IBGE de Curitiba-PR (municipio-piloto)
MUNICIPIO_PILOTO_IBGE = "4106902"
MUNICIPIO_PILOTO_NOME = "Curitiba"
MUNICIPIO_PILOTO_UF = "PR"

# Limites de dispensa de licitacao (Lei 14.133/2021, Art. 75)
LIMITE_DISPENSA_OBRAS = 100_000.00  # R$ 100.000,00
LIMITE_DISPENSA_COMPRAS = 50_000.00  # R$ 50.000,00

# Profundidade maxima de cadeia de beneficiario final
MAX_PROFUNDIDADE_UBO = 10

# Rate limits de APIs externas (requests por minuto)
RATE_LIMIT_TRANSPARENCIA_DIA = 90
RATE_LIMIT_TRANSPARENCIA_NOITE = 300

# User-Agent para requisicoes HTTP
USER_AGENT = "Ariranha/0.1.0 (contato@ariranha.io)"
