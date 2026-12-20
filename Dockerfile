FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg libffi-dev libnacl-dev && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -U "discord.py[voice]>=2.5.0" PyNaCl "davey>=0.1.0,<0.2.0"

COPY . .

CMD ["python", "bot.py"]
