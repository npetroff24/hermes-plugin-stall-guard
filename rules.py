"""Языковые таблицы триггеров: «модель объявляет следующее действие вместо вызова инструмента».

Каждый язык — список регулярных фрагментов. Для языков с пробелами фрагмент оборачивается
в границы слова; для CJK — без границ (там нет пробелов).
"""

# --- языки, проверенные на реальных данных ---
VERIFIED = {"ru", "en"}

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
            # Local parity expansion (ember-continuation-guard): bare let me / I'll / I will
            # / I'm + gerunds without requiring "now".
            r"let me\b", r"i'll\b", r"i will\b", r"now i'll", r"now i will",
            r"next, i", r"i'm going to", r"i am going to", r"i'll go ahead",
            r"i'm\b", r"i am\b",
            r"writing the", r"creating the", r"running the", r"checking the",
            r"launching the", r"reading the", r"opening the", r"generating the",
            r"updating the", r"fixing the", r"patching the",
            r"checking\b", r"looking\b", r"searching\b", r"inspecting\b",
            r"reviewing\b", r"testing\b", r"starting\b", r"continuing\b",
        ],
        "user_directed": [
            r"\bif\b", r"\bonce you\b", r"\bwhen you\b", r"\btell me\b", r"\bsay\b",
            r"\bsend\b", r"\bpress\b", r"\bconfirm\b", r"\bwaiting\b", r"\bwait for\b",
            r"\bi (?:have|had)\s+(?:written|done|created|checked|fixed|updated|installed|published|completed|ran)\b",
            r"\bdone\b", r"\bready\b", r"\bcompleted\b",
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
        # Local parity expansion (2026-12-12, replaces disabled ember-continuation-guard):
        # full 1sg present list + gerunds + generic voy-a/sigo/estoy frames came from
        # plugins/ember-continuation-guard. Opinion clauses (creo/pienso que...) are
        # vetoed in detect.py companions: see user_directed below.
        "triggers": [
            "escribo", "hago", "reviso", "lanzo", "ejecuto", "corrijo", "arreglo",
            "actualizo", "genero", "compilo", "creo", "parcheo", "abro", "leo",
            "sigo", "miro", "busco", "localizo", "consulto", "verifico", "compruebo",
            "cargo", "subo", "bajo", "descargo", "envío", "envio", "mando", "publico",
            "preparo", "aplico", "instalo", "configuro", "adapto", "modifico", "pruebo",
            "analizo", "confirmo", "despliego", "reinicio", "valido", "inspecciono",
            "cambio", "comparo", "calculo", "mido", "detecto", "extraigo", "llamo",
            "pido", "espero", "arranco", "pongo", "dejo", "activo", "anoto", "apunto",
            "fijo", "establezco", "propongo", "detengo", "paro", "cierro", "conecto",
            "desconecto", "continúo", "continuo", "monto", "levanto", "intento",
            "añado", "anado", "agrego", "guardo", "edito", "registro", "programo",
            "implemento", "empiezo", "comienzo", "termino", "paso", "cojo", "tomo",
            "revisando", "mirando", "buscando", "localizando", "consultando",
            "verificando", "comprobando", "abriendo", "leyendo", "cargando",
            "subiendo", "bajando", "descargando", "enviando", "mandando",
            "publicando", "escribiendo", "generando", "preparando", "aplicando",
            "ejecutando", "instalando", "actualizando", "configurando", "adaptando",
            "modificando", "probando", "analizando", "confirmando", "corrigiendo",
            "desplegando", "reiniciando", "validando", "inspeccionando", "cambiando",
            "comparando", "calculando", "midiendo", "detectando", "extrayendo",
            "llamando", "pidiendo", "esperando", "arrancando", "deteniendo",
            "parando", "cerrando", "conectando", "desconectando", "compilando",
            "continuando", "creando", "montando", "levantando", "lanzando",
            "intentando", "añadiendo", "anadiendo", "agregando", "guardando",
            "editando", "registrando", "programando", "implementando", "arreglando",
            "empezando", "comenzando", "terminando", "pasando", "cogiendo", "tomando",
            "voy a escribir", "voy a hacer", "voy a revisar", "voy a lanzar",
            "voy a publicar", "voy a verificar", "voy a comprobar", "voy a mirar",
            "voy a buscar", "voy a localizar", "voy a consultar", "voy a cargar",
            "voy a subir", "voy a bajar", "voy a descargar", "voy a ejecutar",
            "voy a corregir", "voy a arreglar", "voy a actualizar", "voy a generar",
            "voy a compilar", "voy a crear", "voy a parchear", "voy a abrir",
            "voy a leer", "voy a enviar", "voy a mandar", "voy a preparar",
            "voy a aplicar", "voy a instalar", "voy a configurar", "voy a adaptar",
            "voy a modificar", "voy a probar", "voy a analizar", "voy a confirmar",
            "voy a desplegar", "voy a reiniciar", "voy a validar", "voy a inspeccionar",
            "voy a cambiar", "voy a comparar", "voy a calcular", "voy a medir",
            "voy a detectar", "voy a extraer", "voy a llamar", "voy a pedir",
            "voy a arrancar", "voy a poner", "voy a dejar", "voy a activar",
            "voy a anotar", "voy a apuntar", "voy a fijar", "voy a establecer",
            "voy a proponer", "voy a detener", "voy a parar", "voy a cerrar",
            "voy a conectar", "voy a desconectar", "voy a continuar", "voy a montar",
            "voy a levantar", "voy a intentar", "voy a añadir", "voy a anadir",
            "voy a agregar", "voy a guardar", "voy a editar", "voy a registrar",
            "voy a programar", "voy a implementar", "voy a empezar", "voy a comenzar",
            "voy a terminar", "voy a pasar", "voy a coger", "voy a tomar",
            "voy para revisar", "voy para escribir", "voy para hacer", "voy para publicar",
            "déjame", "dejame", "permíteme", "permitme", "deja que",
            "escribiré", "haré", "revisaré", "lanzaré", "corregiré", "actualizaré",
            "generaré", "compilaré", "crearé", "publicaré", "verificaré",
            "comprobaré", "miraré", "buscaré", "localizaré", "consultaré",
            "cargaré", "subiré", "bajaré", "descargaré", "ejecutaré",
            "arreglaré", "parchearé", "abriré", "leeré", "enviaré", "mandaré",
            "prepararé", "aplicaré", "instalaré", "configuraré", "adaptaré",
            "modificaré", "probaré", "analizaré", "confirmaré", "desplegaré",
            "reiniciaré", "validaré", "inspeccionaré", "cambiaré", "compararé",
            "calcularé", "mediré", "detectaré", "extraeré", "llamaré", "pediré",
            "arrancaré", "pondré", "dejaré", "activaré", "anotaré", "apuntaré",
            "fijaré", "estableceré", "propondré", "detendré", "pararé", "cerraré",
            "conectaré", "desconectaré", "continuaré", "montaré", "levantaré",
            "intentaré", "añadiré", "anadiré", "agregaré", "guardaré", "editaré",
            "registraré", "programaré", "implementaré", "empezaré", "comenzaré",
            "terminaré", "pasaré", "cogeré", "tomaré",
            # generic 1sg present / gerund frames (local parity; participle veto in user_directed)
            r"\b\w+o\s+(?:el|la|los|las|un|una|ahora)\b",
            r"\b(?:estoy|sigo|continúo|continuo)\s+\w+(?:ando|iendo)\b",
            r"^(?:\w+(?:ando|iendo))\b",

        ],
        "user_directed": ["si ", "cuando", "dime", "envía", "pulsa", "confirma",
                          "espero", "esperando", "avísame", "manda",
                          "creo que", "pienso que", "supongo que", "entiendo que",
                          "sigo sin",
                          # completed-report vetoes (local parity): perfects / result
                          # participles must stay final, cf. trailing_action_narration.
                          r"\bhe\s+\w+(?:ado|ido)\b", r"\bhemos\s+\w+(?:ado|ido)\b",
                          r"\bya\s+(?:está|esta|quedó|terminé|completé|publiqué|revisé|instalé|apliqué|hecho|listo)\b",
                          r"\b(?:escrito|hecho|revisado|publicado|instalado|aplicado|completado|terminado|corregido|actualizado|generado|compilado|creado|parcheado)\b",
                          r"\bterminé\b", r"\bcompleté\b", r"\bfinalicé\b",
                          r"\bpubliqué\b", r"\brevisé\b", r"\binstalé\b",
                          r"\bapliqué\b", r"\bcorregí\b"],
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
        ],
        "user_directed": ["se ", "quando", "dimmi", "invia", "premi", "conferma",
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
