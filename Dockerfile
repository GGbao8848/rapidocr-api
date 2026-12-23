FROM docker.io/library/python:3.10-slim-bookworm@sha256:5be5aaecb962a41567bc8041f1e9e3432cb085b037fe057f9a562630b2e4b370
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
# RapidOCR declares GUI OpenCV. The lock file substitutes its headless build.
RUN pip install --timeout 90 --no-cache-dir --no-deps -r requirements.txt
COPY models/checksums .
RUN python -c 'from rapidocr import RapidOCR; RapidOCR()' && \
    cd "$(python -c 'import rapidocr; print(rapidocr.__path__[0])')" && \
    sha256sum -c /srv/checksums
COPY app/main.py app/main.py
EXPOSE 18547
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "18547"]
