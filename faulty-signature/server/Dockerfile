FROM python:3.11-slim

RUN apt update && \
    apt install -y socat && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir pycryptodome

WORKDIR /home/ctf

COPY chall.py .
COPY flag.txt .

EXPOSE 1337

CMD ["socat", "TCP-LISTEN:1337,reuseaddr,fork", "EXEC:python3 -u /home/ctf/chall.py,nofork,stderr"]
