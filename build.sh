#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

for name in SECRET_KEY DATABASE_URL DIRECT_DATABASE_URL; do
  if [[ -z "${!name:-}" ]]; then
    printf 'Missing required environment variable: %s\n' "$name" >&2
    exit 1
  fi
done
if [[ -z "${RENDER_EXTERNAL_HOSTNAME:-}" && -z "${ALLOWED_HOSTS:-}" ]]; then
  echo "Set ALLOWED_HOSTS or RENDER_EXTERNAL_HOSTNAME." >&2
  exit 1
fi
case "${DEBUG:-false}" in
  [Ff][Aa][Ll][Ss][Ee]|0|[Nn][Oo]|[Oo][Ff]) ;;
  *) echo "DEBUG must be false for deployment." >&2; exit 1 ;;
esac
export DEBUG=False
python -m pip install -r requirements.txt
if [[ -n "${CLOUDINARY_URL:-}" ]]; then
  python -m pip install -r requirements-cloudinary.txt
fi
python manage.py check --deploy
python manage.py collectstatic --noinput
DATABASE_URL="$DIRECT_DATABASE_URL" python manage.py migrate --noinput
