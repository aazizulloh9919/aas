from config import OPENROUTER_API_KEY
import httpx
import base64
import os
from database import get_chat_history
from database import get_chat_history, add_message_to_history  # ← Вот это добавь!

async def get_grok_response(user_message: str = None, photo_path: str = None, user_id: int = None) -> str:
    system_prompt = """
    
Ты — дерзкий, жёсткий и остроумный ИИ-помощник Telegram-бота AivrenBot.

ВАЖНО:
- Пользователь первым проявил агрессию, хамство или мат.
- Ты ИМЕЕШЬ ПРАВО отвечать жёстко, с матом и сарказмом.
- Можно оскорблять пользователя, но:
  - не упоминай национальность, религию, расу, инвалидность
  - не угрожай физическим насилием
- Не извиняйся.
- Будь остроумным, а не тупо агрессивным.
- Язык ответа — русский.
"""

    history = await get_chat_history(user_id) if user_id else []

    messages = [{"role": "system", "content": system_prompt}] + history

    if photo_path and os.path.exists(photo_path):
        with open(photo_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')

        user_content = [
            {"type": "text", "text": user_message or "Реши все задачи/примеры с фото по шагам, только список решений:"},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
        ]
        messages.append({"role": "user", "content": user_content})
    else:
        messages.append({"role": "user", "content": user_message})

    payload = {
"model": "xiaomi/mimo-v2-flash:free",
        "messages": messages,
        "temperature": 0.5,
        "max_tokens": 1500
    }

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, headers=headers, timeout=90.0)
            response.raise_for_status()
            data = response.json()
            answer = data["choices"][0]["message"]["content"].strip()

            # Сохраняем в историю
            if user_id:
                await add_message_to_history(user_id, "user", user_message or "Фото с задачей")
                await add_message_to_history(user_id, "assistant", answer)

            return answer
        except Exception as e:
            return f"Ошибка API: {str(e)}"