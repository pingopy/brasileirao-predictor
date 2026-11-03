FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends chromium chromium-driver xvfb xauth fonts-liberation ca-certificates && rm -rf /var/lib/apt/lists/* && ln -s /usr/bin/chromium /usr/bin/google-chrome
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY worker.py .
ENV SOCCERDATA_DIR=/collector
CMD ["xvfb-run", "-a", "python", "-u", "worker.py"]
