from telethon import TelegramClient, events
import asyncio
from telethon.errors import ChatWriteForbiddenError
import threading

api_id = 20800112
api_hash = '88828e50e3fca0af7f69abba7c9852cd'

accounts = [
   
   ('1', "1367097297"),
   ('2', "1367097773"),
  
 ('4', "1367098233"),
('5', "1367098925"),
('6', "1367099441"),
('7', "1367099901"),
]

channel_username = 'https://t.me/+kfn4YrVd5m5jNDY6'  # faqat username

clients = []
sent_flags = {}
triggered = asyncio.Event()
lock = asyncio.Lock()

# RESET uchun — terminalda 0 bosilsa qayta yuborish imkoniyati
def input_listener(loop):
    while True:
        cmd = input()
        if cmd.strip() == "0":
            asyncio.run_coroutine_threadsafe(reset_flags(), loop)

async def reset_flags():
    global sent_flags, triggered
    async with lock:
        for k in sent_flags:
            sent_flags[k] = False
        triggered.clear()
        print("🔄 RESET: Barcha sessiyalar yana yuborishga tayyor!")

# Parallel yuborish funksiyasi
async def send_message_once(client, session_name, message):
    async with lock:
        if sent_flags.get(session_name, False):
            return
        sent_flags[session_name] = True  # oldindan belgilab qo‘yamiz, retry bo‘lmasligi uchun
    try:
        await client.send_message(channel_username, message)
        print(f"📤 {session_name} → yuborildi: {message}")
    except ChatWriteForbiddenError:
        print(f"🚫 {session_name} → Chatga yozish mumkin emas.")
    except Exception as e:
        print(f"❌ {session_name} → Xatolik: {e}")

# Telegram klient yaratish
async def create_client(session_name, message, is_watcher=False):
    client = TelegramClient(session_name, api_id, api_hash)
    await client.start()
    print(f"✅ {session_name} ishga tushdi.")
    clients.append((client, session_name, message))
    sent_flags[session_name] = False

    if is_watcher:
        @client.on(events.NewMessage(chats=channel_username))
        async def handler(event):
            if not triggered.is_set():
                print("📩 Guruhga xabar keldi! Parallel yuborish boshlandi...")
                triggered.set()

    async def monitor_trigger():
        while True:
            await triggered.wait()
            await send_message_once(client, session_name, message)
            await asyncio.sleep(0.1)  # parallel ishlashi uchun kechikish juda kichik

    await asyncio.gather(client.run_until_disconnected(), monitor_trigger())

# Asosiy funksiya
async def main():
    loop = asyncio.get_running_loop()
    threading.Thread(target=input_listener, args=(loop,), daemon=True).start()

    tasks = []
    for idx, (session, message) in enumerate(accounts):
        is_watcher = (idx == 0)
        tasks.append(create_client(session, message, is_watcher))
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
