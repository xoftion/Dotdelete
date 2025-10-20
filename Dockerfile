FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

COPY build.sh /app/build.sh
COPY start.sh /app/start.sh

RUN chmod +x /app/build.sh /app/start.sh

RUN /app/build.sh

EXPOSE 5000

CMD ["/app/start.sh"]
