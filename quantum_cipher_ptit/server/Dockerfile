FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    socat gcc python3-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir pycryptodome numpy qiskit

RUN useradd -m ctf

WORKDIR /opt/chall

COPY chall.py /opt/chall/chall.py

RUN chmod +x /opt/chall/chall.py && chown -R ctf:ctf /opt/chall

USER ctf

EXPOSE 1234

CMD ["socat", "TCP-LISTEN:1234,reuseaddr,fork", "EXEC:python3 -u /opt/chall/chall.py,stderr"]