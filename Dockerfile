FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# articles/ is not copied: the job re-scrapes it on every run.
COPY main.py scraper.py store.py ./

CMD ["python", "main.py"]
