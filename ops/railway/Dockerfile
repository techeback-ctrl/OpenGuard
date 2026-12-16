# Opt-in Linux amd64 Cloud Lab build from repository root.
FROM python:3.13-slim-bookworm
WORKDIR /srv/ogk
COPY docs/evidence/t002-network-transport/server/runtime/requirements.lock /locks/runtime.txt
COPY docs/evidence/device-enrollment/requirements-linux-cp313.lock /locks/enroll.txt
COPY docs/evidence/parent-authentication/requirements.lock /locks/auth.txt
COPY docs/evidence/dns-filtering/requirements.lock /locks/dns.txt
RUN python -m pip install --no-cache-dir --require-hashes --only-binary=:all: \
    -r /locks/runtime.txt -r /locks/enroll.txt -r /locks/auth.txt -r /locks/dns.txt \
    && python -m pip check
COPY server/ server/
COPY shared/ shared/
COPY fixtures/__init__.py fixtures/domain_categories.csv fixtures/
COPY tools/provision_parent.py tools/
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN python -c "import server.cloud, tools.provision_parent; from zoneinfo import ZoneInfo; ZoneInfo('Asia/Ho_Chi_Minh')"
USER 10001:10001
CMD ["python", "-m", "server.cloud", "serve"]
