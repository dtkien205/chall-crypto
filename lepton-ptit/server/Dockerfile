FROM sagemath/sagemath:10.5

USER root

RUN apt update && \
    apt install -y socat && \
    rm -rf /var/cache/apt/archives /var/lib/apt/lists/*

RUN sage -pip install pycryptodome

WORKDIR /home/sage

COPY chall.sage .
COPY flag.txt .

RUN sage --preparse chall.sage
RUN chmod +x chall.sage.py

RUN printf '%s\n' \
'#!/bin/sh' \
'cd /home/sage' \
'exec socat TCP-LISTEN:1337,reuseaddr,fork EXEC:"env PYTHONUNBUFFERED=1 sage -python /home/sage/chall.sage.py",stderr' \
> /home/sage/run.sh && chmod +x /home/sage/run.sh

EXPOSE 1337

USER sage

CMD ["/home/sage/run.sh"]