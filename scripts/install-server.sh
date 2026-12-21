#!/usr/bin/env bash
# One-command install of the Face Search portal on a fresh Ubuntu 22.04/24.04 server.
#
#   curl -fsSL https://raw.githubusercontent.com/parthgg/parthgg/claude/lucid-fermi-2qugtk/scripts/install-server.sh | sudo bash
#
# Safe to run again: it updates the code and restarts, keeping your settings,
# photos index and face data. Settings live in /opt/facesearch/.env.
set -euo pipefail

REPO="${FS_REPO:-https://github.com/parthgg/parthgg.git}"
BRANCH="${FS_BRANCH:-claude/lucid-fermi-2qugtk}"
DIR="${FS_DIR:-/opt/facesearch}"
DRY_RUN="${FS_DRY_RUN:-0}"   # 1 = only write settings (used for testing this script)

say()  { printf '\n\033[1;32m==> %s\033[0m\n' "$*"; }
warn() { printf '\n\033[1;33m!!  %s\033[0m\n' "$*"; }
die()  { printf '\n\033[1;31mXX  %s\033[0m\n' "$*" >&2; exit 1; }
ask()  { # ask VAR "Question" "default"
  local __var=$1 __q=$2 __def=${3:-} __ans
  if [ -n "${!__var:-}" ]; then return; fi
  if [ -n "$__def" ]; then read -r -p "$__q [$__def]: " __ans </dev/tty || true; __ans=${__ans:-$__def}
  else read -r -p "$__q: " __ans </dev/tty || true; fi
  printf -v "$__var" '%s' "$__ans"
}

if [ "$DRY_RUN" != 1 ]; then
  [ "$(id -u)" -eq 0 ] || die "Run as root: sudo bash install-server.sh"
  say "Installing system packages"
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq git curl ufw python3 >/dev/null
  if ! command -v docker >/dev/null 2>&1; then
    say "Installing Docker"
    curl -fsSL https://get.docker.com | sh >/dev/null
  fi
  systemctl enable --now docker >/dev/null 2>&1 || true

  say "Getting the portal code"
  if [ -d "$DIR/.git" ]; then
    git -C "$DIR" fetch -q origin "$BRANCH" && git -C "$DIR" checkout -q -B "$BRANCH" FETCH_HEAD
  else
    git clone -q --depth 1 -b "$BRANCH" "$REPO" "$DIR"
  fi
fi

mkdir -p "$DIR/secrets" "$DIR/data"
cd "$DIR"

if [ ! -f .env ]; then
  say "A few questions (press Enter to accept the value in [brackets])"
  ask DOMAIN       "Web address for the portal" "photos.fureveryouth.in"
  ask STUDIO_NAME  "Name shown on the portal" "Furever Youth Foundation"
  ask ADMIN_EMAIL  "Admin login email"
  [ -n "$ADMIN_EMAIL" ] || die "Admin email is required"
  if [ -z "${ADMIN_PASSWORD:-}" ]; then
    while true; do
      read -r -s -p "Admin password (at least 10 characters): " ADMIN_PASSWORD </dev/tty; echo
      read -r -s -p "Type it again: " p2 </dev/tty; echo
      [ "$ADMIN_PASSWORD" = "$p2" ] && [ ${#ADMIN_PASSWORD} -ge 10 ] && break
      warn "Passwords didn't match or were shorter than 10 characters. Try again."
    done
  fi
  echo
  echo "Google sign-in for guests (from Google Cloud > Credentials > OAuth client)."
  echo "You can leave these empty now and add them to $DIR/.env later."
  ask GOOGLE_CLIENT_ID     "Google OAuth client ID" " "
  ask GOOGLE_CLIENT_SECRET "Google OAuth client secret" " "

  ADMIN_PASSWORD_HASH=$(ADMIN_PASSWORD="$ADMIN_PASSWORD" python3 - <<'PY'
import hashlib, os, secrets
pw = os.environ["ADMIN_PASSWORD"].encode()
salt = secrets.token_bytes(16)
print(f"scrypt:{salt.hex()}:{hashlib.scrypt(pw, salt=salt, n=2**14, r=8, p=1, dklen=32).hex()}")
PY
)
  SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(48))")
  umask 077
  cat > .env <<EOF
BASE_URL=https://${DOMAIN}
DOMAIN=${DOMAIN}
STUDIO_NAME=${STUDIO_NAME}
SECRET_KEY=${SECRET_KEY}
ADMIN_EMAIL=${ADMIN_EMAIL}
ADMIN_PASSWORD_HASH=${ADMIN_PASSWORD_HASH}
GOOGLE_CLIENT_ID=$(echo "$GOOGLE_CLIENT_ID" | xargs)
GOOGLE_CLIENT_SECRET=$(echo "$GOOGLE_CLIENT_SECRET" | xargs)
GOOGLE_SERVICE_ACCOUNT_FILE=/secrets/service-account.json
DEV_GUEST_LOGIN=0
EOF
  say "Settings saved to $DIR/.env"
else
  say "Keeping your existing settings in $DIR/.env"
fi

if [ ! -s secrets/service-account.json ]; then
  echo
  echo "Google service account key (the .json file you downloaded from Google Cloud)."
  echo "Open it in Notepad, copy EVERYTHING, paste it here, then press Enter and Ctrl+D."
  echo "(Or press Ctrl+D right away to skip and add it later as $DIR/secrets/service-account.json)"
  umask 077
  cat > secrets/service-account.json </dev/tty || true
fi
if [ -s secrets/service-account.json ]; then
  SA_EMAIL=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['client_email'])" secrets/service-account.json 2>/dev/null) \
    || die "That doesn't look like a service account key. Delete $DIR/secrets/service-account.json and run this again."
else
  rm -f secrets/service-account.json
  SA_EMAIL=""
fi

[ "$DRY_RUN" = 1 ] && { say "Dry run: settings written, nothing started."; exit 0; }

say "Opening the firewall for web traffic"
ufw allow OpenSSH >/dev/null; ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null
ufw --force enable >/dev/null

say "Building and starting the portal (first time takes a few minutes)"
docker compose up -d --build

DOMAIN=$(grep '^DOMAIN=' .env | cut -d= -f2)
IP=$(curl -fsS --max-time 5 https://api.ipify.org || echo "this server's IP")
DNS_IP=$(python3 -c "import socket,sys; print(socket.gethostbyname(sys.argv[1]))" "$DOMAIN" 2>/dev/null || true)

for _ in $(seq 1 30); do
  docker compose exec -T app curl -fs http://localhost:8000/healthz >/dev/null 2>&1 && break
  sleep 2
done

say "Done!"
echo "  Admin page:   https://${DOMAIN}/admin"
if [ "$DNS_IP" != "$IP" ]; then
  warn "${DOMAIN} doesn't point to this server yet (it points to: ${DNS_IP:-nothing})."
  echo "    In GoDaddy > DNS, add an A record:  Name: ${DOMAIN%%.*}   Value: ${IP}"
  echo "    The secure https certificate is set up automatically a few minutes after that."
fi
[ -n "$SA_EMAIL" ] && echo "  Share each event's Drive folder (Viewer) with:  ${SA_EMAIL}" \
                   || warn "No service account key yet: add it to $DIR/secrets/service-account.json, then run: cd $DIR && docker compose restart app"
grep -q '^GOOGLE_CLIENT_ID=.\+' .env || warn "Google sign-in isn't set: add GOOGLE_CLIENT_ID/SECRET to $DIR/.env, then: cd $DIR && docker compose up -d"
echo "  Update later:  sudo bash $DIR/scripts/install-server.sh"
