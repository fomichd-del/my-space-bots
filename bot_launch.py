import requests
import os
import random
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
DB_FILE         = "db_launch.txt"

# Ссылка на нового бота эксперта (Deep Linking для автозапуска)
EXPERT_LINK = "https://t.me/Marty_Help_Bot?start=channel_post"

translator = GoogleTranslator(source='auto', target='ru')

# 🐩 ПОЛНЫЙ СПИСОК СЕКРЕТОВ МАРТИ (51 ФАКТ)
MARTI_FACTS = [
    "В космосе абсолютная тишина, потому что там нет воздуха, чтобы передавать звуки.",
    "На Венере солнце встает на западе, а садится на востоке.",
    "Следы астронавтов на Луне останутся там минимум на 100 миллионов лет.",
    "Сатурн настолько легкий, что плавал бы в воде, если бы нашелся такой гигантский океан.",
    "Если два куска металла соприкоснутся в космосе, они спаяются навсегда. Это называется холодная сварка.",
    "На Юпитере и Сатурне идут дожди из настоящих алмазов.",
    "Солнце составляет 99.8% всей массы Солнечной системы.",
    "Один день на Венере длится дольше, чем целый земной год.",
    "Нейтронные звезды настолько плотные, что чайная ложка их вещества весила бы как гора Эверест.",
    "Свет от Солнца доходит до Земли за 8 минут и 20 секунд.",
    "Если бы вы могли доехать до ближайшей звезды на машине, это заняло бы 48 миллионов лет.",
    "У Сатурна больше всего спутников в нашей системе — целых 146!",
    "Гора Олимп на Марсе в три раза выше нашего Эвереста.",
    "Астронавты на МКС видят 16 закатов и 16 рассветов каждый день.",
    "Луна каждый год улетает от Земли примерно на 3.8 сантиметра.",
    "В космосе нельзя плакать — слезы не стекают вниз, а скапливаются в липкие шарики вокруг глаз.",
    "Космос пахнет жареным стейком, горячим металлом и сварочным дымом.",
    "Закат на Марсе — синего цвета.",
    "В нашей Галактике звезд больше, чем песчинок на всех пляжах Земли.",
    "Астронавты на МКС вырастают на пару сантиметров, потому что позвоночник в невесомости расправляется.",
    "Самый большой океан во Вселенной находится вокруг черной дыры — это облако водяного пара в 140 триллионов раз больше всей воды на Земле.",
    "Юпитер — это огромный шар из газа, на него невозможно приземлиться.",
    "Земля — единственная планета, названная не в честь древних богов.",
    "Первым живым существом на орбите была собака Лайка. Марти гордится её смелостью!",
    "На Луне нет ветра, поэтому флаги там висят на специальных Г-образных палках.",
    "Если бы вы крикнули в космосе, вас бы никто не услышал, даже если бы стоял рядом.",
    "Самая горячая планета — Венера, хотя Меркурий находится ближе к Солнцу.",
    "В центре Млечного Пути находится сверхмассивная черная дыра Стрелец А*.",
    "У Урана 27 спутников, и все они названы в честь героев Шекспира и Александра Поупа.",
    "Комета Галлея вернется к нам только в 2061 году. Ждем!",
    "Марсианская пыль очень мелкая и острая, как битое стекло.",
    "Марс красный, потому что его поверхность покрыта ржавчиной (оксидом железа).",
    "Нептуну требуется 165 земных лет, чтобы совершить один оборот вокруг Солнца.",
    "На Луне есть места, где температура падает до -240 градусов Цельсия.",
    "Скафандр НАСА стоит около 12 миллионов долларов, и 70% этой суммы — за рюкзак и пульт управления.",
    "У Земли есть 'вторая луна' — астероид Круитни, который вращается вокруг Солнца синхронно с нами.",
    "В космосе нет верха и низа, поэтому астронавты спят привязанными к стенам.",
    "Планета Плутон меньше, чем территория России.",
    "На Меркурии за один день можно увидеть два рассвета.",
    "Юпитер работает как 'космический пылесос', притягивая своей гравитацией опасные кометы и спасая Землю.",
    "Если наполнить стакан водой в космосе, вода не выльется, а выплывет огромным пузырем.",
    "Космический телескоп Джеймс Уэбб может 'видеть' тепло даже самого крошечного шмеля на расстоянии Луны.",
    "Астронавты на орбите используют специальный пылесос, чтобы стричь волосы.",
    "На Титане, спутнике Сатурна, такая плотная атмосфера, что человек мог бы летать, просто прикрепив крылья к рукам.",
    "Самая большая известная звезда — Стивенсон 2-18 — в 2150 раз больше нашего Солнца.",
    "Слово 'астронавт' происходит от греческих слов, означающих 'звездный моряк'.",
    "Если бы вы могли лететь со скоростью света, то пересекли бы всю Вселенную за 93 миллиарда лет.",
    "У Сатурна есть спутник Япет, который выглядит как черно-белый пельмень с высоким гребнем посередине.",
    "На МКС вода перерабатывается из всего: пота и даже дыхания астронавтов.",
    "В центре некоторых туманностей рождаются сотни новых планет прямо сейчас.",
    "Самый старый свет во Вселенной — реликтовое излучение — возник спустя 380 тысяч лет после Большого взрыва."
]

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

def get_youtube_live(query):
    if not YOUTUBE_API_KEY:
        return None
    try:
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "eventType": "live",
            "type": "video",
            "q": query,
            "key": YOUTUBE_API_KEY
        }
        res = requests.get(url, params=params, timeout=10).json()
        if res.get('items'):
            return f"https://www.youtube.com/watch?v={res['items'][0]['id']['videoId']}"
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

def main():
    print("🚀 [ЦУП] Анализ предстоящих миссий...")
    if not TELEGRAM_TOKEN:
        print("❌ Не задан TELEGRAM_TOKEN!")
        return

    try:
        res = requests.get("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=10", timeout=30).json()
        launches = res.get('results', [])
    except Exception as e:
        print(f"❌ Ошибка связи с API запусков: {e}")
        return

    now = datetime.now(timezone.utc)
    sent_ids = []
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            sent_ids = f.read().splitlines()

    for l in launches:
        net = datetime.fromisoformat(l['net'].replace('Z', '+00:00'))
        diff = (net - now).total_seconds() / 60
        m_type = "final" if diff < 70 else "early"
        m_key = f"{l['id']}_{m_type}"

        if 0 < diff < 1445 and m_key not in sent_ids:
            status = "ФИНАЛЬНЫЙ ОТСЧЕТ (1 ЧАС)" if diff < 70 else "ГОТОВНОСТЬ 24 ЧАСА"
            prov = (l.get('launch_service_provider') or {}).get('name') or 'Неизвестно'
            location = ((l.get('pad') or {}).get('location') or {}).get('name') or 'Неизвестно'
            mission = l.get('mission') or {}
            clean_mission = mission.get('description') or 'Научный запуск.'

            # Умный поиск видео
            video_url = get_youtube_live(f"{prov} {l['name']} launch")
            if not video_url and l.get('vidURLs'):
                db_link = l['vidURLs'][0].get('url', '')
                if db_link and "channel" not in db_link and "/c/" not in db_link:
                    video_url = db_link

            # Создание кнопки, если ссылка найдена
            reply_markup = None
            if video_url:
                reply_markup = {
                    "inline_keyboard": [[
                        {"text": "🍿 СМОТРЕТЬ ТРАНСЛЯЦИЮ", "url": video_url}
                    ]]
                }

            img = l.get('image') or get_nasa_image()

            # Безопасный перевод + экранирование HTML
            prov_ru = html.escape(safe_translate(prov, prov))
            mission_ru = html.escape(safe_translate(clean_mission, 'Научный запуск.'))
            launch_name = html.escape(l['name'].upper())
            location_safe = html.escape(location)
            fact_text = random.choice(MARTI_FACTS)

            # Обрезаем описание, если весь текст превышает лимит Telegram (1024 символа для sendPhoto)
            if len(mission_ru) > 300:
                mission_ru = mission_ru[:297] + "..."

            caption = (
                f"🚀 <b>{status}: {launch_name}</b>\n"
                f"─────────────────────\n\n"
                f"🏢 <b>Организатор:</b> {prov_ru}\n"
                f"⏰ <b>Старт:</b> через {int(diff // 60)}ч {int(diff % 60)}мин\n"
                f"📍 <b>Локация:</b> {location_safe}\n\n"
                f"📖 <b>О МИССИИ:</b>\n{mission_ru}\n\n"
                f"─────────────────────\n"
                f"🤖 <b>ИНТЕРЕСНО УЗНАТЬ ПОДРОБНОСТИ?</b>\n"
                f"👉 <a href='{EXPERT_LINK}'><b>«Пилоты! У нас есть свой бортовой ИИ — Марти! 🐾 Заходите к нему в чат, чтобы растить своего кибер-питомца, генерировать картинки и получать вечернюю секретную сводку новостей прямо в личку</b></a>\n"
                f"─────────────────────\n\n"
                f"🐩 <b>СЕКРЕТ ОТ МАРТИ:</b>\n<i>{fact_text}</i>\n\n"
                f"🚀 <a href='https://t.me/vladislav_space'>Дневник юного космонавта</a>"
            )

            payload = {
                "chat_id": CHANNEL_NAME,
                "photo": img,
                "caption": caption,
                "parse_mode": "HTML"
            }

            if reply_markup:
                payload["reply_markup"] = json.dumps(reply_markup)

            try:
                r = requests.post(
                    f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto",
                    json=payload,
                    timeout=15
                )
            except Exception as e:
                print(f"❌ Ошибка сети при отправке в Telegram: {e}")
                continue

            if r.status_code == 200:
                with open(DB_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"{m_key}\n")
                print(f"✅ Успешно отправлено: {l['name']}")

                # 🟢 ШАГ 2: ПЕРЕДАЧА СИГНАЛА В МОЗГ МАРТИ
                try:
                    marty_url = "https://my-astro-bots.onrender.com/orion_uplink"
                    news_for_marty = f"🚀 Готовится запуск: {l['name']}\n📅 Старт через {int(diff // 60)}ч. Организатор: {prov}.\n📖 {clean_mission}"
                    requests.post(marty_url, json={"text": news_for_marty}, timeout=10)
                    print("📡 Сигнал о запуске передан Марти!")
                except Exception as e:
                    print(f"⚠️ Не удалось связаться с Марти: {e}")

                break
            else:
                print(f"❌ Ошибка Telegram ({r.status_code}): {r.text}")

if __name__ == '__main__':
    main()
