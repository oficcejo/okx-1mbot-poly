FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY Polymarket/requirements.txt /tmp/polymarket-requirements.txt
COPY okx-short-long-sol/requirements.txt /tmp/okx-requirements.txt

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/polymarket-requirements.txt \
    && pip install --no-cache-dir -r /tmp/okx-requirements.txt

COPY Polymarket /app/Polymarket
COPY okx-short-long-sol /app/okx-short-long-sol

WORKDIR /app/Polymarket

EXPOSE 5008

CMD ["python", "app.py"]
