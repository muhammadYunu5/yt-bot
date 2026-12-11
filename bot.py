"""
IdealTechno YouTube izoh boti (GitHub Actions uchun, AI'siz).
Har ishga tushganda: yangi izohlarni topadi -> 5 ta matndan biri bilan javob yozadi -> tugaydi.
Kanal egasi allaqachon javob bergan izohlarga qayta yozmaydi.
"""

import hashlib
import os
import sys

# ===== SOZLAMALAR =====
JAVOBLAR = [
    "Assalomu alaykum! To'liq ma'lumot uchun qo'ng'iroq qiling:\n"
    "📞 +998712031040\n📞 +998712021040\n📞 +998712081040\n"
    "Telegramdan bog'lanish uchun 👇\nhttps://t.me/IdealTechnoLid_bot",

    "Assalomu alaykum! Izohingiz uchun rahmat 🙏 Batafsil ma'lumot:\n"
    "📞 +998712031040\n📞 +998712021040\n📞 +998712081040\n"
    "Telegramda yozish uchun 👇\nhttps://t.me/IdealTechnoLid_bot",

    "Assalomu alaykum! Savolingizga to'liq javob olish uchun qo'ng'iroq qiling:\n"
    "📞 +998712031040\n📞 +998712021040\n📞 +998712081040\n"
    "Yoki Telegram orqali yozing 👇\nhttps://t.me/IdealTechnoLid_bot",

    "Assalomu alaykum! Barcha ma'lumotni mutaxassisimiz aytib beradi:\n"
    "☎️ +998712031040\n☎️ +998712021040\n☎️ +998712081040\n"
    "Telegramdan bog'lanish 👇\nhttps://t.me/IdealTechnoLid_bot",

    "Assalomu alaykum! Qiziqishingiz uchun rahmat 😊 Qo'ng'iroq qiling:\n"
    "📞 +998712031040\n📞 +998712021040\n📞 +998712081040\n"
    "yoki Telegramdan yozing 👇\nhttps://t.me/IdealTechnoLid_bot",
]

# Faqat shu vaqtdan keyin yozilgan izohlarga javob beradi (eski izohlarga emas)
BOSHLANISH = "2026-12-07T16:00:00Z"
BIR_MARTADA_MAX = 10   # bir ishga tushishda ko'pi bilan nechta javob (kunlik limit uchun)
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
CLIENT_ID = "988964090046-ot7g17bmj4krf8o973eeqn70h3jvg6ol.apps.googleusercontent.com"
# ======================


def javob_tanla(izoh_id, oldingi):
    i = int(hashlib.md5(izoh_id.encode()).hexdigest(), 16) % len(JAVOBLAR)
    if i == oldingi:
        i = (i + 1) % len(JAVOBLAR)
    return i


def youtube():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    cid = CLIENT_ID  # ochiq ID (maxfiy emas)
    sec = os.environ.get("CLIENT_SECRET", "").strip()
    rt = os.environ.get("REFRESH_TOKEN", "").strip()
    # Tekshiruv (qiymatlarni ko'rsatmaydi, faqat uzunligi va shakli)
    print(f"CLIENT_ID: {len(cid)} belgi, to'g'ri shakl: {cid.endswith('.apps.googleusercontent.com')}")
    print(f"CLIENT_SECRET: {len(sec)} belgi, to'g'ri shakl: {sec.startswith('GOCSPX-')}")
    print(f"REFRESH_TOKEN: {len(rt)} belgi, to'g'ri shakl: {rt.startswith('1//')}")
    creds = Credentials(
        None,
        refresh_token=rt,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=cid,
        client_secret=sec,
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def kanal_id(yt):
    return yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]


def izohlar(yt, kanal):
    """Oxirgi 50 ta izoh: [{id, sana, matn, ozimizniki, javob_berilgan}]"""
    res = yt.commentThreads().list(
        part="snippet,replies", allThreadsRelatedToChannelId=kanal,
        order="time", maxResults=50, textFormat="plainText",
    ).execute()
    natija = []
    for t in res.get("items", []):
        top = t["snippet"]["topLevelComment"]
        s = top["snippet"]
        javoblar = t.get("replies", {}).get("comments", [])
        if t["snippet"].get("totalReplyCount", 0) > len(javoblar):
            javoblar = yt.comments().list(part="snippet", parentId=top["id"], maxResults=100).execute().get("items", [])
        natija.append({
            "video": t["snippet"].get("videoId", ""),
            "javoblar_matni": [j["snippet"].get("textOriginal", j["snippet"].get("textDisplay", ""))
                               for j in javoblar
                               if j["snippet"].get("authorChannelId", {}).get("value") == kanal],
            "id": top["id"],
            "sana": s.get("publishedAt", ""),
            "matn": s.get("textDisplay", ""),
            "ozimizniki": s.get("authorChannelId", {}).get("value") == kanal,
            "javob_berilgan": any(j["snippet"].get("authorChannelId", {}).get("value") == kanal
                                  for j in javoblar),
        })
    return natija


def javob_yoz(yt, izoh_id, matn):
    yt.comments().insert(part="snippet", body={"snippet": {"parentId": izoh_id, "textOriginal": matn}}).execute()


def ishga_tushir(yt, kanal, royxat):
    yozildi, oldingi = 0, None
    for iz in sorted(royxat, key=lambda x: x["sana"]):  # eskidan yangiga
        if iz["ozimizniki"] or iz["javob_berilgan"] or iz["sana"] < BOSHLANISH:
            continue
        if yozildi >= BIR_MARTADA_MAX:
            break
        oldingi = javob_tanla(iz["id"], oldingi)
        try:
            javob_yoz(yt, iz["id"], JAVOBLAR[oldingi])
            yozildi += 1
            print(f"✅ Javob yozildi ({oldingi + 1}-matn): \"{iz['matn'][:40]}\" | video: https://youtu.be/{iz.get('video', '')}")
        except Exception as e:
            print(f"❌ Javob yozilmadi: {e}")
    print(f"Jami: {yozildi} ta yangi javob.")
    return yozildi


def sinov():
    global javob_yoz
    yozilgan = []
    javob_yoz = lambda yt, i, m: yozilgan.append((i, m))
    royxat = [{"id": f"c{i}", "sana": f"2026-12-08T10:{i:02d}:00Z", "matn": f"izoh {i}",
               "ozimizniki": False, "javob_berilgan": False} for i in range(8)]
    royxat += [
        {"id": "eski", "sana": "2026-11-01T10:00:00Z", "matn": "eski", "ozimizniki": False, "javob_berilgan": False},
        {"id": "own", "sana": "2026-12-08T11:00:00Z", "matn": "men", "ozimizniki": True, "javob_berilgan": False},
        {"id": "done", "sana": "2026-12-08T11:01:00Z", "matn": "bor", "ozimizniki": False, "javob_berilgan": True},
    ]
    ishga_tushir(None, "K", royxat)
    xato = []
    if len(yozilgan) != 8: xato.append(f"{len(yozilgan)} ta javob (8 kutilgan)")
    if any(i in ("eski", "own", "done") for i, _ in yozilgan): xato.append("keraksiz izohga javob")
    if any(yozilgan[k][1] == yozilgan[k + 1][1] for k in range(len(yozilgan) - 1)): xato.append("ketma-ket takror")
    print("\n✅ SINOV O'TDI" if not xato else "\n❌ " + ", ".join(xato))
    sys.exit(1 if xato else 0)


def hisobot(yt, kanal):
    """Bot javob bergan izohlar va ularning videolari ro'yxati."""
    bot_matnlari = {m.strip() for m in JAVOBLAR}
    topildi = [iz for iz in izohlar(yt, kanal)
               if any(j.strip() in bot_matnlari or "IdealTechnoLid_bot" in j
                      for j in iz["javoblar_matni"])]
    idlar = sorted({iz["video"] for iz in topildi if iz["video"]})
    nomlar = {}
    if idlar:
        res = yt.videos().list(part="snippet", id=",".join(idlar)).execute()
        nomlar = {v["id"]: v["snippet"]["title"] for v in res.get("items", [])}
    print(f"\n===== BOT JAVOB BERGAN IZOHLAR: {len(topildi)} ta =====")
    for iz in sorted(topildi, key=lambda x: x["sana"]):
        print(f"🎬 {nomlar.get(iz['video'], '?')}")
        print(f"   https://youtu.be/{iz['video']}")
        print(f"   💬 \"{iz['matn'][:80]}\"  ({iz['sana'][:16].replace('T', ' ')} UTC)")


if __name__ == "__main__":
    if "--test" in sys.argv:
        sinov()
    yt = youtube()
    if "--hisobot" in sys.argv:
        hisobot(yt, kanal_id(yt))
        sys.exit(0)
    k = kanal_id(yt)
    ishga_tushir(yt, k, izohlar(yt, k))
