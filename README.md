# Prospe AI — IA para negocios reales, sin complicaciones

Una solución mínima y práctica para implantar un asistente de inteligencia artificial en cualquier negocio real. Sin GPU, sin infraestructura propia, sin bases de datos vectoriales ni RAG: el modelo accede a los datos del negocio a través de herramientas que consultan una base de datos SQL estándar y un fichero JSON de configuración.

El coste de operación se reduce a la llamada a la API del modelo (Groq en este caso), que es gratuita en el plan free y muy barata en producción. Cualquier negocio puede tenerlo funcionando en menos de una hora.

---

## Cómo funciona

El asistente recibe los mensajes del cliente desde una interfaz web sencilla. En el backend, un servidor FastAPI envía la conversación a un modelo de lenguaje (vía Groq) que decide qué herramientas necesita usar: buscar en la carta, comprobar disponibilidad o consultar información del restaurante. El modelo hace las consultas, recibe los datos reales y redacta una respuesta natural para el cliente.

```
Cliente (navegador) → FastAPI → Groq LLM → herramientas SQL/JSON → respuesta final
```

No hay embeddings, no hay vectores, no hay RAG. Los datos del negocio viven en SQLite y en un JSON, igual que en cualquier aplicación web convencional.

---

## Capturas

![Chat con el asistente](screenshots/screenshot-2026-12-12_10-19-23-firefox.png)

![Consulta de carta y alérgenos](screenshots/screenshot-2026-12-12_10-20-32-firefox.png)

![Gestión de reservas](screenshots/screenshot-2026-12-12_10-20-41-firefox.png)

---

## Requisitos

- Python 3.10+
- Una clave de API de [Groq](https://console.groq.com) (plan gratuito disponible)

## Puesta en marcha

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install fastapi uvicorn python-dotenv groq
echo 'GROQ_API_KEY="tu_clave"' > .env
python init_db.py
uvicorn main:app --reload
```

Abre `index.html` en el navegador. Listo.
