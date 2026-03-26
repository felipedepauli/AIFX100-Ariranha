# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability, please report it responsibly by emailing the project maintainers directly. Do not open a public issue.

## Data Classification

| Classification | Examples | Storage | Access |
| --- | --- | --- | --- |
| PUBLIC | CNPJ, company names, procurement data, sanctions | Any | Any |
| SENSITIVE | CPF (even partial), individual names, addresses | Encrypted at rest | Authenticated + authorized |
| RESTRICTED | API keys, tokens, database credentials | Secrets manager only | Infrastructure/deploy only |

## CPF Handling (LGPD Compliance)

- CPF is ALWAYS stored as SHA-256 hash + salt in PostgreSQL and OpenSearch
- In Neo4j (audit graph), CPF is stored encrypted (AES-256/Fernet)
- Access to decrypted CPF requires "auditor" role + access logging
- Public interface NEVER displays CPF
- Logs NEVER contain CPF in clear text

## Secrets

- Never commit secrets to Git
- Use `.env` locally, Secrets Manager in production
- `detect-secrets` pre-commit hook blocks commits containing secrets
