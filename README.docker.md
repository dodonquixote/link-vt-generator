# Docker usage

Build image:
```bash
docker build -t tiktok-link-generator:latest .
```

Run container:
```bash
docker run --rm -p 8501:8501 tiktok-link-generator:latest
```

Using Docker Compose:
```bash
docker compose up --build -d
```

Open the app at: http://localhost:8501
