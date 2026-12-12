import os
import json
from datetime import datetime
from typing import List, Dict, Any
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq

from tools import buscar_platos, gestionar_reserva, obtener_info_restaurante

load_dotenv()

app = FastAPI(title="Prospe AI Agent")

# Permitir peticiones desde tu archivo HTML local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "buscar_platos",
            "description": "Busca platos en la carta de Prospe por nombre, ingrediente (ej. cebolla, ajo) o excluyendo alérgenos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ingrediente_o_nombre": {"type": "string", "description": "Nombre del plato o ingrediente a buscar"},
                    "excluir_alergeno": {"type": "string", "description": "Alérgeno a evitar (gluten, lácteos, huevo, etc.)"},
                    "categoria": {"type": "string", "description": "entrantes, principales, postres o bebidas"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "gestionar_reserva",
            "description": "Comprueba disponibilidad o crea una reserva en el restaurante.",
            "parameters": {
                "type": "object",
                "properties": {
                    "accion": {"type": "string", "enum": ["comprobar", "crear"]},
                    "fecha": {"type": "string", "description": "Fecha en formato YYYY-MM-DD"},
                    "hora": {"type": "string", "description": "Hora en formato HH:MM (ej. 20:00)"},
                    "comensales": {"type": "integer", "description": "Número de personas"},
                    "nombre": {"type": "string", "description": "Nombre del cliente (obligatorio para crear)"},
                    "telefono": {"type": "string", "description": "Teléfono del cliente (obligatorio para crear)"}
                },
                "required": ["accion", "fecha", "hora", "comensales"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "obtener_info_restaurante",
            "description": "Obtiene horarios, dirección, contacto y políticas generales de Prospe.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

AVAILABLE_FUNCTIONS = {
    "buscar_platos": buscar_platos,
    "gestionar_reserva": gestionar_reserva,
    "obtener_info_restaurante": obtener_info_restaurante,
}

class ChatRequest(BaseModel):
    messages: List[Dict[str, Any]]

@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    dias_semana = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    ahora = datetime.now()
    dia_actual = dias_semana[ahora.weekday()]

    system_prompt = (
        f"Eres el asistente virtual de Prospe, un restaurante en Madrid. "
        f"Hoy es {dia_actual}, {ahora.strftime('%Y-%m-%d')} y son las {ahora.strftime('%H:%M')}. "
        "Usa siempre tus herramientas para verificar ingredientes reales, horarios o disponibilidad antes de responder. "
        "Para confirmar una reserva ('crear'), asegúrate de tener nombre y teléfono del cliente; si faltan, pídelos antes."
    )

    mensajes = [{"role": "system", "content": system_prompt}] + req.messages

    # 1ª llamada: el modelo decide si necesita usar herramientas
    response = client.chat.completions.create(
        model=MODEL,
        messages=mensajes,
        tools=TOOLS_SCHEMA,
        tool_choice="auto",
        temperature=0.2
    )

    msg = response.choices[0].message

    # Si el modelo invoca una o varias herramientas
    if msg.tool_calls:
        mensajes.append(msg)
        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments or "{}")
            print(f"[TOOL CALL] {fn_name}({fn_args})")  # Log en consola para depurar

            fn_to_call = AVAILABLE_FUNCTIONS[fn_name]
            resultado = fn_to_call(**fn_args)

            mensajes.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": fn_name,
                "content": resultado
            })

        # 2ª llamada: redacta la respuesta final con los datos de SQLite/JSON
        final_response = client.chat.completions.create(
            model=MODEL,
            messages=mensajes,
            temperature=0.3
        )
        return {"reply": final_response.choices[0].message.content}

    return {"reply": msg.content}
