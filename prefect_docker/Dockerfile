FROM python:3.11-slim-bookworm

# Spark a besoin de Java
RUN apt-get update \
 && apt-get install -y --no-install-recommends default-jre-headless procps \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    "prefect>=3,<4" pyspark==3.5.1 mlflow==2.17.2 "setuptools<70" \
    "pandas<2.3" "numpy<2" pyarrow==17.0.0 scikit-learn==1.5.2

WORKDIR /app
