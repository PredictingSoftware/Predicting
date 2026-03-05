# SECURITY

## Controls implemented
- JWT auth with role claims and server-side RBAC enforcement.
- API keys hashed at rest (SHA-256).
- Audit logs for admin actions (source/user management).
- Request-size limiting middleware.
- Rate limiting middleware active in prod mode.
- Env validation that blocks weak secrets in prod.
- CORS origin allow-list from environment.

## Threat model highlights
- Prevent cross-org data leaks by scoping all queries by org_id.
- Prevent brute-force and abuse using rate limits in prod.
- Protect credentials/secrets with env-only configuration.
