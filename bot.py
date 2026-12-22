import os, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

query = ('"Новоукраїнка" OR "Новоукраїнському районі" OR '
         '"Новомиргород" OR "Мала Виска" OR "Добровеличківка" when:2d')
url = ("https://news.google.com/rss/search?q="
       + urllib.parse.quote(query) + "&hl=uk&gl=UA&ceid=UA:uk")

try:
    with open("sent.txt", encoding="utf-8") as f:
        sent = set(f.read().split())
except FileNotFoundError:
    sent = set()

req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30) as r:
    items = ET.fromstring(r.read()).findall(".//item")

items.sort(key=lambda i: parsedate_to_datetime(i.findtext("pubDate")))
new = [i for i in items if i.findtext("link") not in sent]

for item in new[-5:]:
    link = item.findtext("link")
    text = "📰 " + item.findtext("title") + "\n\n" + link
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text}).encode()
    urllib.request.urlopen(
        "https://api.telegram.org/bot" + TOKEN + "/sendMessage",
        data, timeout=30)
    with open("sent.txt", "a", encoding="utf-8") as f:
        f.write(link + "\n")
    time.sleep(3)
