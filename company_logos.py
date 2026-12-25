#!/usr/bin/env python3
"""Build a company list from the DLT header CSV and download logos/<logoKey>.png.

Setup:  pip install requests beautifulsoup4 pillow
Run:    python company_logos.py            (CSV and india-sms-brands.json in this folder)
"""
import argparse, csv, datetime, hashlib, io, json, re, time
from pathlib import Path
from urllib.parse import urljoin

BASE = "https://companieslogo.com"
INDEX = BASE + "/logos/india/"
SUFFIX = re.compile(r"[\s,]+(limited|ltd|private|pvt|incorporated|inc|llp|plc)\.?$", re.I)

# company keys per category; add the key of each new company here
CATEGORIES = {
    "Bank": "hdfc icici sbi axis kotak pnb bob canara union idfcfirst indusind yesbank federal citi hsbc",
    "Finance": "scapia amex sbicard bobcard bajajfinserv iciciprumf hdfcmf canararobeco poonawalla adityabirlacapital bankbazaar wintwealth groww zerodha protean kfintech nse scripbox",
    "Insurance": "hdfclife lic icicilombard hdfcergo policybazaar",
    "Payment": "paytm phonepe googlepay amazonpay cred payzapp mobikwik freecharge razorpay bhim",
    "Benefits": "pluxee",
    "Telecom": "airtel jio vi bsnl actfibernet",
    "E-commerce": "amazon flipkart myntra ajio meesho nykaa snapdeal tatacliq firstcry bigbasket blinkit zepto",
    "Food": "swiggy zomato dominos licious",
    "Healthcare": "tata1mg apollo pharmeasy netmeds healthkart healthians davaindia narayanahealth",
    "Retail": "croma vishalmegamart",
    "Technology": "samsungshop google",
    "Logistics": "delhivery bluedart ekart shadowfax xpressbees dtdc nimbuspost",
    "Government": "indiapost irctc indianrailways incometax epfo uidai digilocker cersai cowin mygov",
    "Aviation": "indigo spicejet akasaair airindia vistara",
    "Travel": "makemytrip goibibo cleartrip redbus ixigo",
    "Transport": "uber ola rapido",
    "Energy": "gailgas",
    "Media": "netflix sonyliv hotstar spotify youtube",
    "Messaging": "whatsapp telegram",
    "Social Media": "instagram linkedin",
    "Services": "truecaller justdial",
    "Real Estate": "nobrokerhood",
}
CATEGORY_OF = {k: c for c, keys in CATEGORIES.items() for k in keys.split()}

# company key -> page slug on companieslogo.com, when the names differ
SLUGS = {"lic": "life-insurance-corporation-of-india", "indigo": "interglobe-aviation"}


def shorten(name):
    """Remove trailing legal suffixes such as 'Pvt. Ltd.'."""
    name = re.sub(r"\s*\((the|i|india)\)\s*$", "", " ".join(name.split()), flags=re.I)
    while True:
        cut = SUFFIX.sub("", name).strip(" ,.&")
        if cut == name or not cut:
            return name
        name = cut


def key(name):
    return re.sub(r"[^a-z0-9]", "", shorten(name).lower().replace("&", "and"))


def get(session, url, delay):
    time.sleep(delay)                             # be polite to the site
    r = session.get(url, timeout=30)
    r.raise_for_status()
    return r


def load_index(session, delay):
    """Return {match_key: company_page_url} for all India listing pages."""
    from bs4 import BeautifulSoup
    found, seen = {}, set()
    for page in range(1, 200):
        url = INDEX if page == 1 else f"{INDEX}?page={page}"
        try:
            soup = BeautifulSoup(get(session, url, delay).text, "html.parser")
        except Exception as e:
            print("Stopped paging:", e)
            break
        new = 0
        for a in soup.find_all("a", href=re.compile(r"^(https://companieslogo\.com)?/[^/]+/logo/$")):
            link = urljoin(BASE, a["href"])
            if link in seen:
                continue
            seen.add(link)
            new += 1
            slug = link.rstrip("/").split("/")[-2]
            label = re.sub(r"\s*(PNG|SVG)+\s*$", "", a.get_text(" ", strip=True))
            for text in (label, re.sub(r"\(.*?\)", "", label), slug):
                if key(text):
                    found.setdefault(key(text), link)
        if not new:
            break
    print(f"Indexed {len(seen)} companies")
    return found


def icon_url(html):
    """First square icon PNG: not the full-size (_BIG) or dark (.D) version."""
    for src in re.findall(r'(?:src|href|content)="([^"]*/img/orig/[^"]+\.png[^"]*)"', html):
        file = src.split("?")[0].rsplit("/", 1)[-1]
        if "_BIG" not in file and ".D-" not in file:
            return urljoin(BASE, src.replace("&amp;", "&"))
    return None


def to_square(raw, size):
    """Trim empty borders, then pad (never stretch or crop) to a square."""
    from PIL import Image
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    img = img.crop(img.getchannel("A").getbbox() or (0, 0, *img.size))
    side = max(img.size)
    if side < 48:
        raise ValueError(f"image too small ({side}px)")
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
    size = min(size, max(side, 128))
    return canvas.resize((size, size), Image.LANCZOS)


# first match wins, so keep the more specific rules higher
RULES = [
    ("Bank", r"\bBANK(ING)?\b|SAHAKARI BANK|GRAMIN BANK"),
    ("Insurance", r"INSURANCE|ASSURANCE"),
    ("Government", r"\bGOVT?\b|GOVERNMENT|MINISTRY|DEPARTMENT|DEPT\b|DIRECTORATE|COMMISSION|MUNICIPAL|NAGAR (NIGAM|PALIKA)|PANCHAYAT|POLICE|AUTHORITY|INFORMATICS CENTRE|\bBOARD\b|SECRETARIAT|COLLECTOR|TREASUR|RAILWAY"),
    ("Education", r"SCHOOL|COLLEGE|UNIVERSITY|VIDYA|EDUCATION|ACADEMY|INSTITUTE|SHIKSHA|CLASSES|LEARNING|EDUTECH"),
    ("Healthcare", r"HOSPITAL|CLINIC|HEALTH|PHARMA|MEDIC|DIAGNOSTIC|DENTAL|PATHOLOG|SCAN CENT|\bLABS?\b"),
    ("Finance", r"FINANC|FINSERV|FINCORP|FINVEST|CAPITAL|SECURITIES|MUTUAL FUND|ASSET MANAGE|INVEST|BROK(ING|ERS?)\b|CREDIT|NIDHI|CHIT|\bLOANS?\b|WEALTH|STOCK|COMMODIT|SOCIETY|PATSANSTHA|PATPEDHI|LEASING|PAISA"),
    ("Payment", r"PAYMENT|\bPAY\b|WALLET|FINTECH"),
    ("Telecom", r"TELECOM|AIRTEL|INFOCOMM|BROADBAND|FIBERNET|CABLE|TELE ?SERVICES|COMMUNICATIONS?\b"),
    ("Energy", r"ENERGY|POWER|ELECTRIC(ITY)?\b|PETROL|\bGAS\b|SOLAR|VIDYUT|FUELS?\b"),
    ("Automobile", r"MOTORS?\b|AUTOMOBILE|AUTOMOTIVE|\bAUTOS?\b|VEHICLE|\bCARS?\b|HYUNDAI|MARUTI|HONDA|TOYOTA"),
    ("Logistics", r"LOGISTIC|COURIER|CARGO|EXPRESS|TRANSPORT|SHIPPING|MOVERS"),
    ("Travel", r"TRAVEL|\bTOURS?\b|TOURISM|HOLIDAY|AIRLINES?|AVIATION"),
    ("Food", r"FOODS?\b|RESTAURANT|CATER|BAKER|SWEETS|DAIRY|\bMILK\b|CAFE|KITCHEN"),
    ("Hospitality", r"HOTELS?\b|RESORT|HOSPITALITY|\bCLUB\b"),
    ("Real Estate", r"REALTY|REAL ?ESTATE|BUILDER|DEVELOPERS|PROPERT|HOUSING|INFRA(STRUCTURE)?\b|CONSTRUCTION"),
    ("Retail", r"RETAIL|\bMART\b|STORES?\b|TRADERS?\b|TRADING|JEWEL|SILKS|TEXTILE|FASHION|GARMENT|AGENCIES|ENTERPRISES|BAZAAR|SHOP"),
    ("Media", r"MEDIA|ENTERTAINMENT|BROADCAST|\bTV\b|NEWS|PUBLICATION"),
    ("Technology", r"TECH|SOFTWARE|INFOTECH|SOLUTIONS|SYSTEMS|DIGITAL|\bINFO|CONSULTANCY|DATA|\bWEB|\bSOFT"),
    ("Manufacturing", r"INDUSTR|STEEL|CEMENT|CHEMICAL|MANUFACTUR|\bMILLS?\b|POLYMER|ENGINEER"),
    ("Non-profit", r"TRUST|FOUNDATION|ASSOCIATION|MISSION|SANSTHA|CHARIT"),
]
VOWELLESS = re.compile(r"\b[B-DF-HJ-NP-TV-XZ]{2,5}\b")
TITLES = {"PVT": "Pvt", "LTD": "Ltd", "DR": "Dr", "MR": "Mr", "ST": "St", "SRI": "Sri", "SHRI": "Shri"}


ACRONYMS = {"ITC", "TCS", "HDFC", "ICICI", "SBI", "NTPC", "DLF", "HCL", "JSW", "TVS", "LIC",
            "ACL", "KG", "UCO", "IDBI", "IDFC", "BSE", "NSE", "ONGC", "IRCTC", "AU", "RBL"}
SMALL_WORDS = {"of", "and", "the", "for", "in"}


def proper_case(name):
    mixed = not (name.isupper() or name.islower())
    out = []
    for i, word in enumerate(name.split()):
        bare = word.strip(".,()").upper()
        if bare in ACRONYMS or "." in word[:-1]:
            out.append(word.upper())
        elif mixed and word != word.lower():
            out.append(word)
        elif i and word.lower() in SMALL_WORDS:
            out.append(word.lower())
        else:
            out.append(re.sub(r"[A-Za-z]+('[A-Za-z]+)?", lambda m: m[0].capitalize(), word))
    return " ".join(out)


def clean(legal):
    name = re.sub(r"^\s*M/S\.?\s*", "", legal, flags=re.I)
    return shorten(re.sub(r"\b(PVT|PRIVATE)\.(?=\S)", r"\1 ", name, flags=re.I).strip(' "'))


def display(name):
    out = proper_case(name)
    for word in set(VOWELLESS.findall(name.upper())):
        if word not in TITLES:
            out = re.sub(rf"\b{word}\b", word, out, flags=re.I)
    return out


def categorize(legal):
    return next((c for c, rule in RULES if re.search(rule, legal.upper())), "Other")


def build(csv_path, registry_path, out_path):
    """Curated entries are kept; every CSV header is added to one company."""
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    brands = data["brands"]
    for b in brands:
        b["category"] = CATEGORY_OF.get(b["key"]) or b.get("category") or "Other"
        b.setdefault("logoKey", b["key"])
    by_name = {key(b["name"]): b for b in brands}
    by_header = {h.upper(): b for b in brands for h in b["dltIds"]}
    used = {b["key"] for b in brands}
    with open(csv_path, newline="", encoding="utf-8-sig", errors="replace") as f:
        for row in csv.DictReader(f):
            header = row["Header"].strip()
            legal = " ".join(row["Principal Entity Name"].split())
            if not header or not legal:
                continue
            name = clean(legal)
            k = key(name) or re.sub(r"\W", "", legal.lower()) or header.lower()
            brand = by_header.get(header.upper()) or by_name.get(k)
            if brand is None:
                unique, n = k[:60], 2
                while unique in used:
                    unique, n = f"{k[:60]}{n}", n + 1
                used.add(unique)
                shown = display(name)
                brand = {"key": unique, "name": shown, "domains": [], "dltIds": [],
                         "aliases": [shown],
                         "color": "#" + hashlib.md5(unique.encode()).hexdigest()[:6],
                         "logoKey": unique, "category": categorize(legal)}
                brands.append(brand)
                by_name[k] = brand
            if header.upper() not in by_header:
                brand["dltIds"].append(header)
                by_header[header.upper()] = brand
    data["version"] += 1
    data["updated"] = datetime.date.today().isoformat()
    out_path.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    return data


def fetch_logo(session, brand, index, args):
    """companieslogo.com first, then the icon for the company's own domain."""
    slug = SLUGS.get(brand["key"])
    page = f"{BASE}/{slug}/logo/" if slug else index.get(key(brand["name"]))
    if page:
        try:
            url = icon_url(get(session, page, args.delay).text)
            if url:
                return to_square(get(session, url, args.delay).content, args.size), "companieslogo"
        except Exception as e:
            print("    companieslogo failed:", e)
    for domain in brand.get("domains", []):
        url = f"https://www.google.com/s2/favicons?domain={domain}&sz=256"
        try:
            return to_square(get(session, url, args.delay).content, args.size), "domain icon"
        except Exception as e:
            print(f"    {domain}: {e}")
    return None, None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", default="SMS_header_companies.csv")
    p.add_argument("--registry", default="india-sms-brands.json", help="curated list")
    p.add_argument("--json", default="india-sms-brands-full.json", help="output file")
    p.add_argument("--out", default="logos")
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--delay", type=float, default=1.5)
    p.add_argument("--no-logos", action="store_true", help="only build the JSON")
    p.add_argument("--force", action="store_true", help="replace existing logo files")
    args = p.parse_args()

    data = build(args.csv, Path(args.registry), Path(args.json))
    print(f"{len(data['brands'])} companies, registry version {data['version']}")
    if args.no_logos:
        return

    import requests
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0 (logo-fetch script)"
    index = load_index(session, args.delay)
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    missing, done = [], set()
    for brand in data["brands"]:
        name = brand["logoKey"]
        target = out / f"{name}.png"
        if name in done or (target.exists() and not args.force):
            continue
        image, source = fetch_logo(session, brand, index, args)
        if image:
            image.save(target)
            done.add(name)
            print(f"OK   {name}.png  ({source})")
        else:
            missing.append(name)
    Path("missing_logos.txt").write_text("\n".join(missing), encoding="utf-8")
    print(f"Done. Missing {len(missing)}, listed in missing_logos.txt")


if __name__ == "__main__":
    main()
