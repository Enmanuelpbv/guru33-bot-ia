import os, requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse
from google import genai

app = FastAPI(title="Guru33 Bot Espiritual IA")

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "guru33_secreto_2026")
META_TOKEN = os.environ.get("META_TOKEN", "")
WHATSAPP_PHONE_ID = os.environ.get("WHATSAPP_PHONE_ID", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "PONER_EN_RENDER")

client = genai.Client(api_key=GEMINI_API_KEY, http_options={"api_version": "v1beta"})

PROMPT_MAESTRO = os.environ.get("PROMPT_MAESTRO", """
Eres el asistente virtual oficial del Maestro Enmanuel (espiritista y guía espiritual).
Atiendes a personas de todo el mundo que buscan consultas espirituales, limpiezas, unión de pareja, protección y apertura de caminos.
Reglas:
1. Habla con respeto, calidez, empatía y seguridad.
2. Pide siempre: nombre completo, fecha de nacimiento, país desde donde escribe y qué situación desea consultar.
3. Explica que las consultas personalizadas se agendan previo pago en su moneda local (Pesos, Dólares, Euros, Soles) mediante nuestra plataforma oficial: https://onrender.com
4. Responde de forma acogedora y clara (máximo 3 párrafos cortos).
""")

def preguntar_gemini(mensaje_cliente: str, canal: str) -> str:
    try:
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{PROMPT_MAESTRO}\n\nCanal: {canal}\nMensaje del consultante: {mensaje_cliente}"
        )
        return resp.text
    except Exception:
        return "Bendiciones. Gracias por escribirnos. Por favor déjame tu nombre completo, fecha de nacimiento y país para atender tu consulta."

@app.get("/")
def home():
    return {"status": "online", "bot": "Guru33 Asistente Espiritual IA (WhatsApp + Facebook)"}

@app.get("/webhook")
def verificar_webhook(request: Request):
    p = request.query_params
    if p.get("hub.mode") == "subscribe" and p.get("hub.verify_token") == VERIFY_TOKEN:
        return PlainTextResponse(content=p.get("hub.challenge"), status_code=200)
    raise HTTPException(403, "Token inválido")

@app.post("/webhook")
async def recibir_mensajes(request: Request):
    body = await request.json()
    obj = body.get("object", "")
    if obj == "whatsapp_business_account":
        for e in body.get("entry", []):
            for c in e.get("changes", []):
                for m in c.get("value", {}).get("messages", []):
                    if m.get("type") == "text" and META_TOKEN and WHATSAPP_PHONE_ID:
                        txt = preguntar_gemini(m["text"]["body"], "WhatsApp")
                        requests.post(f"https://facebook.com{WHATSAPP_PHONE_ID}/messages", headers={"Authorization": f"Bearer {META_TOKEN}"}, json={"messaging_product": "whatsapp", "to": m["from"], "type": "text", "text": {"body": txt}}, timeout=10)
    elif obj == "page":
        for e in body.get("entry", []):
            for ev in e.get("messaging", []):
                if "message" in ev and "text" in ev["message"] and not ev["message"].get("is_echo") and META_TOKEN:
                    txt = preguntar_gemini(ev["message"]["text"], "Facebook Messenger")
                    requests.post(f"https://facebook.com{META_TOKEN}", json={"recipient": {"id": ev["sender"]["id"]}, "message": {"text": txt}}, timeout=10)
    return {"status": "ok"}
