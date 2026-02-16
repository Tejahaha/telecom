import random
import pandas as pd

categories = ["Network", "Billing", "SIM", "Data Speed", "Call Drop"]

# Rich, diverse templates — natural language, slang, abbreviations, varied casing
templates = {
    "Network": [
        "No signal in my area",
        "Network outage since morning",
        "No connectivity available",
        "can't connect to the network",
        "network is completely dead",
        "there is no network coverage here",
        "tower seems to be down",
        "my phone shows no bars",
        "zero signal strength at my location",
        "been without network for hours",
        "network keeps disconnecting",
        "i have no service at all",
        "mobile network is not available",
        "can't make or receive any calls, no network",
        "network down in my area",
        "there's an outage in my locality",
        "not getting any signal since yesterday",
        "connectivity issues since last night",
        "phone says no service",
        "network problem since 2 days",
        "completely offline, no network",
        "signal dropping to zero",
        "coverage is terrible here",
        "no bars on my phone",
        "my phone can't find any network",
        "service outage in my region",
        "network not working at all",
        "can't get online at all",
        "why is there no network today",
        "airtel network is down",
    ],
    "Billing": [
        "Incorrect bill charged",
        "Extra amount deducted",
        "Billing mismatch in invoice",
        "i was overcharged on my bill",
        "overpaid on my last bill please refund",
        "wrong amount charged to my account",
        "double charged for the same service",
        "i need a refund for the extra charge",
        "my bill is way too high this month",
        "charged for a plan i didn't subscribe to",
        "unexpected charges on my account",
        "the bills are incorrect, i overpaid",
        "please refund the extra amount",
        "billing error on my statement",
        "got charged twice for the same thing",
        "my invoice doesn't match my usage",
        "payment was deducted but plan not activated",
        "charged even after cancellation",
        "refund not processed yet",
        "i paid extra, need money back",
        "why was i charged more than usual",
        "the bill amount is wrong",
        "charges don't match what i used",
        "extra deduction from my balance",
        "balance deducted without any reason",
        "money cut from my account wrongly",
        "they took extra money from me",
        "billing issue with my prepaid plan",
        "postpaid bill has errors",
        "overbilled for data usage",
    ],
    "SIM": [
        "SIM not activated",
        "SIM card not working",
        "SIM blocked unexpectedly",
        "sim not activated yet",
        "my sim card is not working",
        "sim is blocked for no reason",
        "new sim not getting activated",
        "sim card shows invalid",
        "sim registration failed",
        "can't activate my new SIM",
        "sim says no service",
        "my sim stopped working suddenly",
        "sim card is damaged and not reading",
        "need to replace my sim",
        "sim swap not completed",
        "esim activation failed",
        "ported sim is not working",
        "sim card issue after porting",
        "sim not detecting in my phone",
        "inserted the sim but it says invalid",
        "sim got deactivated automatically",
        "please activate my sim card",
        "sim is showing not registered",
        "sim not recognized by phone",
        "my sim has been blocked",
        "sim card error, please help",
        "sim is inactive",
        "the sim i received doesn't work",
        "why is my sim card blocked",
        "sim activation is taking too long",
        "sim delay in network",
        "sim causing network delay",
        "sim not working properly",
        "sim problem with connectivity",
        "sim causing issues",
        "having sim related problems",
        "sim is giving trouble",
        "sim malfunction",
        "sim keeps disconnecting from network",
        "facing sim issues since morning",
    ],
    "Data Speed": [
        "Internet speed is very slow",
        "4G not working properly",
        "Data connection unstable",
        "my internet is extremely slow",
        "data speed is terrible",
        "videos are buffering non-stop",
        "pages won't load on mobile data",
        "internet not working on my phone",
        "data speed has dropped drastically",
        "can't stream anything, too slow",
        "mobile data is crawling",
        "LTE speed is very poor",
        "5G speed is worse than 3G",
        "data is not working at all",
        "slow internet on my mobile",
        "youtube keeps buffering",
        "can't download anything, speed is 0",
        "throttled my data for no reason",
        "internet keeps disconnecting",
        "data connection drops every few minutes",
        "web pages take forever to load",
        "speed test shows very low speeds",
        "my data pack is active but no speed",
        "browsing is extremely slow",
        "can't even open whatsapp, data too slow",
        "getting only 2G speed on 4G plan",
        "data not working properly",
        "internet barely works",
        "apps not loading due to slow data",
        "pathetic data speeds",
    ],
    "Call Drop": [
        "Calls dropping frequently",
        "Cannot maintain call connection",
        "Voice breaks during call",
        "my call keeps getting disconnected",
        "calls cut out every few minutes",
        "can't complete a single call",
        "voice quality is terrible",
        "call gets dropped mid conversation",
        "phone hangs up by itself during calls",
        "audio breaks during calls",
        "calls are getting cut frequently",
        "unable to have a proper conversation",
        "call disconnects after 2 minutes",
        "voice call quality is very bad",
        "can't hear the other person clearly",
        "call drops every time i try to talk",
        "my calls keep failing",
        "outgoing calls not connecting",
        "incoming calls dropping immediately",
        "static noise during calls",
        "call drop issue since yesterday",
        "the call just died in the middle",
        "frequent call failures",
        "calls get cut when i move",
        "voice keeps breaking up on calls",
        "can't maintain any call for long",
        "call quality has degraded badly",
        "every call drops within seconds",
        "having major call drop issues",
        "calls not going through properly",
    ],
}

# Filler phrases to inject randomness (simulating real user complaints)
fillers = [
    "please help me",
    "this is urgent",
    "fix this asap",
    "very frustrated",
    "been waiting for days",
    "terrible service",
    "need help",
    "please resolve this",
    "i'm fed up",
    "this is unacceptable",
    "really annoyed",
    "what kind of service is this",
    "pls fix it",
    "sort this out",
    "do something about it",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
    "",
]

# Connectors for multi-label complaints
connectors = [
    " and ",
    ", also ",
    ". Additionally, ",
    ". On top of that, ",
    " plus ",
    ", and also ",
    " & ",
    ". Also ",
]


def apply_random_casing(text):
    """Randomly apply different casing to simulate real user input."""
    r = random.random()
    if r < 0.4:
        return text.lower()
    elif r < 0.7:
        return text  # original
    elif r < 0.85:
        return text.upper()
    else:
        return text.title()


def maybe_add_filler(text):
    """Optionally prepend or append a filler phrase."""
    filler = random.choice(fillers)
    if not filler:
        return text

    if random.random() < 0.5:
        return f"{filler}, {text}"
    else:
        return f"{text}, {filler}"


data = []

for _ in range(2000):
    num_categories = random.choices([1, 2, 3], weights=[0.55, 0.35, 0.10])[0]
    chosen = random.sample(categories, min(num_categories, len(categories)))

    parts = [random.choice(templates[c]) for c in chosen]
    connector = random.choice(connectors) if len(parts) > 1 else ""
    text = connector.join(parts)

    # Apply random transformations
    text = apply_random_casing(text)
    text = maybe_add_filler(text)

    # Occasionally add typos / abbreviations
    if random.random() < 0.15:
        replacements = {
            "not": "nt",
            "please": "pls",
            "working": "wrking",
            "because": "bc",
            "account": "acc",
            "problem": "prob",
            "connection": "conn",
        }
        for old, new in replacements.items():
            if random.random() < 0.3:
                text = text.replace(old, new)

    data.append({"text": text, "labels": ",".join(chosen)})

df = pd.DataFrame(data)
df.to_csv("complaints_dataset.csv", index=False)

print(f"Dataset generated: {len(df)} rows")
print(f"Sample entries:")
for _, row in df.sample(5).iterrows():
    print(f"  [{row['labels']}] {row['text']}")
