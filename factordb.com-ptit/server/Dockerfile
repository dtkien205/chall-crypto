FROM python:3.12-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends socat && \
    rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --no-cache-dir pycryptodome

RUN useradd -d /home/chall -m -s /bin/bash chall
WORKDIR /home/chall

COPY chall.py .
COPY flag.txt .

RUN chmod 555 chall.py && chmod 444 flag.txt

EXPOSE 1337

USER chall

CMD ["socat", "TCP-LISTEN:1337,reuseaddr,fork", "EXEC:python3 -u /home/chall/chall.py,stderr"]
