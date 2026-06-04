FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY chall.py /app/chall.py
COPY flag /app/flag

RUN useradd -m ctf \
    && chown -R root:root /app \
    && chmod 555 /app/chall.py \
    && chmod 444 /app/flag

USER ctf
EXPOSE 8573

CMD ["socat", "-T", "60", "TCP-LISTEN:8573,reuseaddr,fork", "EXEC:python3 -u /app/chall.py,stderr"]
