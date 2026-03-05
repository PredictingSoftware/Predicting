# SETUP_LOCAL

1. `cp .env.example .env`
2. `docker compose up --build`
3. `make migrate`
4. `make seed`
5. `make doctor`

Optional worker mode:

- `docker compose --profile worker up --build`
