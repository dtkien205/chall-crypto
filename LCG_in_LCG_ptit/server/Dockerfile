FROM python:3.11-slim

RUN useradd -m -s /usr/sbin/nologin ctf
WORKDIR /app

COPY server.py /app/server.py

RUN chmod 555 /app/server.py

USER ctf

EXPOSE 1337

CMD ["python3", "-u", "/app/server.py"]
