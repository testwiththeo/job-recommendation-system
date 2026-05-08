#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# setup_postgres.sh  —  Full PostgreSQL install + init + DB creation
# CachyOS / Arch Linux
#
# Usage (run ONCE as your normal user):
#   chmod +x setup_postgres.sh && sudo bash setup_postgres.sh
# ─────────────────────────────────────────────────────────────────────────────
set -e

DB_NAME="job_recommender"
DB_USER="job_recommender_user"
DB_PASS="yourAppPassword123"

# ── Colours ──────────────────────────────────────────────────────────────────
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
info()  { echo -e "${GREEN}==>${NC} $*"; }
warn()  { echo -e "${YELLOW}[!]${NC} $*"; }
error() { echo -e "${RED}[✗]${NC} $*"; exit 1; }

# ── 0. Must be run as root ────────────────────────────────────────────────────
[[ "$EUID" -ne 0 ]] && error "Run this script with: sudo bash setup_postgres.sh"

# ── 1. Install PostgreSQL server ─────────────────────────────────────────────
info "[1/6] Installing PostgreSQL server..."
pacman -S --noconfirm --needed postgresql

# ── 2. Init data directory ───────────────────────────────────────────────────
info "[2/6] Initializing data directory..."
if [ -f /var/lib/postgres/data/PG_VERSION ]; then
  warn "Data directory already initialized — skipping."
else
  sudo -u postgres initdb --locale=en_US.UTF-8 -E UTF8 -D /var/lib/postgres/data
fi

# ── 3. Enable + start service ─────────────────────────────────────────────────
info "[3/6] Enabling and starting PostgreSQL service..."
systemctl enable postgresql
systemctl start postgresql

info "Waiting for PostgreSQL to be ready..."
for i in {1..15}; do
  pg_isready -U postgres &>/dev/null && break
  echo "    attempt $i/15 — retrying in 1s..."
  sleep 1
done
pg_isready -U postgres || error "PostgreSQL did not start in time."
echo "    PostgreSQL is up!"

# ── 4. Create app user + database ────────────────────────────────────────────
info "[4/6] Creating user '${DB_USER}' and database '${DB_NAME}'..."
sudo -u postgres psql -v ON_ERROR_STOP=1 <<SQL
DO \$\$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '${DB_USER}') THEN
    CREATE USER "${DB_USER}" WITH PASSWORD '${DB_PASS}';
    RAISE NOTICE 'Created user ${DB_USER}';
  ELSE
    ALTER USER "${DB_USER}" WITH PASSWORD '${DB_PASS}';
    RAISE NOTICE 'Updated password for ${DB_USER}';
  END IF;
END
\$\$;

SELECT 'CREATE DATABASE "${DB_NAME}" OWNER "${DB_USER}"'
WHERE NOT EXISTS (
  SELECT FROM pg_database WHERE datname = '${DB_NAME}'
)\gexec

GRANT ALL PRIVILEGES ON DATABASE "${DB_NAME}" TO "${DB_USER}";
\echo 'User and database ready.'
SQL

# ── 5. Configure pg_hba.conf for password auth ────────────────────────────────
info "[5/6] Configuring pg_hba.conf (scram-sha-256 auth)..."
HBA_FILE=$(sudo -u postgres psql -t -c "SHOW hba_file;" | tr -d ' \n')
info "    hba_file: ${HBA_FILE}"

cp "${HBA_FILE}" "${HBA_FILE}.bak"

# Replace peer/ident with scram-sha-256
sed -i 's/^\(local[[:space:]].*\)peer[[:space:]]*$/\1scram-sha-256/' "${HBA_FILE}"
sed -i 's/^\(host[[:space:]].*\)ident[[:space:]]*$/\1scram-sha-256/' "${HBA_FILE}"

# Ensure host entries for 127.0.0.1 and ::1 allow scram-sha-256
grep -qE "^host[[:space:]]+all[[:space:]]+all[[:space:]]+127.0.0.1" "${HBA_FILE}" || \
  echo "host    all    all    127.0.0.1/32    scram-sha-256" >> "${HBA_FILE}"

grep -qE "^host[[:space:]]+all[[:space:]]+all[[:space:]]+::1" "${HBA_FILE}" || \
  echo "host    all    all    ::1/128         scram-sha-256" >> "${HBA_FILE}"

systemctl reload postgresql
echo "    pg_hba.conf updated and reloaded."

# ── 6. Verify connection ──────────────────────────────────────────────────────
info "[6/6] Verifying connection..."
PGPASSWORD="${DB_PASS}" psql -h 127.0.0.1 -U "${DB_USER}" -d "${DB_NAME}" \
  -c "SELECT 'Connection successful' AS status;" || \
  error "Connection test failed — check credentials and pg_hba.conf."

echo ""
echo -e "${GREEN}════════════════════════════════════════════════${NC}"
echo -e "${GREEN} ✓ PostgreSQL setup complete!${NC}"
echo    "   Host    : localhost:5432"
echo    "   Database: ${DB_NAME}"
echo    "   User    : ${DB_USER}"
echo    "   Password: ${DB_PASS}"
echo    ""
echo    "   Next: start the API with"
echo    "   venv/bin/uvicorn app.main:app --reload --port 8000"
echo -e "${GREEN}════════════════════════════════════════════════${NC}"
