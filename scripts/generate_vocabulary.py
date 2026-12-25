"""One-time generator for the bundled Ai.Saule vocabulary dataset."""

import json
import os
import time
import uuid
from pathlib import Path

import httpx
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env.local")

CATEGORIES = {
    "СӘЛЕМДЕСУ": [
        "Сәлем!", "Сәлеметсіз бе!", "Қайырлы таң!", "Қайырлы күн!", "Қайырлы кеш!",
        "Қош келдіңіз!", "Қалайсыз?", "Жақсымын, рақмет.", "Танысқаныма қуаныштымын.", "Көріскенше!",
        "Ертең кездесеміз.", "Сау болыңыз!", "Қош болыңыз!", "Аман-есенсіз бе?", "Күніңіз сәтті өтсін!",
        "Жақсы демалыс тілеймін!", "Атыңыз кім?", "Менің атым...", "Сіз қайдан келдіңіз?", "Мен шетелден келдім.",
        "Қазақша сөйлейсіз бе?", "Аздап сөйлеймін.", "Қайта айтыңызшы.", "Баяуырақ сөйлеңізші.", "Түсінбедім.",
        "Түсіндім.", "Бұл нені білдіреді?", "Қалай жазылады?", "Дұрыс айттым ба?", "Маған көмектесіңізші.",
    ],
    "ӘДЕПТІ СӨЗДЕР": [
        "Рақмет!", "Көп рақмет!", "Өтінемін.", "Оқасы жоқ.", "Кешіріңіз.",
        "Ғафу етіңіз.", "Рұқсат па?", "Кіруге бола ма?", "Шығуға бола ма?", "Көмектесе аласыз ба?",
        "Әрине.", "Жарайды.", "Мақұл.", "Иә.", "Жоқ.",
        "Мүмкін.", "Білмеймін.", "Күте тұрыңызшы.", "Бір минут.", "Асықпаңыз.",
        "Тағы бір рет көрсетіңізші.", "Мәселе жоқ.", "Уайымдамаңыз.", "Құттықтаймын!", "Сәттілік!",
        "Ас болсын!", "Деніңіз сау болсын!", "Жолыңыз болсын!", "Қуаныштымын.", "Өкінішке қарай.",
    ],
    "АДАМДАР": [
        "адам", "студент", "оқытушы", "мұғалім", "дос",
        "құрбы", "топтас", "көрші", "отбасы", "әке",
        "ана", "ата", "әже", "аға", "әпке",
        "іні", "қарындас", "сіңлі", "бала", "қыз",
        "ұл", "ер адам", "әйел адам", "қонақ", "қызметкер",
        "дәрігер", "жүргізуші", "сатушы", "күзетші", "аудармашы",
    ],
    "УНИВЕРСИТЕТ": [
        "университет", "факультет", "кафедра", "деканат", "сабақ",
        "дәріс", "семинар", "емтихан", "тест", "тапсырма",
        "үй тапсырмасы", "баға", "кесте", "үзіліс", "аудитория",
        "кітап", "дәптер", "қалам", "компьютер", "интернет",
        "кітапхана", "зертхана", "жатақхана", "асхана", "спортзал",
        "студенттік билет", "құжат", "анықтама", "өтініш", "оқу жылы",
    ],
    "ОРЫН ЖӘНЕ БАҒЫТ": [
        "мұнда", "онда", "ана жерде", "оң жақ", "сол жақ",
        "алды", "арты", "іші", "сырты", "жоғары",
        "төмен", "жақын", "алыс", "мекенжай", "көше",
        "ғимарат", "қабат", "бөлме", "есік", "терезе",
        "баспалдақ", "лифт", "дәретхана", "қонақүй", "дүкен",
        "дәріхана", "аурухана", "банк", "пошта", "саябақ",
    ],
    "ТАҒАМ ЖӘНЕ САУДА": [
        "су", "шай", "кофе", "сүт", "нан",
        "ет", "тауық еті", "күріш", "сорпа", "салат",
        "жеміс", "көкөніс", "алма", "қант", "тұз",
        "таңғы ас", "түскі ас", "кешкі ас", "мәзір", "тағам",
        "дәмді", "ыстық", "суық", "Қарным ашты.", "Шөлдедім.",
        "Не жейсіз?", "Бағасы қанша?", "Карта қабылдайсыз ба?", "Қолма-қол төлеймін.", "Шотты беріңізші.",
    ],
    "КӨЛІК": [
        "автобус", "пойыз", "ұшақ", "такси", "велосипед",
        "метро", "билет", "жол", "бағыт", "аялдама",
        "вокзал", "әуежай", "станса", "көлік", "бағдаршам",
        "Қай автобус барады?", "Келесі аялдама қандай?", "Осы жерден түсемін.", "Жолақы қанша?", "Билет қайдан аламын?",
        "Орталыққа қалай барамын?", "Жолды көрсетіңізші.", "Мен адасып қалдым.", "Қанша уақыт жүреміз?", "Қашан келеді?",
        "Қашан кетеді?", "Бос орын бар ма?", "кіреберіс", "шығаберіс", "Тоқтаңызшы.",
    ],
    "УАҚЫТ": [
        "бүгін", "ертең", "кеше", "қазір", "кейін",
        "ерте", "кеш", "таңертең", "түсте", "кешке",
        "түнде", "сағат", "минут", "күн", "апта",
        "ай", "жыл", "дүйсенбі", "сейсенбі", "сәрсенбі",
        "бейсенбі", "жұма", "сенбі", "жексенбі", "Сағат неше?",
        "Сағат бір болды.", "Қашан басталады?", "Қашан аяқталады?", "Бүгін боссыз ба?", "Ертең кездесеміз бе?",
    ],
    "ДЕНСАУЛЫҚ": [
        "денсаулық", "ауру", "ауырсыну", "бас", "көз",
        "құлақ", "тамақ ауруы", "қол", "аяқ", "іш",
        "арқа", "қызу", "дәрі", "рецепт", "жедел жәрдем",
        "Маған дәрігер керек.", "Өзімді нашар сезініп тұрмын.", "Басым ауырып тұр.", "Ішім ауырып тұр.", "Дене қызуым көтерілді.",
        "Аллергиям бар.", "Жарақат алдым.", "Қауіпті!", "Көмектесіңіз!", "Полиция шақырыңыз!",
        "Жедел жәрдем шақырыңыз!", "Қай жеріңіз ауырады?", "Дәріхана қайда?", "Бұл дәріні қалай ішемін?", "Тезірек келіңізші.",
    ],
    "КҮНДЕЛІКТІ ӘРЕКЕТ": [
        "үй", "жұмыс", "демалыс", "ұйықтау", "ояну",
        "тұру", "отыру", "жүру", "келу", "кету",
        "кіру", "шығу", "оқу", "жазу", "айту",
        "тыңдау", "көру", "сұрау", "жауап беру", "алу",
        "беру", "ашу", "жабу", "күту", "бастау",
        "аяқтау", "іздеу", "табу", "ұнату", "үйрену",
    ],
}

# A reviewed English meaning is stored for every Kazakh entry.  Translating
# isolated Kazakh words directly caused severe sense errors (for example,
# "айту" became "Telugu" and "сұрау" became a celebrity's name).  English is
# used here only as a disambiguating pivot; the Kazakh text remains canonical.
ENGLISH = {
    "СӘЛЕМДЕСУ": [
        "Hello!", "Hello!", "Good morning!", "Good afternoon!", "Good evening!",
        "Welcome!", "How are you?", "I am fine, thank you.", "Nice to meet you.", "See you!",
        "See you tomorrow.", "Goodbye!", "Goodbye!", "Are you well?", "Have a nice day!",
        "Have a nice weekend!", "What is your name?", "My name is...", "Where are you from?", "I came from abroad.",
        "Do you speak Kazakh?", "I speak a little.", "Please say it again.", "Please speak more slowly.", "I did not understand.",
        "I understood.", "What does this mean?", "How is it written?", "Did I say it correctly?", "Please help me.",
    ],
    "ӘДЕПТІ СӨЗДЕР": [
        "Thank you!", "Thank you very much!", "Please.", "You are welcome.", "Excuse me.",
        "Pardon me.", "May I?", "May I come in?", "May I go out?", "Can you help me?",
        "Of course.", "All right.", "Agreed.", "Yes.", "No.",
        "Maybe.", "I do not know.", "Please wait.", "One minute.", "Do not hurry.",
        "Please show me once more.", "No problem.", "Do not worry.", "Congratulations!", "Good luck!",
        "Enjoy your meal!", "Bless you!", "Have a safe journey!", "I am glad.", "Unfortunately.",
    ],
    "АДАМДАР": [
        "person", "student", "university lecturer", "school teacher", "friend",
        "female friend", "classmate", "neighbor", "family", "father",
        "mother", "grandfather", "grandmother", "older brother", "older sister",
        "younger brother", "younger sister", "younger sister", "child", "girl",
        "boy", "man", "woman", "guest", "employee",
        "doctor", "driver", "salesperson", "security guard", "translator",
    ],
    "УНИВЕРСИТЕТ": [
        "university", "faculty", "academic department", "dean's office", "class",
        "lecture", "seminar", "exam", "test", "assignment",
        "homework", "grade", "schedule", "break", "classroom",
        "book", "notebook", "pen", "computer", "internet",
        "library", "laboratory", "student dormitory", "cafeteria", "sports hall",
        "student ID card", "document", "official certificate", "application form", "academic year",
    ],
    "ОРЫН ЖӘНЕ БАҒЫТ": [
        "here", "there", "over there", "right side", "left side",
        "front", "back", "inside", "outside", "up",
        "down", "near", "far", "address", "street",
        "building", "floor", "room", "door", "window",
        "stairs", "elevator", "toilet", "hotel", "shop",
        "pharmacy", "hospital", "bank", "post office", "park",
    ],
    "ТАҒАМ ЖӘНЕ САУДА": [
        "water", "tea", "coffee", "milk", "bread",
        "meat", "chicken meat", "rice", "soup", "salad",
        "fruit", "vegetables", "apple", "sugar", "salt",
        "breakfast", "lunch", "dinner", "menu", "food",
        "delicious", "hot", "cold", "I am hungry.", "I am thirsty.",
        "What will you eat?", "How much does it cost?", "Do you accept cards?", "I will pay in cash.", "Please bring the bill.",
    ],
    "КӨЛІК": [
        "bus", "train", "airplane", "taxi", "bicycle",
        "metro", "ticket", "road", "route", "bus stop",
        "railway station", "airport", "station", "vehicle", "traffic light",
        "Which bus goes there?", "What is the next stop?", "I will get off here.", "How much is the fare?", "Where can I buy a ticket?",
        "How do I get to the city center?", "Please show me the way.", "I am lost.", "How long will the journey take?", "When will it arrive?",
        "When will it depart?", "Is there a free seat?", "entrance", "exit", "Please stop.",
    ],
    "УАҚЫТ": [
        "today", "tomorrow", "yesterday", "now", "later",
        "early", "late", "in the morning", "at noon", "in the evening",
        "at night", "hour", "minute", "day", "week",
        "month", "year", "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday", "What time is it?",
        "It is one o'clock.", "When does it start?", "When does it end?", "Are you free today?", "Shall we meet tomorrow?",
    ],
    "ДЕНСАУЛЫҚ": [
        "health", "illness", "pain", "head", "eye",
        "ear", "sore throat", "hand", "leg", "stomach",
        "back", "fever", "medicine", "prescription", "ambulance",
        "I need a doctor.", "I feel unwell.", "I have a headache.", "I have a stomachache.", "I have a fever.",
        "I have an allergy.", "I am injured.", "Danger!", "Help!", "Call the police!",
        "Call an ambulance!", "Where does it hurt?", "Where is the pharmacy?", "How should I take this medicine?", "Please come quickly.",
    ],
    "КҮНДЕЛІКТІ ӘРЕКЕТ": [
        "home", "work", "rest", "to sleep", "to wake up",
        "to stand up", "to sit", "to walk", "to come", "to leave",
        "to enter", "to go out", "to study", "to write", "to say",
        "to listen", "to see", "to ask", "to answer", "to take",
        "to give", "to open", "to close", "to wait", "to start",
        "to finish", "to search", "to find", "to like", "to learn",
    ],
}

TARGET_GROUPS = [
    ["en", "tk", "prs", "ps", "be", "hu", "ky"],
    ["zh-Hans", "mn-Cyrl", "ur", "ru", "tr", "uz", "uk"],
]
APP_CODE = {"zh-Hans": "zh-CN", "mn-Cyrl": "mn"}

# The final category consists almost entirely of short polysemous verbs.  These
# forms were reviewed explicitly instead of trusting context-free MT output.
DAILY_ACTION_TRANSLATIONS = {
    "tk": ["öý", "iş", "dynç alyş", "uklamak", "oýanmak", "turmak", "oturmak", "ýöremek", "gelmek", "gitmek", "girmek", "çykmak", "okamak", "ýazmak", "aýtmak", "diňlemek", "görmek", "soramak", "jogap bermek", "almak", "bermek", "açmak", "ýapmak", "garaşmak", "başlamak", "tamamlamak", "gözlemek", "tapmak", "halamak", "öwrenmek"],
    "prs": ["خانه", "کار", "استراحت", "خوابیدن", "بیدار شدن", "ایستادن", "نشستن", "راه رفتن", "آمدن", "رفتن", "وارد شدن", "بیرون رفتن", "درس خواندن", "نوشتن", "گفتن", "گوش دادن", "دیدن", "پرسیدن", "پاسخ دادن", "گرفتن", "دادن", "باز کردن", "بستن", "منتظر ماندن", "شروع کردن", "تمام کردن", "جستجو کردن", "پیدا کردن", "دوست داشتن", "یاد گرفتن"],
    "ps": ["کور", "کار", "استراحت", "ویده کېدل", "ویښېدل", "درېدل", "کښېناستل", "ګرځېدل", "راتلل", "تلل", "ننوتل", "وتل", "زده کړه", "لیکل", "ویل", "اورېدل", "لیدل", "پوښتل", "ځواب ورکول", "اخیستل", "ورکول", "خلاصول", "تړل", "انتظار کول", "پیل کول", "پای ته رسول", "لټول", "موندل", "خوښول", "زده کول"],
    "be": ["дом", "праца", "адпачынак", "спаць", "прачынацца", "уставаць", "сядзець", "хадзіць", "прыходзіць", "сыходзіць", "уваходзіць", "выходзіць", "вучыцца", "пісаць", "казаць", "слухаць", "бачыць", "пытацца", "адказваць", "браць", "даваць", "адкрываць", "закрываць", "чакаць", "пачынаць", "заканчваць", "шукаць", "знаходзіць", "падабацца", "вучыцца"],
    "hu": ["otthon", "munka", "pihenés", "aludni", "felébredni", "felállni", "ülni", "sétálni", "jönni", "elmenni", "belépni", "kimenni", "tanulni", "írni", "mondani", "hallgatni", "látni", "kérdezni", "válaszolni", "elvenni", "adni", "kinyitni", "bezárni", "várni", "elkezdeni", "befejezni", "keresni", "megtalálni", "kedvelni", "megtanulni"],
    "ky": ["үй", "иш", "эс алуу", "уктоо", "ойгонуу", "туруу", "отуруу", "басуу", "келүү", "кетүү", "кирүү", "чыгуу", "окуу", "жазуу", "айтуу", "угуу", "көрүү", "суроо", "жооп берүү", "алуу", "берүү", "ачуу", "жабуу", "күтүү", "баштоо", "аяктоо", "издөө", "табуу", "жактыруу", "үйрөнүү"],
    "zh-CN": ["家", "工作", "休息", "睡觉", "醒来", "站起来", "坐", "走路", "来", "离开", "进入", "出去", "学习", "写", "说", "听", "看", "问", "回答", "拿", "给", "打开", "关闭", "等待", "开始", "完成", "搜索", "找到", "喜欢", "学习"],
    "mn": ["гэр", "ажил", "амралт", "унтах", "сэрэх", "босох", "суух", "алхах", "ирэх", "явах", "орох", "гарах", "сурах", "бичих", "хэлэх", "сонсох", "харах", "асуух", "хариулах", "авах", "өгөх", "нээх", "хаах", "хүлээх", "эхлэх", "дуусгах", "хайх", "олох", "дуртай байх", "сурах"],
    "ur": ["گھر", "کام", "آرام", "سونا", "جاگنا", "کھڑا ہونا", "بیٹھنا", "چلنا", "آنا", "جانا", "داخل ہونا", "باہر جانا", "پڑھنا", "لکھنا", "کہنا", "سننا", "دیکھنا", "پوچھنا", "جواب دینا", "لینا", "دینا", "کھولنا", "بند کرنا", "انتظار کرنا", "شروع کرنا", "ختم کرنا", "تلاش کرنا", "ملنا", "پسند کرنا", "سیکھنا"],
    "ru": ["дом", "работа", "отдых", "спать", "просыпаться", "вставать", "сидеть", "ходить", "приходить", "уходить", "входить", "выходить", "учиться", "писать", "говорить", "слушать", "видеть", "спрашивать", "отвечать", "брать", "давать", "открывать", "закрывать", "ждать", "начинать", "заканчивать", "искать", "находить", "нравиться", "учиться"],
    "tr": ["ev", "iş", "dinlenme", "uyumak", "uyanmak", "ayağa kalkmak", "oturmak", "yürümek", "gelmek", "gitmek", "girmek", "çıkmak", "okumak", "yazmak", "söylemek", "dinlemek", "görmek", "sormak", "cevap vermek", "almak", "vermek", "açmak", "kapatmak", "beklemek", "başlamak", "bitirmek", "aramak", "bulmak", "beğenmek", "öğrenmek"],
    "uz": ["uy", "ish", "dam olish", "uxlamoq", "uyg'onmoq", "turmoq", "o'tirmoq", "yurmoq", "kelmoq", "ketmoq", "kirmoq", "chiqmoq", "o'qimoq", "yozmoq", "aytmoq", "tinglamoq", "ko'rmoq", "so'ramoq", "javob bermoq", "olmoq", "bermoq", "ochmoq", "yopmoq", "kutmoq", "boshlamoq", "tugatmoq", "qidirmoq", "topmoq", "yoqtirmoq", "o'rganmoq"],
    "uk": ["дім", "робота", "відпочинок", "спати", "прокидатися", "вставати", "сидіти", "ходити", "приходити", "йти", "входити", "виходити", "вчитися", "писати", "говорити", "слухати", "бачити", "питати", "відповідати", "брати", "давати", "відкривати", "закривати", "чекати", "починати", "закінчувати", "шукати", "знаходити", "подобатися", "вчитися"],
}

REVIEWED_OVERRIDES = {
    14: {"ru": "Как поживаете?", "tr": "Nasılsınız?", "uz": "Yaxshimisiz?"},
    57: {"ru": "Будьте здоровы!", "tr": "Sağlıklı olun!", "uz": "Sog' bo'ling!"},
    82: {"ru": "мужчина", "tr": "erkek", "uz": "erkak", "uk": "чоловік", "be": "мужчына"},
    87: {"ru": "водитель"},
    90: {"ru": "переводчик"},
    92: {"ru": "факультет", "tr": "fakülte", "uz": "fakultet"},
    93: {"ru": "кафедра", "tr": "akademik bölüm", "uz": "kafedra"},
    100: {"ru": "задание", "tr": "ödev", "uz": "topshiriq"},
    118: {"ru": "справка", "tr": "resmî belge", "uz": "ma'lumotnoma"},
    119: {"ru": "заявление", "tr": "başvuru", "uz": "ariza"},
    116: {"ky": "студенттик күбөлүк"},
    121: {"ru": "здесь", "tr": "burada", "uz": "bu yerda"},
    126: {"ru": "передняя сторона", "tr": "ön taraf", "uz": "old tomon"},
    127: {"ru": "задняя сторона", "tr": "arka tomon", "uz": "orqa tomon"},
    137: {"ru": "этаж", "tr": "kat", "uz": "qavat"},
    163: {"tk": "alma", "prs": "سیب", "ps": "مڼه", "be": "яблык", "hu": "alma", "ky": "алма", "zh-CN": "苹果", "mn": "алим", "ur": "سیب", "ru": "яблоко", "tr": "elma", "uz": "olma", "uk": "яблуко"},
    203: {"ru": "Я заблудился.", "tr": "Kayboldum.", "uz": "Men adashib qoldim."},
    210: {"ru": "Остановитесь, пожалуйста.", "tr": "Lütfen durun.", "uz": "Iltimos, to'xtang."},
    216: {"ru": "рано"},
    251: {"ru": "спина", "tr": "sırt", "uz": "orqa"},
    253: {"ru": "лекарство", "tr": "ilaç", "uz": "dori"},
}


def translate_batch(
    client: httpx.Client, texts: list[str], targets: list[str], source_language: str
) -> list[dict[str, str]]:
    endpoint = os.environ["AZURE_TRANSLATOR_ENDPOINT"].rstrip("/")
    headers = {
        "Content-Type": "application/json",
        "Ocp-Apim-Subscription-Key": os.environ["AZURE_TRANSLATOR_KEY"],
        "X-ClientTraceId": str(uuid.uuid4()),
    }
    region = os.getenv("AZURE_TRANSLATOR_REGION", "").strip()
    if region:
        headers["Ocp-Apim-Subscription-Region"] = region
    params = [("api-version", "3.0"), ("from", source_language), *[("to", target) for target in targets]]
    for attempt in range(8):
        response = client.post(
            f"{endpoint}/translator/text/v3.0/translate",
            params=params,
            headers=headers,
            json=[{"Text": text} for text in texts],
        )
        if response.status_code != 429:
            break
        retry_after = response.headers.get("Retry-After", "5")
        try:
            delay = min(max(float(retry_after), 2.0), 15.0)
        except ValueError:
            delay = 5.0
        print(f"Translator rate limit; retrying in {delay:g}s ({attempt + 1}/8)")
        time.sleep(delay)
    response.raise_for_status()
    return [
        {APP_CODE.get(item["to"], item["to"]): item["text"] for item in result["translations"]}
        for result in response.json()
    ]


def main() -> None:
    source = [(category, text) for category, texts in CATEGORIES.items() for text in texts]
    english = [text for texts in ENGLISH.values() for text in texts]
    assert len(source) == 300, f"Expected 300 entries, got {len(source)}"
    assert list(CATEGORIES) == list(ENGLISH), "Kazakh and English category order must match"
    assert all(len(CATEGORIES[key]) == len(ENGLISH[key]) for key in CATEGORIES)
    assert len(english) == len(source)
    assert len({text.casefold() for _, text in source}) == 300, "Vocabulary entries must be unique"

    entries = [
        {
            "id": index + 1,
            "category": category,
            "kazakh": text,
            "translations": {"kk": text, "en": english[index]},
        }
        for index, (category, text) in enumerate(source)
    ]
    with httpx.Client(timeout=60.0) as client:
        for start in range(0, len(entries), 20):
            chunk = entries[start:start + 20]
            texts = english[start:start + len(chunk)]
            for targets in TARGET_GROUPS:
                targets = [target for target in targets if target != "en"]
                translated = translate_batch(client, texts, targets, "en")
                for entry, result in zip(chunk, translated, strict=True):
                    entry["translations"].update(result)
                time.sleep(1.0)

    required = {"kk", "en", "tk", "prs", "ps", "be", "hu", "ky", "zh-CN", "mn", "ur", "ru", "tr", "uz", "uk"}
    assert all(set(entry["translations"]) == required for entry in entries)
    assert set(DAILY_ACTION_TRANSLATIONS) == required - {"kk", "en"}
    assert all(len(values) == 30 for values in DAILY_ACTION_TRANSLATIONS.values())
    for offset, entry in enumerate(entries[270:]):
        for language, values in DAILY_ACTION_TRANSLATIONS.items():
            entry["translations"][language] = values[offset]
    for entry_id, translations in REVIEWED_OVERRIDES.items():
        entries[entry_id - 1]["translations"].update(translations)
    output = ROOT / "app" / "data" / "daily-vocabulary.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(entries, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Generated {len(entries)} static entries at {output}")


if __name__ == "__main__":
    main()
