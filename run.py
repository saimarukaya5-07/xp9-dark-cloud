import json, os, random, time
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

MSGS_PER_RUN = 3
VIDS = [
    "KhiFJYF6YvM", "XlB9lDKs0j8", "QSs_xB3OouA", "w2836ZRu3a4", "fp9s1NIRBZc",
    "pKCydXdAotc", "eNhk1W7XVvM", "Fu8qkrKdBEE", "7F8eDOyRKSs",
]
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

raw_all = os.environ.get("ALL9_TOKENS_JSON", "").strip()
if not raw_all:
    raise SystemExit("ALL9_TOKENS_JSON secret missing!")
tok_map = json.loads(raw_all)

bots = []
for fn, tj in sorted(tok_map.items()):
    try:
        creds = Credentials.from_authorized_user_info(json.loads(tj))
        if not creds.valid and creds.refresh_token:
            creds.refresh(Request())
        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"].strip()
        bots.append((ch, yt))
    except Exception as e:
        print(f"Skip {fn}: {e}")

if not bots:
    raise SystemExit("No active bots!")

live = []
for vid in VIDS:
    try:
        items = bots[0][1].videos().list(part="liveStreamingDetails", id=vid).execute().get("items", [])
        cid = items[0].get("liveStreamingDetails", {}).get("activeLiveChatId") if items else None
        if cid:
            live.append((vid, cid))
    except Exception as e:
        print(f"Check err {vid}: {e}")

if not live:
    print("No streams live right now.")
    raise SystemExit(0)

slot = (int(time.time()) // 600) * MSGS_PER_RUN
msgs = random.sample(TRUTHS, min(MSGS_PER_RUN, len(TRUTHS)))
for i, msg in enumerate(msgs):
    name, yt = bots[(slot + i) % len(bots)]
    vid, chat_id = live[(slot + i) % len(live)]
    try:
        yt.liveChatMessages().insert(
            part="snippet",
            body={"snippet": {"liveChatId": chat_id, "type": "textMessageEvent", "textMessageDetails": {"messageText": msg}}},
        ).execute()
        print(f"[{i+1}/{len(msgs)}] [{name}] -> {vid}: {msg}")
    except Exception as e:
        print(f"[{i+1}/{len(msgs)}] [{name}] ERR: {str(e)[:80]}")
    if i < len(msgs) - 1:
        time.sleep(random.randint(8, 15))
