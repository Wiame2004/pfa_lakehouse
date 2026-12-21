FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# utilisateur sans droits : si l'API est compromise, l'attaquant n'est pas root
RUN useradd --create-home app
COPY --chown=app:app api/ ./api/
COPY --chown=app:app models/ ./models/
USER app
EXPOSE 8000
# AUCUNE cle ici : elle est fournie au lancement (docker run -e API_KEY=...)
CMD ["uvicorn", "api.main_securisee:app", "--host", "0.0.0.0", "--port", "8000"]
