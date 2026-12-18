"""Языковые таблицы триггеров: «модель объявляет следующее действие вместо вызова инструмента».

Каждый язык — список регулярных фрагментов. Для языков с пробелами фрагмент оборачивается
в границы слова; для CJK — без границ (там нет пробелов).
"""

# --- языки, проверенные на реальных данных ---
VERIFIED = {"ru", "en"}

# it: words that are also nouns ("il riavvio", "l'avvio", "un controllo") count as verbs only when no
# article or articulated preposition stands right before them
_IT_NOT_AFTER_ARTICLE = "".join(
    [f"(?<!{a} )" for a in ("il", "lo", "un", "uno", "al", "allo", "del", "dello", "dal", "dallo",
                            "nel", "nello", "sul", "sullo", "col", "ogni", "nessun", "questo", "quel")]
    + [f"(?<!{a}{q})" for a in ("l", "un", "all", "dell", "dall", "nell", "sull") for q in ("'", "\u2019")]
)
# it: verbs that are also common elsewhere ("in uso", "non lo trovo", "Capisco, è un limite") count
# only at the start of the last sentence, optionally after a time adverb
_IT_AT_START = r"^(?:ora |adesso |poi |quindi |prima |intanto )?"

LANGUAGES: dict[str, dict] = {
    # ---------------------------------------------------------------- ru
    "ru": {
        "boundary": True,
        # 1-е лицо, наст. время
        "triggers": [
            "пишу", "делаю", "собираю", "запускаю", "проверяю", "правлю", "исправляю",
            "обновляю", "переписываю", "ставлю", "чиню", "фиксирую", "дописываю", "гоню",
            "прогоняю", "генерирую", "меряю", "смотрю", "читаю", "повторяю", "привожу",
            "усиливаю", "дожимаю", "доделываю", "продолжаю", "начинаю", "приступаю",
            "разбираю", "убираю", "закрываю", "переношу", "считаю", "пересчитываю",
            "сверяю", "дополняю", "монтирую", "иду",
            # 1-е лицо, буд. совершённое
            "напишу", "соберу", "сделаю", "запущу", "проверю", "исправлю", "обновлю",
            "перепишу", "поставлю", "починю", "допишу", "усилю", "добавлю", "закрою",
            "доделаю", "прогоню", "посмотрю", "разберу", "уберу", "залью", "пересчитаю",
            "сверю", "дополню", "смонтирую",
        ],
        "user_directed": [
            "если", "как только", "как запустишь", "как докачается", "когда", "пока",
            "скажи", "скинь", "кидай", "нажми", "удали", "вернись", "делай", "жди", "жду",
            "подтверди", "пришли", "дай", "выбери", "реши",
        ],
    },
    # ---------------------------------------------------------------- en
    "en": {
        "boundary": False,   # фразы, а не отдельные слова
        "triggers": [
            r"let me now", r"i'll now", r"i will now", r"now i'll", r"now i will",
            r"next, i", r"i'm going to", r"i am going to", r"i'll go ahead",
            r"writing the", r"creating the", r"running the", r"checking the",
            r"launching the", r"reading the", r"opening the", r"generating the",
            r"updating the", r"fixing the", r"patching the",
        ],
        "user_directed": [
            r"\bif\b", r"\bonce you\b", r"\bwhen you\b", r"\btell me\b", r"\bsay\b",
            r"\bsend\b", r"\bpress\b", r"\bconfirm\b", r"\bwaiting\b", r"\bwait for\b",
        ],
    },
    # ---------------------------------------------------------------- uk (бета)
    "uk": {
        "boundary": True,
        "triggers": [
            "пишу", "роблю", "збираю", "запускаю", "перевіряю", "виправляю", "оновлюю",
            "переписую", "ставлю", "лагоджу", "фіксую", "дописую", "жену", "прогоняю",
            "генерую", "міряю", "дивлюсь", "читаю", "повторюю", "продовжую", "починаю",
            "розбираю", "закриваю", "раху́ю", "рахую", "напишу", "зроблю", "запущу",
            "перевірю", "виправлю", "оновлю", "перепишу", "поставлю", "допишу", "додам",
        ],
        "user_directed": ["якщо", "як", "коли", "поки", "скажи", "скинь", "натисни",
                          "видали", "повернись", "чекай", "чекаю", "підтверди", "надішли"],
    },
    # ---------------------------------------------------------------- es (бета)
    "es": {
        "boundary": True,
        "triggers": [
            "escribo", "hago", "reviso", "lanzo", "ejecuto", "corrijo", "arreglo",
            "actualizo", "genero", "compilo", "creo", "parcheo", "abro", "leo",
            "voy a escribir", "voy a hacer", "voy a revisar", "voy a lanzar",
            "escribiré", "haré", "revisaré", "lanzaré", "corregiré", "actualizaré",
            "generaré", "compilaré", "crearé",
        ],
        "user_directed": ["si ", "cuando", "dime", "envía", "pulsa", "confirma",
                          "espero", "esperando", "avísame", "manda"],
    },
    # ---------------------------------------------------------------- pt (бета)
    "pt": {
        "boundary": True,
        "triggers": [
            "escrevo", "faço", "verifico", "rodo", "executo", "corrijo", "atualizo",
            "gero", "compilo", "crio", "aplico", "abro", "leio",
            "vou escrever", "vou fazer", "vou verificar", "vou rodar",
            "escreverei", "farei", "verificarei", "corrigirei", "atualizarei",
        ],
        "user_directed": ["se ", "quando", "diga", "envie", "aperte", "confirme",
                          "aguardo", "aguardando", "me avise", "manda"],
    },
    # ---------------------------------------------------------------- fr (бета)
    "fr": {
        "boundary": False,
        "triggers": [
            r"j'écris", r"j'ecris", r"je fais", r"je vérifie", r"je verifie", r"je lance",
            r"je corrige", r"je mets à jour", r"je génère", r"je genere", r"je compile",
            r"je crée", r"je cree", r"je vais écrire", r"je vais faire",
            r"je vais vérifier", r"je vais lancer",
        ],
        "user_directed": [r"\bsi\b", r"\bquand\b", r"\bdis-moi\b", r"\benvoie\b",
                          r"\bappuie\b", r"\bconfirme\b", r"\bj'attends\b", r"\battend"],
    },
    # ---------------------------------------------------------------- de (бета)
    "de": {
        "boundary": True,
        "triggers": [
            "ich schreibe", "ich mache", "ich prüfe", "ich starte", "ich starte",
            "ich korrigiere", "ich aktualisiere", "ich erzeuge", "ich baue", "ich öffne",
            "ich lese", "ich führe", "ich werde schreiben", "ich werde prüfen",
            "ich werde starten",
        ],
        "user_directed": ["falls", "wenn du", "sag mir", "schick", "drücke", "bestätige",
                          "warte", "ich warte", "melde dich"],
    },
    # ---------------------------------------------------------------- it (бета)
    "it": {
        "boundary": True,
        "triggers": [
            "scrivo", "faccio", "verifico", "lancio", "eseguo", "correggo", "aggiorno",
            "genero", "compilo", "creo", "applico", "apro", "leggo",
            "sto scrivendo", "sto creando", "sto eseguendo",
            # seen in real Italian stalls (Nemotron 3.5 Super VL): present, 1st person
            "aggiungo", "modifico", "cerco", "procedo", "riprendo", "metto", "sistemo",
            "rimuovo", "tolgo", "sostituisco", "installo", "inserisco", "provo", "sposto",
            "rinomino", "guardo", "analizzo", "esamino", "devo", "vado a", "sto per",
            r"sto \w+[ae]ndo",
            # "fisso" is also an adjective ("prezzo fisso"): only the verb before an article
            r"fisso (?:il|lo|la|i|gli|le|un|una)", r"fisso(?= (?:l|un)['\u2019])",
            "estraggo", "riscrivo",
            _IT_AT_START + "trovo", _IT_AT_START + "uso", _IT_AT_START + r"capisco(?= \w)",
            # restarting and closing processes ("Prima chiudo il processo precedente.")
            "chiudo", "riapro", "ricarico", "termino", "interrompo", "elimino", "copio", "pulisco",
            "catturo", "ripeto", "rifaccio", "riprovo", "ricompilo", "rieseguo",
            *[_IT_NOT_AFTER_ARTICLE + w for w in ("riavvio", "avvio", "rilancio", "controllo",
                                                   "cancello", "scarico")],
            # 1st person plural and future
            "aggiungiamo", "modifichiamo", "correggiamo", "procediamo", "verifichiamo",
            "controlliamo", "sistemiamo", "proviamo", "vediamo",
            "aggiungerò", "modificherò", "correggerò", "farò", "scriverò", "creerò",
            "eseguirò", "cercherò", "leggerò", "procederò", "verificherò", "controllerò",
            "sistemerò", "proverò",
        ],
        # "se" only as an offer to the user: a bare "se" would also hide "verifico se compila"
        "user_directed": ["se vuoi", "se preferisci", "se ti va", "se serve", "se mi dici",
                          "se confermi", "quando", "dimmi", "invia", "premi", "conferma",
                          "aspetto", "aspettando", "avvisami"],
    },
    # ---------------------------------------------------------------- pl (бета)
    "pl": {
        "boundary": True,
        "triggers": [
            "piszę", "robię", "sprawdzam", "uruchamiam", "poprawiam", "aktualizuję",
            "generuję", "buduję", "tworzę", "otwieram", "czytam", "naprawiam",
            "napiszę", "zrobię", "sprawdzę", "uruchomię", "poprawię", "zaktualizuję",
        ],
        "user_directed": ["jeśli", "jezeli", "kiedy", "powiedz", "wyślij", "naciśnij",
                          "potwierdź", "czekam", "daj znać"],
    },
    # ---------------------------------------------------------------- tr (бета)
    "tr": {
        "boundary": True,
        "triggers": [
            "yazıyorum", "yapiyorum", "yapıyorum", "kontrol ediyorum", "çalıştırıyorum",
            "düzeltiyorum", "güncelliyorum", "oluşturuyorum", "derliyorum", "açıyorum",
            "okuyorum", "yazacağım", "yapacağım", "kontrol edeceğim",
            "çalıştıracağım", "düzelteceğim", "güncelleyeceğim",
        ],
        "user_directed": ["eğer", "eger", "zaman", "söyle", "gönder", "bas", "onayla",
                          "bekliyorum", "haber ver"],
    },
    # ---------------------------------------------------------------- zh (бета, CJK)
    "zh": {
        "boundary": False,
        "triggers": [
            "我来写", "我来生成", "我来跑", "我来检查", "我来修复", "我来更新", "我来创建",
            "我将写", "我将生成", "我将运行", "我将检查", "我将修复",
            "我会写", "我会生成", "我会运行", "我会检查", "我会修复", "我会更新",
            "现在写入", "正在写入", "现在生成", "正在生成", "现在运行", "正在运行",
            "接下来我", "下一步我", "马上写", "马上生成",
        ],
        "user_directed": ["如果", "当你", "告诉我", "发我", "按", "确认", "等一下",
                          "等你", "请提供", "请发"],
    },
    # ---------------------------------------------------------------- ja (бета, CJK)
    "ja": {
        "boundary": False,
        "triggers": [
            "書きます", "作成します", "実行します", "確認します", "修正します",
            "更新します", "生成します", "直します", "走らせます", "開きます",
            "これから", "今から", "次に", "引き続き",
        ],
        "user_directed": ["もし", "とき", "教えて", "送って", "押して", "確認して",
                          "待って", "待機", "お待ち"],
    },
    # ---------------------------------------------------------------- ko (бета, CJK)
    "ko": {
        "boundary": False,
        "triggers": [
            "작성하겠습니다", "만들겠습니다", "실행하겠습니다", "확인하겠습니다",
            "수정하겠습니다", "업데이트하겠습니다", "생성하겠습니다", "고치겠습니다",
            "지금 작성", "지금 실행", "지금 확인", "이어서", "다음으로",
        ],
        "user_directed": ["만약", "하면", "알려", "보내", "눌러", "확인해 주", "기다",
                          "대기", "기다리"],
    },
    # ---------------------------------------------------------------- id (бета)
    "id": {
        "boundary": True,
        "triggers": [
            "saya tulis", "saya buat", "saya jalankan", "saya periksa", "saya perbaiki",
            "saya perbarui", "saya hasilkan", "saya compile", "saya buka", "saya baca",
            "saya akan menulis", "saya akan membuat", "saya akan menjalankan",
        ],
        "user_directed": ["jika", "kalau", "saat", "bilang", "kirim", "tekan",
                          "konfirmasi", "tunggu", "menunggu"],
    },
    # ---------------------------------------------------------------- ar (бета)
    "ar": {
        "boundary": True,
        "triggers": [
            "أكتب", "سأكتب", "أتحقق", "سأتحقق", "أشغل", "أشغّل", "سأشغل", "أصلح",
            "أصلحه", "أحدّث", "أحدث", "أنشئ", "أفتح", "أقرأ", "أعيد", "الآن أكتب",
            "أقوم بالكتابة", "أجري",
        ],
        "user_directed": ["إذا", "اذا", "عندما", "قل لي", "أرسل", "اضغط", "أكد",
                          "أكّد", "أنتظر", "انتظر", "أخبرني"],
    },
    # ---------------------------------------------------------------- hi (бета)
    "hi": {
        "boundary": True,
        "triggers": [
            "लिखता हूँ", "लिखता हूं", "लिख रहा हूँ", "लिख रहा हूं", "लिखूँगा",
            "जाँच करता हूँ", "जाँच करता हूं", "जाँच करूँगा", "चला रहा हूँ", "चला रहा हूं",
            "ठीक करता हूँ", "अपडेट करता हूँ", "बना रहा हूँ", "शुरू करता हूँ",
        ],
        "user_directed": ["अगर", "जब", "बताओ", "भेजो", "दबाओ", "पुष्टि", "इंतज़ार",
                          "इंतजार", "मुझे बताएं"],
    },
    # ---------------------------------------------------------------- vi (бета)
    "vi": {
        "boundary": True,
        "triggers": [
            "tôi viết", "tôi sẽ viết", "tôi đang viết", "tôi kiểm tra", "tôi sẽ kiểm tra",
            "tôi chạy", "tôi sẽ chạy", "tôi sửa", "tôi cập nhật", "tôi tạo",
            "đang viết", "đang tạo", "đang chạy", "ngay bây giờ",
        ],
        "user_directed": ["nếu", "khi", "cho tôi biết", "gửi", "nhấn", "xác nhận",
                          "chờ", "đang chờ"],
    },
    # ---------------------------------------------------------------- th (бета, без пробелов)
    "th": {
        "boundary": False,
        "triggers": [
            "กำลังเขียน", "กำลังสร้าง", "กำลังรัน", "กำลังตรวจ", "กำลังแก้",
            "ผมจะเขียน", "ฉันจะเขียน", "จะเขียน", "จะตรวจสอบ", "จะรัน", "จะแก้ไข",
            "ตอนนี้ผม", "ตอนนี้ฉัน",
        ],
        "user_directed": ["ถ้า", "เมื่อ", "บอก", "ส่ง", "กด", "ยืนยัน", "รอ"],
    },
    # ---------------------------------------------------------------- nl (бета)
    "nl": {
        "boundary": True,
        "triggers": [
            "ik schrijf", "ik maak", "ik controleer", "ik start", "ik corrigeer",
            "ik werk bij", "ik genereer", "ik bouw", "ik open", "ik lees",
            "ik ga schrijven", "ik ga controleren", "ik ga maken", "nu schrijf",
        ],
        "user_directed": ["als", "wanneer", "zeg", "stuur", "druk", "bevestig",
                          "wacht", "ik wacht"],
    },
    # ---------------------------------------------------------------- cs (бета)
    "cs": {
        "boundary": True,
        "triggers": [
            "píšu", "dělám", "kontroluji", "spouštím", "opravuji", "aktualizuji",
            "generuji", "vytvářím", "otevírám", "čtu", "napíšu", "udělám",
            "zkontroluji", "spustím", "opravím",
        ],
        "user_directed": ["pokud", "když", "řekni", "pošli", "stiskni", "potvrď",
                          "čekám", "dej vědět"],
    },
    # ---------------------------------------------------------------- ro (бета)
    "ro": {
        "boundary": True,
        "triggers": [
            "scriu", "fac", "verific", "rulez", "corectez", "actualizez", "generez",
            "creez", "deschid", "citesc", "voi scrie", "voi verifica", "voi rula",
            "voi corecta",
        ],
        "user_directed": ["dacă", "cand", "când", "spune", "trimite", "apasă",
                          "confirmă", "aștept", "astept"],
    },
    # ---------------------------------------------------------------- el (бета)
    "el": {
        "boundary": True,
        "triggers": [
            "γράφω", "κάνω", "ελέγχω", "τρέχω", "διορθώνω", "ενημερώνω", "δημιουργώ",
            "ανοίγω", "διαβάζω", "θα γράψω", "θα ελέγξω", "θα τρέξω", "θα διορθώσω",
        ],
        "user_directed": ["αν", "όταν", "πες", "στείλε", "πάτα", "επιβεβαίωσε",
                          "περιμένω"],
    },
    # ---------------------------------------------------------------- he (бета)
    "he": {
        "boundary": True,
        "triggers": [
            "אני כותב", "אני עושה", "אני בודק", "אני מריץ", "אני מתקן",
            "אני מעדכן", "אני יוצר", "אני פותח", "אני קורא", "אכתוב", "אבדוק",
            "אריץ", "אתקן",
        ],
        "user_directed": ["אם", "כש", "תגיד", "שלח", "לחץ", "אשר", "מחכה", "אני מחכה"],
    },
    # ---------------------------------------------------------------- fa (бета, RTL)
    "fa": {
        "boundary": True,
        "triggers": [
            "مینویسم", "انجام میدهم", "انجام میدهم", "بررسی میکنم", "اجرا میکنم",
            "اصلاح میکنم", "بهروز میکنم", "میسازم", "باز میکنم", "میخوانم",
            "خواهم نوشت", "بررسی خواهم کرد",
        ],
        "user_directed": ["اگر", "وقتی", "بگو", "بفرست", "بزن", "تأیید", "منتظر"],
    },
    # ---------------------------------------------------------------- sv (бета)
    "sv": {
        "boundary": True,
        "triggers": [
            "jag skriver", "jag gör", "jag kontrollerar", "jag kör", "jag rättar",
            "jag uppdaterar", "jag genererar", "jag bygger", "jag öppnar", "jag läser",
            "jag ska skriva", "jag ska köra",
        ],
        "user_directed": ["om", "när", "säg", "skicka", "tryck", "bekräfta",
                          "väntar", "jag väntar"],
    },
}

DEFAULT_LANGUAGES = ["ru", "en"]


def build_pattern(lang: str):
    """Собрать регулярку языка: (trigger_re, user_directed_re) или (None, None)."""
    import re

    spec = LANGUAGES.get(lang)
    if not spec:
        return None, None
    frag = "|".join(spec["triggers"])
    if spec["boundary"]:
        trig = re.compile(r"(?<!\w)(?:" + frag + r")(?!\w)", re.IGNORECASE)
    else:
        trig = re.compile(r"(?:" + frag + r")", re.IGNORECASE)
    user_body = "|".join(spec["user_directed"])
    if spec["boundary"]:
        user = re.compile(r"(?<!\w)(?:" + user_body + r")(?!\w)", re.IGNORECASE)
    else:
        user = re.compile(r"(?:" + user_body + r")", re.IGNORECASE)
    return trig, (user if spec["user_directed"] else None)
