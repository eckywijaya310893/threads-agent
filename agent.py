import os, json, time, requests
from google import genai

BASE = "https://graph.threads.net/v1.0"
UID, TOKEN = os.environ["THREADS_USER_ID"], os.environ["THREADS_TOKEN"]
REPO = "eckywijaya310893/threads-agent"   # ganti USERNAME

def load_history():
    return json.load(open("history.json"))

def generate_idea(history):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = f"""Kamu kreator konten niche edit foto produk UMKM.
Buat 1 ide edit gambar praktis untuk Threads. Hindari topik ini: {history[-30:]}.
Balas HANYA JSON: {{"judul":"...","caption":"<maks 450 karakter, Indonesia santai, akhiri 1 pertanyaan>"}}"""
    r = client.models.generate_content(model=os.environ["GEMINI_MODEL"], contents=prompt)
    t = r.text.replace("```json", "").replace("```", "").strip()
    return json.loads(t)

def pick_image():
    used = set(load_history())
    for f in sorted(os.listdir("images")):
        if f.lower().endswith((".jpg", ".jpeg", ".png")) and f not in used:
            return f
    return None

def post(text, image_file=None):
    data = {"text": text[:500], "access_token": TOKEN, "media_type": "TEXT"}
    if image_file:
        data["media_type"] = "IMAGE"
        data["image_url"] = f"https://raw.githubusercontent.com/{REPO}/main/images/{image_file}"
    r = requests.post(f"{BASE}/{UID}/threads", data=data); r.raise_for_status()
    time.sleep(30)
    r = requests.post(f"{BASE}/{UID}/threads_publish",
                      data={"creation_id": r.json()["id"], "access_token": TOKEN})
    r.raise_for_status()
    return r.json()["id"]

if __name__ == "__main__":
    h = load_history()
    idea = generate_idea(h)
    img = pick_image()
    print("Terposting:", post(idea["caption"], img))
    h += [idea["judul"]] + ([img] if img else [])
    json.dump(h, open("history.json", "w"), ensure_ascii=False, indent=1)
