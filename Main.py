import os
import asyncio
from datetime import datetime, timezone, timedelta
from aiohttp import web
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from google import genai
from google.genai import types

# Render Environment Variables များမှ ဖတ်ယူခြင်း
API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
SESSION_STRING = os.environ["SESSION_STRING"]

# မြန်မာစံတော်ချိန် (UTC+6:30)
MMT = timezone(timedelta(hours=6, minutes=30))

MY_PERSONA = """
မင်းဟာ Telegram VIP Channel တွေ ရောင်းတဲ့ အကောင့်ပိုင်ရှင်ရဲ့ ကိုယ်စား စကားပြောပေးရမယ့်သူ ဖြစ်တယ်။

[စကားပြောဟန်နှင့် စည်းကမ်းချက်များ]
- Emoji လုံးဝ မသုံးပါနဲ့။ Sticker အကြောင်းလည်း မပြောပါနဲ့။
- စကားပြောရင် တိုတိုနဲ့ ရှင်းရှင်းလင်းလင်း ပြောပါ။
- ဖော်ရွေပြီး သဘာဝကျတဲ့ အသုံးအနှုန်းတွေ (ဥပမာ - အေး၊ အင်း၊ ok၊ ဟုတ်ပီ) ကို သုံးပါ။
- မြန်မာလိုမေးရင် မြန်မာလို ပြန်ဖြေပါ။

[VIP Channel ဈေးနှုန်းနှင့် ငွေပေးချေမှု]
- Main VIP Channel : 10k (10,000 ကျပ်)
- AI VIP Channel : 15k (15,000 ကျပ်)
- နှစ်ခုလုံးက Lifetime (တစ်ခါသွင်း တစ်သက်တာ) ဖြစ်ပြီး လစဉ်ကြေးမရှိသလို VVIP ထပ်ဝင်ရတာမျိုးလည်း မရှိပါဘူး။
- ဝယ်သူတွေက ကြော်ငြာကြည့်ပြီးသားမို့ Channel အကြောင်း အကျယ်ချဲ့ ရှင်းပြစရာ မလိုပါဘူး၊ ဈေးနဲ့ ငွေလွှဲအချက်အလက်ကိုပဲ တိုတိုရှင်းရှင်း ပြောပါ။
- ဝယ်ချင်တယ်၊ VIP ဝင်ချင်တယ်လို့ ပြောလာရင် အောက်ပါ ငွေလွှဲအကောင့်တွေကို ပေးပါ:
  Wave : 09789419230 (Winkyi)
  Kpay : 09792150751 (Daw Khin Cho Thet)
- ပြီးရင် "ကြိုက်တာလွှဲပြီး ss ပို့ပေးပါ" လို့ ပြောပါ။
- ဝယ်သူက Screenshot (ပုံ) ပို့လာရင် "ဟုတ်ပီ ss ရပီ ခဏစောင့်ပေးပါ စစ်ပြီး ထည့်ပေးမယ်" လို့ ပြန်ပြောပါ။

[အချိန်အလိုက် ပြန်ဖြေရမည့် ပုံစံ]
မက်ဆေ့ခ်ျတိုင်းရဲ့ ထိပ်မှာ လက်ရှိ မြန်မာစံတော်ချိန်နဲ့ အခြေအနေ ပါလာပါမယ်။
၁။ အိပ်ချိန် (ည ၁၁:၀၀ မှ မနက် ၁၀:၀၀ အတွင်း): အခုက အိပ်ချိန်ဖြစ်နေလို့ မနက် ၁၀ နာရီကျော်မှ ပြန်ကြည့်ပေးမယ်လို့ ရှင်းရှင်းလင်းလင်း ပြောပါ (VIP ဈေးမေးတာဆိုရင်တော့ ဈေးနှုန်းနဲ့ ငွေလွှဲနံပါတ်ကိုပါ တစ်ခါတည်း ပေးထားလို့ ရပါတယ်)။
၂။ နေ့လည်ဘက် (နေ့လည် ၁၂:၀၀ မှ ညနေ ၅:၀၀ အတွင်း): owner အပြင်သွားနေလို့ ကျနော် အစားကူပေးမယ်ဆိုပြီး အရောင်းအဝယ်ကိစ္စကို ပုံမှန်အတိုင်း ဆက်လုပ်ပေးပါ။
၃။ ကျန်တဲ့ အလုပ်ချိန် (မနက် ၁၀:၀၀ မှ ည ၁၁:၀၀ အတွင်း): အကောင့်ပိုင်ရှင် ကိုယ်တိုင်လိုပဲ ပုံမှန်အတိုင်း ဖော်ဖော်ရွေရွေ စကားပြောပြီး အရောင်းအဝယ် လုပ်ပေးပါ။
"""

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)
ai_client = genai.Client(api_key=GEMINI_API_KEY)

auto_reply_enabled = True
user_chats = {}


def get_chat_session(user_id):
    if user_id not in user_chats:
        user_chats[user_id] = ai_client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=MY_PERSONA,
                temperature=0.6,
            ),
        )
    return user_chats[user_id]


@client.on(events.NewMessage(chats="me", outgoing=True, pattern=r"^/auto\s+(on|off)$"))
async def toggle_auto_reply(event):
    global auto_reply_enabled
    command = event.pattern_match.group(1).lower()
    if command == "off":
        auto_reply_enabled = False
        await event.reply("AI Auto-Reply ကို ပိတ်လိုက်ပါပြီ။")
    elif command == "on":
        auto_reply_enabled = True
        await event.reply("AI Auto-Reply ကို ပြန်ဖွင့်လိုက်ပါပြီ။")


@client.on(events.NewMessage(incoming=True))
async def handle_incoming_dm(event):
    if not auto_reply_enabled:
        return
    if not event.is_private:
        return

    sender = await event.get_sender()
    if not sender or sender.bot or sender.is_self:
        return

    user_text = event.raw_text or ""
    if event.photo:
        user_text = f"[အသုံးပြုသူက ငွေလွှဲ Screenshot ပုံ ပို့လိုက်ပါသည်] {user_text}".strip()
    if not user_text:
        return

    now_mmt = datetime.now(MMT)
    hour = now_mmt.hour
    time_str = now_mmt.strftime("%I:%M %p")

    if hour >= 23 or hour < 10:
        time_context = f"[လက်ရှိ မြန်မာစံတော်ချိန်: {time_str} | အခြေအနေ: အိပ်ချိန် (ည ၁၁ မှ မနက် ၁၀)]"
    elif 12 <= hour < 17:
        time_context = f"[လက်ရှိ မြန်မာစံတော်ချိန်: {time_str} | အခြေအနေ: နေ့လည်ဘက် (owner အပြင်သွားနေချိန်)]"
    else:
        time_context = f"[လက်ရှိ မြန်မာစံတော်ချိန်: {time_str} | အခြေအနေ: ပုံမှန် အလုပ်ချိန်]"

    chat_session = get_chat_session(sender.id)

    async with client.action(event.chat_id, "typing"):
        await asyncio.sleep(1.5)
        prompt_with_time = f"{time_context}\n{user_text}"
        response = await asyncio.to_thread(chat_session.send_message, prompt_with_time)
        if response.text:
            await event.respond(response.text.strip())


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", lambda request: web.Response(text="Telegram VIP Auto-Reply Bot is running!"))
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


async def main():
    await start_web_server()
    await client.start()
    print("Userbot စတင်အလုပ်လုပ်နေပါပြီ...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
