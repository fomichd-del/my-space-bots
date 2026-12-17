import requests
import os
import json
import time
import html
from datetime import datetime, timezone
from deep_translator import GoogleTranslator

# ============================================================
# ⚙️ НАСТРОЙКИ
# ============================================================
TELEGRAM_TOKEN  = os.getenv('TELEGRAM_TOKEN')
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
NASA_API_KEY    = os.getenv('NASA_API_KEY')
CHANNEL_NAME    = '@vladislav_space'
DB_FILE         = "sent_radar_lives.txt"

translator = GoogleTranslator(source='auto', target='ru')
FORBIDDEN = ['military', 'spy', 'defense', 'weapon', 'война', 'оборона', 'classified', 'reconnaissance']

def safe_translate(text, fallback=""):
    """Безопасный перевод: если Google Translate заблокирует запрос, вернет оригинал."""
    if not text:
        return fallback
    try:
        time.sleep(0.5)
        return translator.translate(str(text))
    except Exception as e:
        print(f"⚠️ Ошибка перевода ({e}). Оставляю оригинал.")
        return str(text)

def get_yt_live(query):
    """Ищет видео, захватывая и Live, и запланированные эфиры."""
    if not YOUTUBE_API_KEY:
        return None
    try:
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "type": "video",
            "q": query,
            "key": YOUTUBE_API_KEY,
            "maxResults": 3
        }
        res = requests.get(url, params=params, timeout=10).json()

        for item in res.get('items', []):
            status = item.get('snippet', {}).get('liveBroadcastContent')
            # Берем только если эфир идет СЕЙЧАС или скоро начнется
            if status in ['live', 'upcoming']:
                return item['id']['videoId']
    except Exception as e:
        print(f"⚠️ Ошибка YouTube API: {e}")
    return None

def get_nasa_image():
    default_img = "https://www.nasa.gov/wp-content/uploads/2023/03/fgs_stsci-01h072ykf6p2p68zvgq4ay79e0.png"
    if not NASA_API_KEY:
        return default_img
    try:
        res = requests.get(f"https://api.nasa.gov/planetary/apod?api_key={NASA_API_KEY}", timeout=10).json()
        return res.get('url') if res.get('media_type') == 'image' else default_img
    except Exception:
        return default_img

def run_radar():
    print("📡 [РАДАР] Инициализация сканирования...")
    if not TELEGRAM_TOKEN:
        print("❌ Не задан TELEGRAM_TOKEN!")
        return

    try:
        res = requests.get("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=10", timeout=30).json()
        launches = res.get('results', [])
    except Exception as e:
        print(f"❌ Ошибка связи с космодромом: {e}")
        return

    sent_ids = []
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            sent_ids = f.read().splitlines()

    for l in launches:
        l_id = str(l['id'])

        # Пропускаем, если уже постили
        if l_id in sent_ids:
            continue

        net = datetime.fromisoformat(l['net'].replace('Z', '+00:00'))
        diff = (net - datetime.now(timezone.utc)).total_seconds() / 60

        # ДИАГНОСТИКА: Печатаем всё, что видим в радиусе 12 часов
        if diff < 720:
            print(f"🔎 В поле зрения: {l['name']} (T-{int(diff)} мин)")

        # Безопасное извлечение описания (если mission == None, бот не упадет)
        mission = l.get('mission') or {}
        desc = mission.get('description') or ''

        # Мирный фильтр
        if any(w in (desc + l['name']).lower() for w in FORBIDDEN):
            print(f"🛑 Пропуск: {l['name']} (Военный объект)")
            continue

        # ОКНО ПУБЛИКАЦИИ: от 4 часов до старта до 30 минут после
        if -30 < diff < 240:
            prov = (l.get('launch_service_provider') or {}).get('name') or 'Неизвестно'
            rocket_name = ((l.get('rocket') or {}).get('configuration') or {}).get('name') or l['name']
            print(f"🎯 ЦЕЛЬ ЗАХВАЧЕНА: {l['name']}. Поиск трансляции...")

            # Поиск через YouTube API
            video_id = get_yt_live(f"{prov} {l['name']} live launch")

            # Резервный поиск в базе (если YouTube API не нашел)
            if not video_id and l.get('vidURLs'):
                for vid in l['vidURLs']:
                    url_v = vid.get('url', '')
                    if "youtube.com/watch?v=" in url_v:
                        video_id = url_v.split('v=')[-1].split('&')[0]
                        break
                    elif "youtu.be/" in url_v:
                        video_id = url_v.split('/')[-1].split('?')[0]
                        break

            if not video_id:
                print(f"🔇 Эфир для {l['name']} пока не обнаружен.")
                continue

            video_url = f"https://www.youtube.com/watch?v={video_id}"

            # Безопасный перевод + экранирование HTML
            prov_ru = html.escape(safe_translate(prov, prov))
            desc_ru = html.escape(safe_translate(desc, 'Научное исследование.'))
            rocket_safe = html.escape(rocket_name.upper())

            # ОФОРМЛЕНИЕ
            text = (
                f"📡 <b>РАДАР ПОЙМАЛ ЭФИР: {rocket_safe}</b>\n"
                f"─────────────────────\n\n"
                f"🏢 <b>Организатор:</b> {prov_ru}\n"
                f"📅 <b>Старт:</b> {net.strftime('%H:%M')} UTC\n\n"
                f"📖 <b>О МИССИИ:</b>\n{desc_ru}\n\n"
                f"🚀 <a href='https://t.me/vladislav_space'>Дневник юного космонавта</a>"
            )

            keyboard = {"inline_keyboard": [[{"text": "🍿 СМОТРЕТЬ ТРАНСЛЯЦИЮ", "url": video_url}]]}

            # Отправка с ВИДЕО-ЭКРАНОМ
            payload = {
                "chat_id": CHANNEL_NAME,
                "text": text,
                "parse_mode": "HTML",
                "reply_markup": json.dumps(keyboard),
                "link_preview_options": {
                    "url": video_url,
                    "show_above_text": True,   # Видео-плеер СВЕРХУ
                    "prefer_large_media": True # Большой размер
                }
            }

            try:
                r = requests.post(
                    f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
                    json=payload,
                    timeout=15
                )
            except Exception as e:
                print(f"❌ Ошибка сети при отправке в Telegram: {e}")
                continue

            if r.status_code == 200:
                with open(DB_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"{l_id}\n")
                sent_ids.append(l_id)
                print(f"✅ ПОСТ ОТПРАВЛЕН: {l['name']}")

                # 🟢 ШАГ 2: ПЕРЕДАЧА СИГНАЛА В МОЗГ МАРТИ
                try:
                    marty_url = "https://my-astro-bots.onrender.com/orion_uplink"
                    news_for_marty = f"📡 Радар: Обнаружена прямая трансляция запуска {rocket_name} (Миссия: {l['name']})"
                    requests.post(marty_url, json={"text": news_for_marty}, timeout=10)
                    print("📡 Сигнал радара передан Марти!")
                except Exception as e:
                    print(f"⚠️ Не удалось связаться с Марти: {e}")
            else:
                print(f"❌ Ошибка Telegram ({r.status_code}): {r.text}")

if __name__ == '__main__':
    run_radar()
