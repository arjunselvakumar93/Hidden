FROM python:3.11-slim@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip==26.3.1 setuptools==84.2.1 wheel==0.48.0 && pip install --no-cache-dir -r requirements.txt
# Packaging is complete. Omit the unused runtime installer and its obsolete vendored code.
RUN python -m pip uninstall -y pip && rm -f /usr/local/lib/python3.11/ensurepip/_bundled/setuptools-70.3.0-py3-none-any.whl
COPY services services
RUN useradd --uid 10001 --create-home hidden
USER hidden
CMD ["uvicorn", "services.api:app", "--host", "0.0.0.0", "--port", "8000"]
