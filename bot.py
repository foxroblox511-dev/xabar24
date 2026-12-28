import json, os, re, time, html
import feedparser, requests

FEEDS = {"Gazeta.uz": "https://www.gazeta.uz/uz/rss/"}
CHANNEL = "@habar24_uzz"
TOKEN = os.environ["BOT_TOKEN"]
SEEN = "seen.json"

PAIRS = {"o'": "ў", "g'": "ғ", "sh": "ш", "ch": "ч", "yo": "ё", "yu": "ю", "ya": "я", "ye": "е"}
ONE = dict(zip("abdefghijklmnopqrstuvxyz'", "абдефгҳижклмнопқрстувхйзъ"))

def cyr(text):
    text = re.sub("[‘’ʻʼ`]", "'", text)
    def word(m):
        w, out, i = m.group(0), "", 0
        while i < len(w):
            two = w[i:i+2].lower()
            if two == "yo" and w[i+2:i+3] == "'":
                two = ""
            if two in PAIRS:
                new, step = PAIRS[two], 2
            else:
                c = w[i].lower()
                new, step = ONE.get(c, c), 1
                if c == "e" and i == 0:
                    new = "э"
            out += new.upper() if w[i].isupper() else new
            i += step
        return out
    return re.sub(r"[A-Za-z']*[A-Za-z][A-Za-z']*", word, text)

def send(text):
    r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      data={"chat_id": CHANNEL, "text": text, "parse_mode": "HTML"}, timeout=30)
    if not r.ok:
        print("Telegram xatosi:", r.json().get("description"))
    return r.ok

def main():
    first = not os.path.exists(SEEN)
    seen = [] if first else json.load(open(SEEN))
    for name, url in FEEDS.items():
        entries = feedparser.parse(url).entries
        if not entries:
            print("Lenta bo'sh yoki ochilmadi:", url)
        new = [e for e in entries if e.link not in seen]
        if first:  # birinchi ishga tushishda faqat bitta post
            seen += [e.link for e in new[1:]]
            new = new[:1]
        for e in reversed(new[:5]):
            text = f"<b>{html.escape(cyr(e.title))}</b>\n\n<a href=\"{html.escape(e.link)}\">Батафсил — {name}</a>"
            if send(text):
                seen.append(e.link)
            time.sleep(3)
    json.dump(seen[-500:], open(SEEN, "w"))

main()
