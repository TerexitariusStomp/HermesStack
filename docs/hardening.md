# Hardening Checklist

- Enable UFW and allow only required ports (22, 80, 443, 18789/18790 if not proxied).
- Use fail2ban for SSH brute-force protection.
- Run the `edge` profile and terminate TLS with Caddy.
- Rotate API keys regularly; store them outside the repo.
- Limit Docker socket exposure; use a dedicated sandbox host if possible.
- Restrict host filesystem mounts to least-privilege paths.
- Back up `data/` nightly and test restores monthly.
