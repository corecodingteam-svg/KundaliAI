# Production deploy (GrahVarta VPS)

KundliPro runs next to GrahVarta on the same VPS, in `/opt/kundlipro`. It is
internal only: the GrahVarta backend calls `http://kundlipro:8000` over the
`grahvarta_default` docker network; nothing is published to the internet.

## First install

```bash
# from the Mac: copy the source and the runtime data (geonames is not needed)
rsync -az --delete --exclude .git --exclude .venv --exclude data --exclude deploy/.env ./ root@VPS:/opt/kundlipro/
rsync -az data/ephe data/fonts data/places data/public data/MANIFEST.json root@VPS:/opt/kundlipro/data/

# on the VPS
cd /opt/kundlipro
cp deploy/env.example deploy/.env && chmod 600 deploy/.env   # fill with openssl rand -base64 32
docker compose -f deploy/docker-compose.prod.yml --env-file deploy/.env up -d --build

# one Client ID + Client Secret per client app (the secret is shown once)
docker compose -f deploy/docker-compose.prod.yml --env-file deploy/.env run --rm api \
  python scripts/tenant.py create grahvarta "GrahVarta"
```

Tenants can also be registered, enabled/disabled and rotated in the console's **Tenants** page
(admin accounts only). Put the credentials in `/opt/grahvarta/backend/.env` as
`KUNDLI_PRO_CLIENT_ID` and `KUNDLI_PRO_CLIENT_SECRET`, with `KUNDLI_PRO_URL=http://kundlipro:8000`,
then recreate the GrahVarta backend.

## Update

Re-run the source rsync, then `up -d --build` (migrations run automatically).
Roll back by retagging the previous `kundali-api:prod` image (tag it
`kundali-api:rollback-<sha>` before each update).
