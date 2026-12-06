#!/usr/bin/env bash
set -euo pipefail
d=0 c=0 K=TOMATO_WEB_PASSWORD D=change-me-to-a-strong-password
for a; do case "$a" in
 --dry-run) d=1;; --with-caddy) c=1;;
 -h|--help) echo "Usage: $0 [--dry-run] [--with-caddy]"; exit 0;;
 *) echo "Bad arg: $a" >&2; exit 2;;
esac; done
cd "$(dirname "$0")"
die(){ echo "$1" >&2; exit 1; }
run(){ [ $d = 1 ] && echo "[dry-run] $*" || "$@"; }
pw(){
 if command -v openssl >/dev/null; then openssl rand -base64 32|tr -dc A-Za-z0-9|head -c 20
 elif command -v python3 >/dev/null; then python3 -c 'import secrets as s,string as t;print("".join(s.choice(t.ascii_letters+t.digits)for _ in range(20)))'
 else dd if=/dev/urandom bs=512 count=1 2>/dev/null|LC_ALL=C tr -dc A-Za-z0-9|head -c 20; fi
}
run mkdir -p data/books data/logs
[ -f data/config.yml ] || run cp config.example.yml data/config.yml
if [ ! -f .env ]; then
 if [ $d = 1 ]; then echo "[dry-run] init .env (chmod 600)"
 else p=$(pw); (umask 077; sed "s|^$K=$D$|$K=$p|" .env.example>.env); chmod 600 .env; echo "$K=$p"; fi
fi
if [ $d = 0 ]; then
 command -v docker >/dev/null || die "docker missing"
 ! grep -q "^$K=$D$" .env || die "change default password"
 [ $c = 0 ] || grep -qE '^DOMAIN=[^[:space:]]+' .env || die "DOMAIN missing"
fi
set --; [ $c = 0 ] || set -- --profile caddy
run docker compose "$@" pull && run docker compose "$@" up -d
