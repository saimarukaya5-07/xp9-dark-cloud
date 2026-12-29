import json, os, random, time
from concurrent.futures import ThreadPoolExecutor
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

MSGS_PER_BOT = 3
PAIRS = {
    "token_007.json": "KhiFJYF6YvM",
    "token_0786.json": "XlB9lDKs0j8",
    "token_111.json": "QSs_xB3OouA",
    "token_12.json": "w2836ZRu3a4",
    "token_1980.json": "fp9s1NIRBZc",
    "token_232.json": "pKCydXdAotc",
    "token_312.json": "eNhk1W7XVvM",
    "token_5.json": "Fu8qkrKdBEE",
    "token_msp.json": "7F8eDOyRKSs",
}
TRUTHS = [
    "people dont miss you they miss what you used to do for them",
    "most loyalty disappears the moment you stop being useful",
    "silence tells you everything words were too scared to say",
    "you learn who cares the day you stop texting first",
    "everyone loves your honesty until it ruins their comfort",
    "not everyone clapping for you wants to see you stay winning",
    "the coldest lesson is realizing your circle was just convenience",
    "comfort kills more dreams than failure ever could",
    "your lowest days show more truth than a thousand promises",
    "forgiving is easy trusting that same person twice is the mistake",
    "some people only remember you when nobody else answers",
    "you can do everything right and still lose to timing",
    "a quiet mind hurts less than a loud fake friendship",
    "people judge your reaction never what pushed you there",
    "attention is cheap consistency is rare",
    "growing up means outgrowing people you swore would stay forever",
    "nobody is coming to save you thats the scary part and the power",
    "memories hit harder when the other person already moved on",
    "respect fades fast when you give too much access for free",
    "sometimes walking away quietly says more than a hundred arguments",
    "people forgive strangers faster than the one who always stayed",
    "the version of you that overgave died for a reason",
    "trust takes years to build and one careless moment to bury",
    "your absence shows your value better than your presence ever did",
    "most people listen only to reply not to understand",
    "you will always be the villain to someone who hated your boundaries",
    "being strong isnt a choice when you have no backup plan",
    "fake smiles hide heavier storms than tears ever do",
    "people treat you how you allow them to treat you",
    "regret stays much longer than discipline ever hurts",
    "time doesnt heal everything it just teaches you how to carry it",
    "expect nothing from anyone and disappointment loses its power",
    "hard times dont change people they just remove the masks",
    "peace begins the moment you stop explaining yourself to everyone",
    "what you tolerate today becomes your normal tomorrow",
]

tok_map = json.loads(os.environ.get("ALL9_TOKENS_JSON", "{}"))
if not tok_map:
    raise SystemExit("ALL9_TOKENS_JSON secret missing!")

def run_pair(fn, vid):
    raw = tok_map.get(fn)
    if not raw:
        return
    try:
        creds = Credentials.from_authorized_user_info(json.loads(raw))
        if not creds.valid and creds.refresh_token:
            creds.refresh(Request())
        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        name = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"].strip()
        items = yt.videos().list(part="liveStreamingDetails", id=vid).execute().get("items", [])
        chat_id = items[0].get("liveStreamingDetails", {}).get("activeLiveChatId") if items else None
        if not chat_id:
            print(f"[OFFLINE] {name} -> {vid}")
            return
        for i, msg in enumerate(random.sample(TRUTHS, MSGS_PER_BOT), 1):
            try:
                yt.liveChatMessages().insert(
                    part="snippet",
                    body={"snippet": {"liveChatId": chat_id, "type": "textMessageEvent", "textMessageDetails": {"messageText": msg}}},
                ).execute()
                print(f"[OK {i}/{MSGS_PER_BOT}] {name} -> {vid}: {msg}")
            except Exception as e:
                print(f"[ERR] {name} -> {vid}: {str(e)[:80]}")
                if "quotaExceeded" in str(e) or "dailyLimitExceeded" in str(e):
                    break
            if i < MSGS_PER_BOT:
                time.sleep(random.randint(6, 12))
    except Exception as e:
        print(f"[SKIP] {fn}: {str(e)[:80]}")

with ThreadPoolExecutor(max_workers=len(PAIRS)) as ex:
    for fn, vid in PAIRS.items():
        ex.submit(run_pair, fn, vid)
