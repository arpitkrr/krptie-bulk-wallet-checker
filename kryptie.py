#!/usr/bin/env python3
# kryptie v8.6 -- pip install eth-account requests cryptography
# EVM: Zerion primary + Ankr-NFT + Moralis-hist | SOL: fixed decimal + better pipeline
# Solana: Helius RPC + getTokenAccountsByOwner + Jupiter prices
# NEW: Zerion DeFi positions | better banner | retry logic | Tron | improved spam filter
import re, time, csv, sys, hmac, hashlib, struct, unicodedata, base64
from collections import defaultdict
from datetime import datetime, timezone, timedelta
import requests

# ═══════════════ CONFIG ════════════════════════════════════════
ANKR_KEY    = '2758587f7985139fde1625aa7bd81e627cf661f1577ad67e3c043ecce8548c8b'
HELIUS_KEY  = '7121d3d7-ff58-4013-a238-a34cf0561d0a'
MORALIS_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJub25jZSI6IjgyMzgwMWY1LWZhYzgtNGY4NS05YTZmLTgxOGQzZTBhNWEzZiIsIm9yZ0lkIjoiNTAyNjQxIiwidXNlcklkIjoiNTE3MTkyIiwidHlwZUlkIjoiYzk3OWI1YjgtMWQ4NS00ZmRiLWFiYWUtZGY0ZmMzZjAwOWMxIiwidHlwZSI6IlBST0pFQ1QiLCJpYXQiOjE3NzIyMTMzMjcsImV4cCI6NDkyNzk3MzMyN30.PQmihzUyT6CuBFXL-yAAvEZ4Gdn0G3-lo0FoJg3iv34'
ZERION_KEY  = 'zk_2b39039ecfcf44debd8ee988c0d8ef6e'
INPUT_FILE  = 'wallets.txt'
OUT_REPORT  = 'kryptie_report.csv'
OUT_NFTS    = 'kryptie_nfts.csv'
OUT_HISTORY = 'kryptie_history.csv'
OUT_SUMMARY = 'kryptie_summary.csv'
OUT_HITS    = 'kryptie_HITS.csv'
OUT_DEFI    = 'kryptie_defi.csv'
SLEEP       = 0.35
ONE_YEAR_AGO = int((datetime.now(timezone.utc) - timedelta(days=365)).timestamp())
ANKR_URL    = 'https://rpc.ankr.com/multichain/' + ANKR_KEY
HELIUS_URL  = 'https://mainnet.helius-rpc.com/?api-key=' + HELIUS_KEY
ZERION_URL  = 'https://api.zerion.io/v1'
ZERION_HDR  = {'Authorization': 'Basic ' + base64.b64encode((ZERION_KEY + ':').encode()).decode(), 'accept': 'application/json'}
MOR_HDR     = {'X-API-Key': MORALIS_KEY, 'accept': 'application/json'}
MOR_CHAINS  = ['0x1','0x38','0x89','0xa4b1','0xa','0x2105','0xa86a','0xe708','0x82750']

ZERION_CHAINS = {
    'ethereum': 'ethereum', 'binance-smart-chain': 'bsc',
    'polygon': 'polygon', 'arbitrum': 'arbitrum', 'optimism': 'optimism',
    'base': 'base', 'avalanche': 'avalanche', 'fantom': 'fantom',
    'gnosis': 'gnosis', 'celo': 'celo', 'linea': 'linea',
    'scroll': 'scroll', 'zksync-era': 'zksync', 'polygon-zkevm': 'polygon-zkevm',
    'mantle': 'mantle', 'blast': 'blast', 'mode': 'mode',
    'aurora': 'aurora', 'moonbeam': 'moonbeam', 'moonriver': 'moonriver',
    'boba': 'boba', 'metis': 'metis', 'cronos': 'cronos',
}


# ═══════════════ BANNER ════════════════════════════════════════
def banner():
    g,y,c,r,m = '\033[92m','\033[93m','\033[96m','\033[0m','\033[95m'
    b = '\033[94m'
    print(g + ' \u2588\u2588\u2557  \u2588\u2588\u2557\u2588\u2588\u2588\u2588\u2588\u2588\u2557 \u2588\u2588\u2557   \u2588\u2588\u2557\u2588\u2588\u2588\u2588\u2588\u2588\u2557 \u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2557\u2588\u2588\u2557\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2557')
    print(g + ' \u2588\u2588\u2551 \u2588\u2588\u2554\u255d\u2588\u2588\u2554\u2550\u2550\u2588\u2588\u2557\u255a\u2588\u2588\u2557 \u2588\u2588\u2554\u255d\u2588\u2588\u2554\u2550\u2550\u2588\u2588\u2557\u255a\u2550\u2550\u2588\u2588\u2554\u2550\u2550\u255d\u2588\u2588\u2551\u2588\u2588\u2554\u2550\u2550\u2550\u2550\u255d')
    print(c + ' \u2588\u2588\u2588\u2588\u2588\u2554\u255d \u2588\u2588\u2588\u2588\u2588\u2588\u2554\u255d \u255a\u2588\u2588\u2588\u2588\u2554\u255d \u2588\u2588\u2588\u2588\u2588\u2588\u2554\u255d   \u2588\u2588\u2551   \u2588\u2588\u2551\u2588\u2588\u2588\u2588\u2588\u2557  ')
    print(c + ' \u2588\u2588\u2554\u2550\u2588\u2588\u2557 \u2588\u2588\u2554\u2550\u2550\u2588\u2588\u2557  \u255a\u2588\u2588\u2554\u255d  \u2588\u2588\u2554\u2550\u2550\u2550\u255d    \u2588\u2588\u2551   \u2588\u2588\u2551\u2588\u2588\u2554\u2550\u2550\u255d  ')
    print(m + ' \u2588\u2588\u2551  \u2588\u2588\u2557\u2588\u2588\u2551  \u2588\u2588\u2551   \u2588\u2588\u2551   \u2588\u2588\u2551        \u2588\u2588\u2551   \u2588\u2588\u2551\u2588\u2588\u2588\u2588\u2588\u2588\u2588\u2557')
    print(m + ' \u255a\u2550\u255d  \u255a\u2550\u255d\u255a\u2550\u255d  \u255a\u2550\u255d   \u255a\u2550\u255d   \u255a\u2550\u255d        \u255a\u2550\u255d   \u255a\u2550\u255d\u255a\u2550\u2550\u2550\u2550\u2550\u2550\u255d')
    print()
    print(y + '  ╔' + '═'*58 + '╗')
    print(y + '  ║  v8.0  │  EVM 65+ chains  │  Solana  │  Bitcoin  │  Tron  ║')
    print(y + '  ║  Zerion DeFi  │  NFTs  │  Tx History  │  Spam Filter  ║')
    print(y + '  ╚' + '═'*58 + '╝')
    print(r)

# ═══════════════ HELPERS ═══════════════════════════════════════
def sf(v, d=0.0):
    try:
        s = str(v).strip()
        return float(s) if s not in ('','None','null','nan') else d
    except: return d

def fmt_ts(ts):
    try: return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
    except: return ''

def retry(fn, *args, tries=4, delay=1.5, **kwargs):
    for i in range(tries):
        try:
            r = fn(*args, **kwargs)
            if hasattr(r, 'status_code') and r.status_code == 429:
                time.sleep(6 * (i+1)); continue
            return r
        except Exception as e:
            if i == tries-1: raise
            time.sleep(delay * (i+1))

# ═══════════════ SPAM FILTER ═══════════════════════════════════
SPAM_KW = [
    # action words
    'visit','claim','reward','airdrop','free','bonus','voucher',
    'redeem','promo','special','gift','lucky','winner','drop',
    'phishing','hack','scam','fake','rug','honeypot',
    # messaging/social
    'www.','http','t.me','discord','telegram','whatsapp',
    'bio.link','bit.ly','tinyurl','linktr.ee',
    # ALL common TLDs — domain-name tokens are ALWAYS spam
    '.com','.org','.net','.io','.xyz','.lol','.cfd','.top',
    '.site','.vip','.club','.info','.biz','.co','.app',
    '.finance','.exchange','.trade','.swap','.money','.cash',
    '.gg','.cc','.me','.us','.uk','.cn','.ru',
    # call-to-action phrases
    'swap your','claim on','claim at','go to','visit us',
    'connect wallet','approve','authorize',
    # suspicious chars
    '$','#','!','[',']','(',')','\\',
]
WHITELIST = {
    'ETH','WETH','BTC','WBTC','BNB','WBNB','MATIC','WMATIC','SOL','WSOL',
    'AVAX','WAVAX','FTM','ARB','OP','TRX','WTRX',
    'USDT','USDC','DAI','BUSD','FRAX','TUSD','USDP','GUSD','USDD','FDUSD',
    'LINK','UNI','SUSHI','AAVE','COMP','MKR','SNX','CRV','BAL','YFI',
    'DOGE','SHIB','PEPE','FLOKI','CAKE','ADA','DOT','ATOM','NEAR','ICP',
    'APT','SUI','SEI','TIA','INJ','RNDR','FET','OCEAN','GRT','LDO',
    'RPL','RETH','STETH','CBETH','FRXETH','WSTETH','EZETH',
    'ONDO','ENA','ETHFI','PENDLE','JTO','PYTH','W','KMNO',
}

# All known TLD suffixes for fast dot-check
ALL_TLDS = {'.com','.org','.net','.io','.xyz','.lol','.cfd','.top',
            '.site','.vip','.club','.info','.biz','.co','.app',
            '.finance','.exchange','.trade','.swap','.money','.cash',
            '.gg','.cc','.me','.us','.uk','.cn','.ru'}

def is_spam(sym, name='', bal=0, usd=0):
    SYM = str(sym).upper().strip()
    if SYM in WHITELIST: return False
    s     = str(sym).lower().strip()
    n     = str(name).lower().strip()
    combo = s + ' ' + n

    # Domain-name token: contains a dot followed by known TLD  e.g. BGGB.org / TBBT.org
    for tld in ALL_TLDS:
        if tld in combo: return True

    # Keyword match
    if any(k in combo for k in SPAM_KW): return True

    # Huge supply with unknown token (BSC spam classic)
    if bal > 500_000 and usd > 50: return True

    # Micro-dust inflated USD
    if bal < 0.001 and usd > 5: return True

    # Absurd price per token
    if bal > 0 and usd > 0 and (usd / bal) > 100_000: return True

    # Large USD value but near-zero price per token (worthless mass airdrop)
    if usd > 200 and bal > 0 and (usd / bal) < 0.01: return True

    # Round-number large balance with >$100 fake value (e.g. exactly 80000 or 50000 tokens)
    if usd > 100 and bal > 1000 and bal == int(bal) and SYM not in WHITELIST: return True

    return False

# ═══════════════ BIP39 ═════════════════════════════════════════
BIP39 = set('abandon ability able about above absent absorb abstract absurd abuse access accident account accuse achieve acid acoustic acquire across act action actor actress actual adapt add addict address adjust admit adult advance advice aerobic afford afraid again age agent agree ahead aim air airport aisle alarm album alcohol alert alien all alley allow almost alone alpha already also alter always amateur amazing among amount amused analyst anchor ancient anger angle angry animal ankle announce annual another answer antenna antique anxiety any apart apology appear apple approve april arch arctic area arena argue arm armed armor army around arrange arrest arrive arrow art artefact artist artwork ask aspect assault asset assist assume asthma athlete atom attack attend attitude attract auction audit august aunt author auto autumn average avocado avoid awake aware away awesome awful awkward axis baby bachelor bacon badge bag balance balcony ball bamboo banana banner bar barely bargain barrel base basic basket battle beach bean beauty because become beef before begin behave behind believe below belt bench benefit best betray better between beyond bicycle bid bike bind biology bird birth bitter black blade blame blanket blast bleak bless blind blood blossom blow blue blur blush board boat body boil bomb bone book boost border boring borrow boss bottom bounce box boy bracket brain brand brave breeze brick bridge brief brisk broccoli broken bronze broom brother brown brush bubble buddy budget buffalo build bulb bulk bullet bundle bunker burden burger burst bus business busy butter buyer buzz cabbage cabin cable cactus cage cake call calm camera camp can canal cancel candy cannon canvas canyon capable capital captain car carbon card cargo carpet carry cart case cash casino castle casual cat catalog catch category cattle caught cause caution cave ceiling celery cement census century cereal certain chair chaos chapter charge chase chat cheap check cheese chef cherry chest chicken chief child chimney choice choose chronic chuckle chunk cigar cinnamon circle citizen city civil claim clap clarify claw clay clean clerk clever click client cliff climb clinic clip clock clog close cloth cloud clown club clump cluster clutch coach cobalt code coffee coil coin collect color column combine come comfort comic common company concert conduct confirm congress connect consider control convince cook cool copper copy coral core corn correct cost cotton couch country couple course cousin cover coyote crack cradle craft cram crane crash crater crawl crazy cream credit creek crew cricket crime crisp critic cross crouch crowd crucial cruel cruise crumble crunch crush cry crystal cube culture cup cupboard curious current curtain curve cushion custom cute cycle dad damage damp dance danger daring dash daughter dawn day deal debate debris decade december decide decline decorate decrease deer defense define defy degree delay deliver demand demise denial dentist deny depart depend deposit depth deputy derive describe desert design desk despair destroy detail detect develop device devote diagram dial diamond diary dice diesel diet differ digital dignity dilemma dinner dinosaur direct dirt disagree discover disease dish dismiss disorder display distance divert divide divorce dizzy doctor document dog doll dolphin domain donate donkey donor door dose double dove draft dragon drama drastic draw dream dress drift drill drink drip drive drop drum dry duck dumb dune during dust dutch duty dwarf dynamic eager eagle early earn earth easily east easy echo ecology edge edit educate effort egg eight either elbow elder electric elegant element elephant elite else embark embody embrace emerge emotion employ empower empty enable enact endless endorse enemy engage engine enhance enjoy enlist enough enrich enroll ensure enter entire entry envelope episode equal equip erase erode erosion error erupt escape essay essence estate eternal ethics evidence evil evoke evolve exact example excess exchange excite exclude exercise exhaust exhibit exile exist exit exotic expand expire explain expose express extend extra eye fable face faculty faint faith fall false fame family famous fan fancy fantasy far fashion fat fatal father fatigue fault favorite feature february federal fee feed feel feet fellow felt fence festival fetch fever few fiber fiction field figure file film filter final find fine finger finish fire firm first fiscal fish fit fitness fix flag flame flash flat flavor flee flight flip float flock floor flower fluid flush fly foam focus fog foil follow food foot force forest forget fork fortune forum forward fossil foster found fox fragile frame frequent fresh friend fringe frog front frost frown frozen fruit fuel fun funny furnace fury future gadget gain galaxy gallery game gap garbage garden garlic garment gas gasp gate gather gauge gaze general genius genre gentle ghost giant gift giggle ginger giraffe girl give glad glance glare glass glide glimpse globe gloom glory glove glow glue goat goddess gold good goose gorilla gospel gossip govern gown grab grace grain grant grape grass gravity great green grid grief grit grocery group grow grunt guard guide guilt guitar gun gym habit hair half hamster hand happy harsh harvest hat have hawk hazard head health heart heavy hedgehog height hello helmet help hen hero hidden high hill hint hip hire history hobby hockey hold hole holiday hollow home honey hood hope horn hospital host hour hover hub huge human humble humor hundred hungry hunt hurdle hurry hurt husband hybrid ice icon ignore ill illegal image imitate immense immune impact impose improve impulse inbox increase index indicate indoor industry infant inflict inform inhale inject inner innocent input inquiry insane insect inside inspire install intact interest into invest invite involve iron island isolate issue item ivory jacket jaguar jar jazz jealous jelly jewel job join joke journey joy judge juice jump jungle junior junk just kangaroo keen keep ketchup key kick kid kingdom kiss kit kitchen kite kitten kiwi knee knife knock know lab ladder lady lake lamp language laptop large later laugh laundry lava law lawn lawsuit layer lazy leader leaf learn leave lecture left leg legal legend leisure lemon lend length lens leopard lesson letter light like limb limit link lion liquid list little live lizard load loan lobster local lock logic lonely long loop lottery loud lounge love loyal lucky luggage lumber lunar lunch luxury lyrics machine mad magic magnet maid main mammal mango mansion manual maple marble match matrix matter maximum maze meadow mean medal media melody melt member memory mention menu mercy merge merit merry mesh message metal method middle midnight milk million mimic mind minimum minor minute miracle miss mixed mixture mobile model modify mom monitor monkey monster month moon moral mother motion motor mountain mouse move movie much muffin mule multiply muscle museum mushroom music must mutual myself mystery naive name napkin narrow nasty nature near neck need negative neglect neither nephew nerve network news next nice night noble noise nominee noodle normal north notable note nothing notice novel now nuclear number nurse nut oak obey object oblige obscure obtain ocean offer office often oil okay old olive olympic omit once onion open opera oppose option orange orbit orchard order ordinary organ orient original orphan ostrich other outdoor outside oval over own oyster ozone paddle page pair palace palm panda panel panic panther paper parade parent park parrot party pass patch path patrol pause pave payment peace peanut peasant pelican pen penalty pencil people pepper perfect permit person pet phone photo phrase physical piano picnic picture piece pig pigeon pill pilot pink pioneer pipe pistol pitch pizza place planet plastic plate play please pledge pluck plug plunge poem poet point polar pole police pond pony pool popular portion position possible post potato poverty powder power practice praise predict prefer prepare present pretty prevent price pride primary print priority prison private prize problem process produce profit program project promote proof property prosper protect proud provide public pudding pull pulp pulse pumpkin punch pupil puppy purchase purity purpose push put puzzle pyramid quality quantum quarter question quick quit quiz quote rabbit raccoon race rack radar radio rage rail rain raise rally ramp ranch random range rapid rare rate rather raven razor ready real reason rebel rebuild recall receive recipe record recycle reduce reflect reform refuse region regret regular reject relax release relief rely remain remember remind remove render renew rent reopen repair repeat replace report require rescue resemble resist resource response result retire retreat return reunion reveal review reward rhythm ribbon rice rich ride rifle right rigid ring riot ripple risk ritual rival river road roast robot robust rocket romance roof rookie rotate rough round route royal rubber rude rug rule run runway rural sad saddle sadness safe sail salad salmon salon salt salute same sample sand satisfy satoshi sauce sausage save say scale scan scare scatter scene scheme scissors scorpion scout scrap screen script scrub sea search season seat second secret section security seek select sell seminar senior sense sentence series service session settle setup seven shadow shaft shallow share shed shell sheriff shield shift shine ship shiver shock shoe shoot shop short shoulder shove shrimp shrug shudder shy sibling siege sight sign silent silk silly silver similar simple since sing siren sister situate six size ski skill skin skirt skull slab slam sleep slender slice slide slight slim slogan slot slow slush small smart smile smoke smooth snack snake snap sniff snow soap soccer social sock soda soft solar soldier solid solution solve someone song soon sorry soul sound soup source south space spare spatial spawn speak special speed sphere spice spider spike spin spirit split spoil sponsor spoon spray spread spring spy square squeeze squirrel stable stadium staff stage stairs stamp stand start state stay steak steel stem step stereo stick still sting stock stomach stone stop store stream street strike strong struggle student stumble style subject submit subway success such sudden suffer sugar suggest suit summer sun sunny sunset super supply supreme sure surface surge surprise sustain swallow swamp swap swear sweet swift swim swing switch sword symbol symptom syrup table tackle tag tail talent tamper tank tape target task tattoo taxi teach team tell ten tenant tennis tent term test text thank that theme theory there they thing this thought three thrive throw thumb thunder ticket tilt timber time tiny tip tired tissue title toast tobacco today together toilet token tomato tomorrow tone tongue tonight tool tooth top topic topple torch tornado tortoise toss total tourist toward tower town toy track trade traffic tragic train transfer trap trash travel tray treat tree trend trial trick trigger trim trip trophy trouble truck truly trumpet trust truth try tube tuition tumble tuna tunnel turkey turn turtle twelve twenty twice twin twist two type typical ugly umbrella unable unaware uncle uncover under undo unfair unfold unhappy uniform unique universe unknown unlock until unusual unveil update upgrade uphold upon upper upset urban usage use used useful useless usual utility vacant vacuum vague valid valley valve van vanish vapor various vast vault vehicle velvet vendor venture venue verb verify version very veteran viable vibrant vicious victory video view village vintage violin virtual virus visa visit visual vital vivid vocal voice void volcano volume vote voyage wage wagon wait walk wall walnut want warfare warm warrior wash wasp waste water wave way wealth weapon wear weasel wedding weekend weird welcome well west wet whale wheat wheel when where whip whisper wide width wife wild will win window wine wing wink winner winter wire wisdom wise wish witness wolf woman wonder wood wool word world worry worth wrap wreck wrestle wrist write wrong yard year yellow you young youth zebra zero zone zoo'.split())
# Ensure completeness — add any words missing from the embedded list
BIP39.update('life moment opinion manage mention menu possible never next noble noise nominee normal north nothing notice now nuclear number nurse nut oak obey object oblige obscure obtain ocean off often oil okay old omit once onion open oppose option order ordinary orient original other our outside own'.split())

# ═══════════════ BIP39 CORRECTION ══════════════════════════════
BIP39_LIST = sorted(BIP39)

def _lev(a, b):
    if a == b: return 0
    if len(a) < len(b): a, b = b, a
    if not b: return len(a)
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a):
        curr = [i+1]
        for j, cb in enumerate(b):
            curr.append(min(prev[j+1]+1, curr[j]+1, prev[j]+(ca!=cb)))
        prev = curr
    return prev[-1]

def nearest_bip39(word):
    w = word.lower()
    if w in BIP39: return w, 0
    best, bd = w, 99
    for bw in BIP39_LIST:
        if abs(len(bw)-len(w)) > 2: continue
        d = _lev(w, bw)
        if d < bd: best, bd = bw, d
        if d == 1: break
    return best, bd

def is_valid_bip39(phrase):
    """Check if phrase is a valid BIP39 mnemonic with correct checksum."""
    try:
        from eth_account import Account
        Account.enable_unaudited_hdwallet_features()
        Account.from_mnemonic(phrase.strip())
        return True
    except Exception: return False

def correct_phrase(phrase):
    """
    ONLY fixes words that are genuinely NOT in BIP39.
    Never touches valid BIP39 words.
    Returns (corrected_phrase, changes) only if corrected phrase passes checksum.
    """
    words   = phrase.strip().lower().split()
    out     = []
    changes = []
    # Step 1: identify and fix only non-BIP39 words
    for w in words:
        if w in BIP39:
            out.append(w)          # valid BIP39 word — never change
        else:
            best, d = nearest_bip39(w)
            if 1 <= d <= 2:
                out.append(best)
                changes.append('{}->{}'.format(w, best))
            else:
                out.append(w)      # too different — keep as-is
    fixed = ' '.join(out)
    # Step 2: only return corrected phrase if it passes BIP39 checksum
    if changes and is_valid_bip39(fixed):
        return fixed, changes
    # If checksum fails, return original unchanged
    return phrase.strip().lower(), []

# ═══════════════ DETECTION ═════════════════════════════════════
def is_mnemonic(s):
    w = s.strip().split()
    if len(w) not in (12,15,18,21,24): return False
    return sum(1 for x in w if x.lower() in BIP39) >= int(len(w)*0.75)

def is_privkey(s): return bool(re.fullmatch(r'(0x)?[0-9a-fA-F]{64}', s.strip()))
def is_evm(s):     return bool(re.fullmatch(r'0x[0-9a-fA-F]{40}', s.strip()))
def is_tron(s):    return bool(re.fullmatch(r'T[1-9A-HJ-NP-Za-km-z]{33}', s.strip()))
def is_sol(s):
    t = s.strip()
    if len(t) < 32 or len(t) > 44: return False
    if is_evm(t) or is_tron(t) or is_btc(t): return False
    return bool(re.fullmatch(r'[1-9A-HJ-NP-Za-km-z]{32,44}', t))
def is_btc(s):
    t = s.strip()
    return t.startswith('bc1') or bool(re.fullmatch(r'[13][a-km-zA-HJ-NP-Z1-9]{25,34}', t))

# ═══════════════ LOADER ════════════════════════════════════════
def load_wallets(path):
    with open(path, encoding='utf-8', errors='ignore') as f:
        raw = [l.rstrip() for l in f]
    entries = []; buf = []
    def flush():
        if buf: entries.append(' '.join(buf)); buf.clear()
    for line in raw:
        s = line.strip()
        if not s or s.startswith('#'): flush(); continue
        words = s.split()
        if all(re.match(r'^[a-z]+$', ww) for ww in words) and 1 <= len(words) <= 24:
            buf.extend(words)
            if len(buf) in (12,15,18,21,24): flush()
            elif len(buf) > 24: flush()
        else:
            flush(); entries.append(s)
    flush()
    return entries

# ═══════════════ SLIP-0010 SOL ═════════════════════════════════
def _slip10_master(seed):
    h = hmac.new(b'ed25519 seed', seed, hashlib.sha512).digest()
    return h[:32], h[32:]

def _slip10_child(key, cc, index):
    idx = index | 0x80000000
    data = bytes([0]) + key + struct.pack('>I', idx)
    h = hmac.new(cc, data, hashlib.sha512).digest()
    return h[:32], h[32:]

def _slip10_derive(seed, path):
    key, cc = _slip10_master(seed)
    for p in path.strip('m/').split('/'):
        key, cc = _slip10_child(key, cc, int(p.rstrip("'")))
    return key

def _phrase_to_seed(phrase):
    p = unicodedata.normalize('NFKD', phrase.strip())
    s = unicodedata.normalize('NFKD', 'mnemonic')
    return hashlib.pbkdf2_hmac('sha512', p.encode('utf-8'), s.encode('utf-8'), 2048)

def _base58(data):
    AL = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    n = int.from_bytes(data, 'big'); out = ''
    while n > 0: out = AL[n % 58] + out; n //= 58
    return '1' * (len(data) - len(data.lstrip(b'\x00'))) + out

def _sol_from_seed(phrase):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    seed = _phrase_to_seed(phrase)
    priv = _slip10_derive(seed, "m/44'/501'/0'/0'")
    pub = Ed25519PrivateKey.from_private_bytes(priv).public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return _base58(pub)

# ═══════════════ BIP84 BTC ═════════════════════════════════════
def _bip32_master(seed):
    h = hmac.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    return h[:32], h[32:]

def _bip32_child(key_bytes, cc, index):
    from cryptography.hazmat.primitives.asymmetric.ec import SECP256K1, derive_private_key
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from cryptography.hazmat.backends import default_backend
    priv_int = int.from_bytes(key_bytes, 'big')
    privkey  = derive_private_key(priv_int, SECP256K1(), default_backend())
    pub = privkey.public_key().public_bytes(Encoding.X962, PublicFormat.CompressedPoint)
    data = (bytes([0]) + key_bytes if index >= 0x80000000 else pub) + struct.pack('>I', index)
    h = hmac.new(cc, data, hashlib.sha512).digest()
    il = int.from_bytes(h[:32], 'big')
    N  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    return ((il + priv_int) % N).to_bytes(32, 'big'), h[32:]

def _bech32_encode(hrp, witver, witprog):
    GEN = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    CS  = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'
    def polymod(v):
        chk = 1
        for x in v:
            b = chk >> 25; chk = (chk & 0x1ffffff) << 5 ^ x
            for i in range(5): chk ^= GEN[i] if (b >> i) & 1 else 0
        return chk
    def hrpx(h): return [ord(c) >> 5 for c in h] + [0] + [ord(c) & 31 for c in h]
    def cvt(data, fb, tb):
        acc = bits = 0; out = []
        for v in data:
            acc = (acc << fb) | v; bits += fb
            while bits >= tb: bits -= tb; out.append((acc >> bits) & ((1 << tb)-1))
        if bits: out.append((acc << (tb-bits)) & ((1 << tb)-1))
        return out
    data = [witver] + cvt(list(witprog), 8, 5)
    pm = polymod(hrpx(hrp) + data + [0]*6) ^ 1
    chk = [(pm >> 5*(5-i)) & 31 for i in range(6)]
    return hrp + '1' + ''.join(CS[d] for d in data + chk)

def _btc_from_seed(phrase):
    from cryptography.hazmat.primitives.asymmetric.ec import SECP256K1, derive_private_key
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from cryptography.hazmat.backends import default_backend
    seed = _phrase_to_seed(phrase)
    key, cc = _bip32_master(seed)
    for idx in [0x80000000|84, 0x80000000|0, 0x80000000|0, 0, 0]:
        key, cc = _bip32_child(key, cc, idx)
    priv_int = int.from_bytes(key, 'big')
    pub = derive_private_key(priv_int, SECP256K1(), default_backend()).public_key().public_bytes(Encoding.X962, PublicFormat.CompressedPoint)
    h160 = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
    return _bech32_encode('bc', 0, h160)

# ═══════════════ DERIVATION ════════════════════════════════════
def derive_evm(phrase):
    try:
        from eth_account import Account
        Account.enable_unaudited_hdwallet_features()
        a = Account.from_mnemonic(phrase.strip())
        return a.address, a.key.hex()
    except Exception as e:
        return None, str(e)

def _sol_addr_from_path(phrase, path):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    seed = _phrase_to_seed(phrase)
    priv = _slip10_derive(seed, path)
    pub  = Ed25519PrivateKey.from_private_bytes(priv).public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return _base58(pub)

SOL_PATHS = [
    "m/44'/501'/0'/0'",   # Phantom (most common)
    "m/44'/501'/0'",       # Solflare legacy
    "m/44'/501'/0'/1'",   # Phantom account 2
    "m/44'/501'/1'/0'",   # alternate account
]

def derive_sol(phrase):
    # Try built-in SLIP-0010 with multiple paths
    for path in SOL_PATHS:
        try:
            addr = _sol_addr_from_path(phrase, path)
            if addr: return addr, path
        except Exception: pass
    # bip_utils fallback
    try:
        from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes
        seed = Bip39SeedGenerator.Generate(phrase.strip())
        acc  = Bip44.FromSeed(seed, Bip44Coins.SOLANA).Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)
        return acc.PublicKey().ToAddress(), 'bip_utils'
    except Exception: pass
    return None, None

def derive_btc(phrase):
    try: return _btc_from_seed(phrase)
    except Exception: pass
    try:
        from bip_utils import Bip39SeedGenerator, Bip84, Bip84Coins, Bip44Changes
        seed = Bip39SeedGenerator.Generate(phrase.strip())
        acc = Bip84.FromSeed(seed, Bip84Coins.BITCOIN).Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)
        return acc.PublicKey().ToAddress()
    except Exception: pass
    return None

def derive_privkey(pk):
    from eth_account import Account
    pk = pk.strip()
    if not pk.startswith('0x'): pk = '0x' + pk
    a = Account.from_key(pk)
    return a.address, pk

# ═══════════════ ANKR ══════════════════════════════════════════
def ankr_bal(addr):
    r = retry(requests.post, ANKR_URL, json={'jsonrpc':'2.0','method':'ankr_getAccountBalance',
        'params':{'walletAddress':addr,'onlyWhitelisted':False},'id':1}, timeout=30)
    r.raise_for_status(); b = r.json()
    return b.get('result',{}).get('assets',[]) if 'error' not in b else []

def ankr_nfts(addr):
    out, pt = [], ''
    for _ in range(20):
        p = {'walletAddress': addr, 'pageSize': 50}
        if pt: p['pageToken'] = pt
        r = retry(requests.post, ANKR_URL, json={'jsonrpc':'2.0','method':'ankr_getNFTsByOwner','params':p,'id':1}, timeout=30)
        r.raise_for_status(); b = r.json()
        if 'error' in b: break
        res = b.get('result', {}); out.extend(res.get('assets', []))
        pt = res.get('nextPageToken', '')
        if not pt: break
    return out

def parse_ankr_bal(assets):
    ch = defaultdict(lambda: {'tokens':[], 'usd':0.0})
    for a in assets:
        c=a.get('blockchain','?'); bal=sf(a.get('balance',0)); usd=sf(a.get('balanceUsd',0))
        sym=a.get('tokenSymbol','?'); name=a.get('tokenName','')
        if bal==0 and usd==0: continue
        if is_spam(sym, name, bal, usd): continue
        ch[c]['tokens'].append({'sym':sym,'bal':round(bal,8),'usd':round(usd,4)})
        ch[c]['usd'] += usd
    return ch

def parse_ankr_nfts(nl):
    return [{'chain':n.get('blockchain','?'),'contract':n.get('contractAddress',''),
        'token_id':n.get('tokenId',''),'name':n.get('name','?'),
        'collection':n.get('collectionName',n.get('name','?')),
        'token_type':n.get('contractType','ERC721'),'image_url':n.get('imageUrl',''),
        'qty':int(sf(n.get('quantity',1)))} for n in nl]

# ═══════════════ ZERION DeFi ═══════════════════════════════════
def zerion_positions(addr):
    url = '{}/wallets/{}/positions/'.format(ZERION_URL, addr)
    params = {'filter[position_types]':'wallet,deposited,staked,locked,borrow',
              'currency':'usd', 'sort':'-value', 'page[size]':'100'}
    out = []
    while url:
        try:
            r = retry(requests.get, url, headers=ZERION_HDR, params=params, timeout=20)
            if r.status_code == 429: time.sleep(3); continue
            if not r.ok: break
            b = r.json()
            out.extend(b.get('data', []))
            url = b.get('links', {}).get('next')
            params = {}
        except Exception: break
    return out

def zerion_portfolio(addr):
    try:
        r = retry(requests.get, '{}/wallets/{}/portfolio/'.format(ZERION_URL, addr),
                  headers=ZERION_HDR, timeout=15)
        if r.ok:
            attr = r.json().get('data',{}).get('attributes',{})
            return sf(attr.get('total',{}).get('positions', 0))
    except Exception: pass
    return 0.0

def parse_zerion(positions):
    tokens = []; defi = []
    defi_types = {'deposited','staked','locked','borrow'}
    seen = set()
    for pos in positions:
        try:
            attr = pos.get('attributes', {})
            ptype = attr.get('position_type', 'wallet')
            val   = sf(attr.get('value', 0))
            qty   = sf(attr.get('quantity', {}).get('float', 0))
            fi    = attr.get('fungible_info', {})
            sym   = fi.get('symbol', '?')
            name  = fi.get('name', '')
            chain = attr.get('chain_id', 'unknown')
            if is_spam(sym, name, qty, val): continue
            item = {'sym':sym, 'name':name, 'bal':round(qty,8), 'usd':round(val,4),
                    'chain':chain, 'type':ptype}
            if ptype in defi_types:
                defi.append(item)
            else:
                tokens.append(item)
        except Exception: continue
    return tokens, defi

# ═══════════════ MORALIS ═══════════════════════════════════════
def mor_get(url, params):
    out, cur = [], None
    while True:
        p = dict(params)
        if cur: p['cursor'] = cur
        r = requests.get(url, headers=MOR_HDR, params=p, timeout=30)
        if r.status_code == 429: time.sleep(2); continue
        if not r.ok: break
        b = r.json(); out.extend(b.get('result',[])); cur = b.get('cursor')
        if not cur: break
    return out

def mor_tokens(addr, cid): return mor_get('https://deep-index.moralis.io/api/v2.2/wallets/{}/tokens'.format(addr), {'chain':cid})
def mor_nfts(addr, cid):   return mor_get('https://deep-index.moralis.io/api/v2.2/{}/nft'.format(addr), {'chain':cid,'format':'decimal','limit':100})
def mor_hist(addr, cid):
    fd = datetime.fromtimestamp(ONE_YEAR_AGO, tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    return mor_get('https://deep-index.moralis.io/api/v2.2/wallets/{}/history'.format(addr), {'chain':cid,'limit':100,'from_date':fd})

def parse_mor_hist(txs, cid):
    rows, st = [], {'sent':0.0,'recv':0.0,'swap':0.0,'nbt':0,'nsl':0,'txc':0,'gas':0.0}
    for tx in txs:
        cat=tx.get('category','?'); tu=0.0
        for t in tx.get('native_transfers',[]):
            u=sf(t.get('usd_value',0)); tu+=u; d=t.get('direction','')
            if d=='send': st['sent']+=u
            elif d=='receive': st['recv']+=u
        for t in tx.get('erc20_transfers',[]):
            u=sf(t.get('value_usd',0)); tu+=u; d=t.get('direction','')
            if d=='send': st['sent']+=u
            elif d=='receive': st['recv']+=u
        if 'swap' in cat: st['swap']+=tu
        if cat=='nft_purchase': st['nbt']+=1
        if cat=='nft_sale': st['nsl']+=1
        g=sf(tx.get('transaction_fee_usd',0)); st['gas']+=g; st['txc']+=1
        rows.append({'chain':cid,'tx_hash':tx.get('hash',''),'timestamp':tx.get('block_timestamp',''),
            'category':cat,'direction':tx.get('direction',''),'summary':tx.get('summary',''),
            'usd_value':round(tu,4),'gas_usd':round(g,4)})
    return rows, st

# ═══════════════ HELIUS / SOLANA ══════════════════════════════
# Fallback RPC endpoints if Helius fails
SOL_RPCS = [
    'https://mainnet.helius-rpc.com/?api-key=' + HELIUS_KEY,
    'https://api.mainnet-beta.solana.com',
    'https://solana-api.projectserum.com',
    'https://rpc.ankr.com/solana',
]

def sol_rpc(method, params, timeout=25):
    """Try each RPC until one works."""
    last_err = None
    for rpc in SOL_RPCS:
        try:
            r = requests.post(rpc, json={'jsonrpc':'2.0','id':1,'method':method,'params':params}, timeout=timeout)
            if r.ok:
                res = r.json()
                if 'error' not in res: return res
        except Exception as e: last_err = e
    raise Exception('All RPCs failed: {}'.format(last_err))

# Source 1: native SOL balance
def sol_get_balance(addr):
    res   = sol_rpc('getBalance', [addr])
    lamps = res.get('result',{}).get('value', 0)
    return lamps / 1e9

# Source 2: SPL tokens — checks BOTH Token program AND Token-2022
TOKEN_PROGRAMS = [
    'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA',   # classic SPL
    'TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb',   # Token-2022 (newer)
]

def sol_get_spl_tokens(addr):
    tokens = []
    seen   = set()
    for prog in TOKEN_PROGRAMS:
        try:
            res      = sol_rpc('getTokenAccountsByOwner',
                               [addr, {'programId': prog}, {'encoding': 'jsonParsed'}])
            accounts = res.get('result', {}).get('value', [])
            for acc in accounts:
                try:
                    info = acc['account']['data']['parsed']['info']
                    mint = info.get('mint','')
                    if mint in seen: continue
                    seen.add(mint)
                    amt = info.get('tokenAmount', {})
                    bal = float(amt.get('uiAmount') or 0)
                    dec = int(amt.get('decimals', 0))
                    if bal > 0:
                        tokens.append({'mint': mint, 'bal': bal, 'dec': dec})
                except Exception: continue
        except Exception: pass
    return tokens

# Source 3: Jupiter price API (free, no key, best Solana prices)
KNOWN_MINTS = {
    'So11111111111111111111111111111111111111112':  ('SOL',  'Solana'),
    'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v':('USDC', 'USD Coin'),
    'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB': ('USDT', 'Tether'),
    'mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So':  ('mSOL', 'Marinade SOL'),
    'J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn': ('jitoSOL','Jito SOL'),
    'bSo13r4TkiE4KumL71LsHTPpL2euBYLFx6h9HP3piy1':  ('bSOL', 'BlazeStake SOL'),
    'DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263': ('BONK', 'Bonk'),
    'JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN':  ('JUP',  'Jupiter'),
    'WENWENvqqNya429ubCdR81ZmD69brwQaaBYY6p3LCpk':   ('WEN',  'Wen'),
    'HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3': ('PYTH', 'Pyth'),
    'nosXBVoaCTtYdLvKY6Csb4AC8JCdQKKAaWYtx2ZMoo7': ('NOS',  'Nosana'),
    'hntyVP6YFm1Hg25TN9WGLqM12b8TQmcknKrdu1oxWux':  ('HNT',  'Helium'),
}

def sol_get_prices(mints):
    if not mints: return {}
    prices = {}
    for i in range(0, len(mints), 100):
        batch = mints[i:i+100]
        try:
            r = requests.get('https://price.jup.ag/v6/price',
                params={'ids': ','.join(batch)}, timeout=15)
            if r.ok:
                for mint, d in r.json().get('data', {}).items():
                    prices[mint] = float(d.get('price', 0))
        except Exception: pass
        # fallback: Birdeye public price API
        for mint in batch:
            if mint not in prices:
                try:
                    rb = requests.get('https://public-api.birdeye.so/public/price',
                        params={'address': mint}, timeout=8,
                        headers={'X-Chain': 'solana'})
                    if rb.ok:
                        prices[mint] = float(rb.json().get('data', {}).get('value', 0))
                except Exception: pass
        time.sleep(0.15)
    return prices

def sol_get_token_meta(mints):
    """Get symbol/name for unknown mints via Helius DAS getAsset."""
    meta = {}
    for mint in mints[:50]:  # limit API calls
        if mint in KNOWN_MINTS: continue
        try:
            r = requests.post(HELIUS_URL, json={'jsonrpc':'2.0','id':1,
                'method':'getAsset','params':{'id': mint}}, timeout=10)
            if r.ok:
                d = r.json().get('result', {})
                fi = d.get('content', {}).get('metadata', {})
                sym  = fi.get('symbol', mint[:6])
                name = fi.get('name', '')
                meta[mint] = (sym, name)
        except Exception: pass
    return meta

# Source 4: Helius DAS for NFTs only
def hel_nfts(addr):
    items, page = [], 1
    while True:
        r = retry(requests.post, HELIUS_URL, json={'jsonrpc':'2.0','id':'nft','method':'getAssetsByOwner',
            'params':{'ownerAddress':addr,'page':page,'limit':1000,
                'displayOptions':{'showFungible':False,'showNativeBalance':False,'showZeroBalance':False}}}, timeout=30)
        r.raise_for_status()
        res = r.json().get('result', {})
        it = res.get('items', [])
        if not it: break
        items.extend(it)
        if len(it) < 1000: break
        page += 1
    return items

def hel_history(addr):
    sigs, before = [], None
    while True:
        p = {'limit': 1000}
        if before: p['before'] = before
        r = retry(requests.post, HELIUS_URL, json={'jsonrpc':'2.0','id':1,'method':'getSignaturesForAddress','params':[addr,p]}, timeout=30)
        r.raise_for_status(); res = r.json().get('result', [])
        if not res: break
        stop = False
        for s in res:
            bt = s.get('blockTime', 0)
            if bt and bt < ONE_YEAR_AGO: stop = True; break
            sigs.append(s)
        before = res[-1].get('signature', '')
        if stop or len(res) < 1000: break
    return sigs

def parse_sol_tokens(sol_bal, spl_list, prices, meta=None):
    if meta is None: meta = {}
    tokens = []
    sol_price = prices.get('So11111111111111111111111111111111111111112', 0)
    if sol_bal > 0:
        tokens.append({'sym':'SOL','bal':round(sol_bal,9),
                       'usd':round(sol_bal*sol_price,4),'chain':'solana'})
    for t in spl_list:
        mint  = t['mint']
        bal   = t['bal']
        if mint in KNOWN_MINTS:
            sym, name = KNOWN_MINTS[mint]
        elif mint in meta:
            sym, name = meta[mint]
        else:
            sym, name = mint[:8]+'..', ''
        price = prices.get(mint, 0)
        usd   = round(bal * price, 4)
        if is_spam(sym, name, bal, usd): continue
        tokens.append({'sym':sym,'name':name,'bal':round(bal,8),'usd':usd,'chain':'solana','mint':mint})
    return tokens

def parse_hel_nfts(items):
    nfts = []
    for item in items:
        iface = item.get('interface','')
        comp  = item.get('compression',{}).get('compressed', False)
        is_nft = iface in ('V1_NFT','LEGACY_NFT','V2_NFT','ProgrammableNFT','MplCoreAsset','V1_PRINT') or comp
        if not is_nft: continue
        meta  = item.get('content',{}).get('metadata',{})
        links = item.get('content',{}).get('links',{})
        grp   = item.get('grouping',[])
        coll  = grp[0].get('collection_metadata',{}).get('name','?') if grp else '?'
        nfts.append({'chain':'solana','contract':item.get('id',''),'token_id':item.get('id',''),
            'name':meta.get('name','?'),'collection':coll,
            'token_type':'cNFT' if comp else 'SPL','image_url':links.get('image',''),'qty':1})
    return nfts


# ═══════════════ TRON ══════════════════════════════════════════
def tron_bal(addr):
    try:
        r = requests.get('https://apilist.tronscanapi.com/api/accountv2', params={'address':addr}, timeout=20, headers={'User-Agent':'Mozilla/5.0'})
        if not r.ok: return {}, []
        d = r.json()
        tokens = []
        trx_bal = sf(d.get('balance',0)) / 1e6
        trx_usd = trx_bal * sf(d.get('tokenBalances', [{}])[0].get('tokenPriceInTrx', 0)) if d.get('tokenBalances') else 0
        if trx_bal > 0: tokens.append({'sym':'TRX','bal':round(trx_bal,6),'usd':0,'chain':'tron'})
        for t in d.get('trc20token_balances', []):
            sym=t.get('tokenAbbr','?'); bal=sf(t.get('quantity',0)); usd=sf(t.get('amountInTrx',0))*sf(d.get('trxPrice',0))/1e6
            if bal > 0 and not is_spam(sym,'',bal,usd):
                tokens.append({'sym':sym,'bal':round(bal,4),'usd':round(usd,4),'chain':'tron'})
        return {'bal':trx_bal,'n_tx':d.get('transactions',0)}, tokens
    except Exception: return {}, []

# ═══════════════ BITCOIN ═══════════════════════════════════════
def btc_fetch(addr):
    # Try 3 sources
    errors = []
    for url in [
        'https://blockchain.info/rawaddr/{}?limit=100'.format(addr),
        'https://blockstream.info/api/address/{}'.format(addr),
    ]:
        try:
            r = requests.get(url, timeout=25, headers={'User-Agent':'kryptie/8'})
            if r.ok:
                d = r.json()
                # blockstream returns different schema — normalize it
                if 'chain_stats' in d:
                    funded = d['chain_stats']['funded_txo_sum']
                    spent  = d['chain_stats']['spent_txo_sum']
                    bal    = funded - spent
                    n_tx   = d['chain_stats']['tx_count']
                    # fetch last 25 txs from blockstream
                    try:
                        rt = requests.get('https://blockstream.info/api/address/{}/txs'.format(addr), timeout=20)
                        txs = rt.json() if rt.ok else []
                    except Exception: txs = []
                    return {'final_balance': bal, 'total_received': funded,
                            'total_sent': spent, 'n_tx': n_tx, 'txs': txs,
                            '_src': 'blockstream'}
                d['_src'] = 'blockchain.info'; return d
        except Exception as e: errors.append(str(e))
    raise Exception('BTC fetch failed: ' + ' | '.join(errors))

def btc_price():
    for url, path in [
        ('https://blockchain.info/ticker',    lambda d: d.get('USD',{}).get('last',0)),
        ('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd',
                                              lambda d: d.get('bitcoin',{}).get('usd',0)),
    ]:
        try:
            r = requests.get(url, timeout=12)
            if r.ok: return sf(path(r.json()))
        except Exception: pass
    return 0.0

def parse_btc(data, addr):
    p = btc_price(); sat = 1e8
    src = data.get('_src','')
    bal   = data.get('final_balance',0) / sat
    recv  = data.get('total_received',0) / sat
    sent_b = data.get('total_sent',0) / sat
    bi = {'bal':round(bal,8),'usd':round(bal*p,2),
          'recv_btc':round(recv,8),'sent_btc':round(sent_b,8),'n_tx':data.get('n_tx',0)}
    rows, st = [], {'sent':0.0,'recv':0.0,'swap':0.0,'nbt':0,'nsl':0,'txc':0,'gas':0.0}
    for tx in data.get('txs',[]):
        # blockstream tx schema
        if src == 'blockstream':
            ts  = tx.get('status',{}).get('block_time', 0)
            if ts and ts < ONE_YEAR_AGO: continue
            out_me = sum(o.get('value',0) for o in tx.get('vout',[])
                        if addr in o.get('scriptpubkey_address',''))
            in_me  = sum(i.get('prevout',{}).get('value',0) for i in tx.get('vin',[])
                        if addr in i.get('prevout',{}).get('scriptpubkey_address',''))
            fee    = tx.get('fee', 0)
        else:
            ts  = tx.get('time', 0)
            if ts and ts < ONE_YEAR_AGO: continue
            out_me = sum(o.get('value',0) for o in tx.get('out',[]) if o.get('addr')==addr)
            in_me  = sum(i.get('prev_out',{}).get('value',0) for i in tx.get('inputs',[])
                        if i.get('prev_out',{}).get('addr')==addr)
            fee    = tx.get('fee', 0)
        net = (out_me - in_me) / sat
        nu  = round(net * p, 2); feu = round(fee / sat * p, 4)
        d   = 'receive' if net > 0 else 'send'
        if d == 'send': st['sent'] += abs(nu)
        else:           st['recv'] += nu
        st['gas'] += feu; st['txc'] += 1
        rows.append({'chain':'bitcoin','tx_hash':tx.get('txid', tx.get('hash','')),
            'timestamp':fmt_ts(ts),'category':d,'direction':d,
            'summary':'{} {} BTC (${}))'.format(d.capitalize(),round(abs(net),8),round(abs(nu),2)),
            'usd_value':round(abs(nu),2),'gas_usd':feu})
    return bi, rows, st

# ═══════════════ INSPECT ═══════════════════════════════════════
def inspect(address, label, atype, seed_key, fw, nfw, hw2, sw, hitw, dfw):
    CD   = defaultdict(lambda: {'tokens':[], 'usd':0.0})
    NFTs, HIST, DEFI, SRC = [], [], [], []
    GS   = {'sent':0.0,'recv':0.0,'swap':0.0,'nbt':0,'nsl':0,'txc':0,'gas':0.0}
    defi_usd = 0.0
    def mg(s):
        for k in GS: GS[k] = GS.get(k,0) + s.get(k,0)

    if atype == 'evm':
        # -- Ankr (tokens + NFTs)
        try:
            for ch,d in parse_ankr_bal(ankr_bal(address)).items():
                CD[ch]['tokens'].extend(d['tokens']); CD[ch]['usd'] += d['usd']
            NFTs.extend(parse_ankr_nfts(ankr_nfts(address)))
            SRC.append('Ankr')
        except Exception as e: SRC.append('Ankr(err:{})'.format(str(e)[:20]))
        # -- Zerion (DeFi positions + better token data)
        try:
            zpos = zerion_positions(address)
            ztoks, zdefi = parse_zerion(zpos)
            for t in ztoks:
                ch = t['chain']; CD[ch]['tokens'].append(t); CD[ch]['usd'] += t['usd']
            for d in zdefi:
                DEFI.append(d); defi_usd += d['usd']
            if zpos: SRC.append('Zerion({} pos, {}DeFi)'.format(len(ztoks),len(zdefi)))
        except Exception as e: SRC.append('Zerion(err:{})'.format(str(e)[:20]))
        # -- Moralis (extra chains + history)
        if MORALIS_KEY:
            for cid in MOR_CHAINS:
                try:
                    for t in mor_tokens(address, cid):
                        u=sf(t.get('usd_value',0)); b=sf(t.get('balance_formatted',t.get('balance',0)))
                        sym=t.get('symbol','?'); name=t.get('name','')
                        if b==0 and u==0: continue
                        if is_spam(sym, name, b, u): continue
                        cn='m_{}'.format(cid); CD[cn]['tokens'].append({'sym':sym,'bal':round(b,8),'usd':round(u,4)}); CD[cn]['usd']+=u
                    for n in mor_nfts(address, cid):
                        NFTs.append({'chain':'m_{}'.format(cid),'contract':n.get('token_address',''),
                            'token_id':n.get('token_id',''),'name':n.get('name','?'),
                            'collection':n.get('name','?'),'token_type':n.get('contract_type','ERC721'),
                            'image_url':'','qty':int(sf(n.get('amount',1)))})
                except Exception: pass
            for cid in MOR_CHAINS:
                try:
                    txs = mor_hist(address, cid)
                    if txs:
                        rows,st = parse_mor_hist(txs, cid)
                        for row in rows: row.update({'label':label,'address':address}); HIST.append(row)
                        mg(st)
                except Exception: pass
            SRC.append('Moralis')

    elif atype == 'solana':
        sol_bal   = 0.0
        spl_list  = []
        prices    = {}
        meta_map  = {}
        SOL_MINT  = 'So11111111111111111111111111111111111111112'

        # ── Step 1: Native SOL (exact lamports via RPC) ──
        try:
            sol_bal = sol_get_balance(address)
        except Exception as e:
            print('    \033[91m[!] SOL bal: {}\033[0m'.format(str(e)[:60]))

        # ── Step 2: All SPL tokens (Token + Token-2022) ──
        try:
            spl_list = sol_get_spl_tokens(address)
        except Exception as e:
            print('    \033[91m[!] SPL: {}\033[0m'.format(str(e)[:60]))

        # ── Step 3: Prices — Jupiter first, Birdeye fallback ──
        if sol_bal > 0 or spl_list:
            all_mints = [SOL_MINT] + [t['mint'] for t in spl_list]
            try:
                prices = sol_get_prices(all_mints)
            except Exception: pass

        # ── Step 4: Symbol/name for unknown mints ──
        unknown = [t['mint'] for t in spl_list if t['mint'] not in KNOWN_MINTS]
        if unknown:
            try: meta_map = sol_get_token_meta(unknown[:30])
            except Exception: pass

        # ── Step 5: Build token list with correct decimal handling ──
        sol_price = prices.get(SOL_MINT, 0)
        if sol_bal > 0:
            CD['solana']['tokens'].append({
                'sym':'SOL','name':'Solana','bal':round(sol_bal,9),
                'usd':round(sol_bal * sol_price, 4),'chain':'solana'
            })
            CD['solana']['usd'] += sol_bal * sol_price

        for t in spl_list:
            mint = t['mint']
            bal  = t['bal']
            if mint in KNOWN_MINTS:
                sym, name = KNOWN_MINTS[mint]
            elif mint in meta_map:
                sym, name = meta_map[mint]
            else:
                sym, name = mint[:8]+'..', ''
            price = prices.get(mint, 0)
            usd   = round(bal * price, 4)
            if is_spam(sym, name, bal, usd): continue
            if bal <= 0: continue
            CD['solana']['tokens'].append({
                'sym':sym,'name':name,'bal':round(bal,8),
                'usd':usd,'chain':'solana','mint':mint
            })
            CD['solana']['usd'] += usd

        SRC.append('Helius-RPC+Jupiter({} spl)'.format(len(spl_list)))

        # ── Step 6: NFTs via Helius DAS ──
        try:
            nft_items = hel_nfts(address)
            parsed_nfts = parse_hel_nfts(nft_items)
            NFTs.extend(parsed_nfts)
            if parsed_nfts: SRC.append('DAS({} nft)'.format(len(parsed_nfts)))
        except Exception as e:
            print('    \033[91m[!] NFT: {}\033[0m'.format(str(e)[:50]))

        # ── Step 7: Tx history ──
        try:
            sigs = hel_history(address)
            GS['txc'] += len(sigs)
            for s in sigs[:500]:
                HIST.append({
                    'label':label,'address':address,'chain':'solana',
                    'tx_hash':s.get('signature',''),
                    'timestamp':fmt_ts(s.get('blockTime',0)),
                    'category':'solana_tx','direction':'-',
                    'summary':s.get('memo','') or 'Solana Tx',
                    'usd_value':0,'gas_usd':0
                })
            if sigs: SRC.append('History({})'.format(len(sigs)))
        except Exception: pass

        # ── Summary print ──
        total_sol_usd = CD['solana']['usd']
        clr = '\033[92m' if total_sol_usd > 0 else '\033[90m'
        print('    {}SOL {:.6f} (${:.2f}) | {} tokens | {} NFTs | {} txs\033[0m'.format(
            clr, sol_bal, total_sol_usd,
            len(CD['solana']['tokens']), len(NFTs), GS['txc']))

    elif atype == 'bitcoin':
        try:
            data=btc_fetch(address); bi,rows,st=parse_btc(data,address)
            CD['bitcoin']['tokens'].append({'sym':'BTC','bal':bi['bal'],'usd':bi['usd']})
            CD['bitcoin']['usd'] += bi['usd']
            for row in rows: row.update({'label':label,'address':address}); HIST.append(row)
            mg(st)
            print('    \033[96mBTC ${} ({} BTC) | recv:{} | sent:{} | {} txs\033[0m'.format(bi['usd'],bi['bal'],bi['recv_btc'],bi['sent_btc'],bi['n_tx']))
            SRC.append('blockchain.info')
        except Exception as e: SRC.append('BTC(err:{})'.format(str(e)[:20]))

    elif atype == 'tron':
        try:
            info, toks = tron_bal(address)
            for t in toks: CD['tron']['tokens'].append(t); CD['tron']['usd'] += t['usd']
            GS['txc'] += info.get('n_tx', 0)
            SRC.append('Tronscan')
        except Exception as e: SRC.append('Tron(err:{})'.format(str(e)[:20]))

    # Print DeFi positions
    if DEFI:
        print('    \033[95mDeFi positions: {}\033[0m'.format(len(DEFI)))
        for d in DEFI[:5]:
            print('      \033[95m[{}] {} {} ${:.2f} on {}\033[0m'.format(d['type'].upper(), d['bal'], d['sym'], d['usd'], d['chain']))
        if len(DEFI) > 5: print('      \033[90m... +{} more\033[0m'.format(len(DEFI)-5))

    all_ch = set(CD.keys())
    total_usd = sum(CD[c]['usd'] for c in all_ch) + defi_usd
    total_tok = sum(len(CD[c]['tokens']) for c in all_ch)
    total_nft = len(NFTs); total_tx = GS['txc']
    active = sum(1 for c in all_ch if CD[c]['usd']>0 or any(n['chain']==c for n in NFTs))
    is_hit = total_usd>0 or total_nft>0 or total_tx>0

    for ch in sorted(all_ch):
        cu=round(CD[ch]['usd'],4); nc=sum(1 for n in NFTs if n['chain']==ch)
        if cu>0 or nc>0:
            top=sorted(CD[ch]['tokens'],key=lambda x:x['usd'],reverse=True)[:4]
            ts=' | '.join('{}: {} (${})'  .format(t['sym'],t['bal'],t['usd']) for t in top)
            print('    \033[96m{:<26}\033[93m ${:>10.2f}\033[0m  {}tok  {}nft  {}'.format(ch,cu,len(CD[ch]['tokens']),nc,ts[:60]))
    if defi_usd > 0:
        print('    \033[95mDeFi (deposited/staked/LP)  ${:>10.2f}\033[0m'.format(defi_usd))

    if is_hit:
        pnl = GS['recv']-GS['sent']
        print('    \033[92m>>> NET:${:.2f} DeFi:${:.2f} | {}tx | snt${:.2f} rcv${:.2f} swp${:.2f} gas${:.2f} pnl${:.2f}\033[0m'.format(
            total_usd, defi_usd, total_tx, GS['sent'], GS['recv'], GS['swap'], GS['gas'], pnl))

    src = ', '.join(SRC)
    if not all_ch and not DEFI:
        fw.writerow({'label':label,'seed_or_key':seed_key,'address':address,'type':atype,'chain':'-','usd':0,'tokens':0,'summary':'empty','nfts':0,'defi_usd':0,'sources':src})
    else:
        for ch in sorted(all_ch):
            cu=round(CD[ch]['usd'],4); nc=sum(1 for n in NFTs if n['chain']==ch)
            top=sorted(CD[ch]['tokens'],key=lambda x:x['usd'],reverse=True)[:5]
            smry=' | '.join('{}: {} (${})'  .format(t['sym'],t['bal'],t['usd']) for t in top) or '-'
            fw.writerow({'label':label,'seed_or_key':seed_key,'address':address,'type':atype,'chain':ch,'usd':cu,'tokens':len(CD[ch]['tokens']),'summary':smry,'nfts':nc,'defi_usd':round(defi_usd,4),'sources':src})

    for n in NFTs:
        nfw.writerow({'label':label,'address':address,'seed_or_key':seed_key,'chain':n['chain'],
            'collection':n['collection'],'name':n['name'],'token_id':n['token_id'],
            'contract':n['contract'],'token_type':n['token_type'],'qty':n['qty'],'image_url':n['image_url']})
    for row in HIST: hw2.writerow(row)
    for d in DEFI:
        dfw.writerow({'label':label,'address':address,'chain':d['chain'],'type':d['type'],'sym':d['sym'],'name':d['name'],'bal':d['bal'],'usd':d['usd']})

    pnl = GS['recv']-GS['sent']
    srow={'label':label,'seed_or_key':seed_key,'address':address,'type':atype,
        'net_worth_usd':round(total_usd,4),'defi_usd':round(defi_usd,4),
        'tokens':total_tok,'nfts':total_nft,'defi_positions':len(DEFI),'chains':active,
        'yr_txs':GS['txc'],'yr_sent':round(GS['sent'],4),'yr_recv':round(GS['recv'],4),
        'yr_swap':round(GS['swap'],4),'yr_gas':round(GS['gas'],4),'yr_pnl':round(pnl,4),
        'yr_nft_buy':GS['nbt'],'yr_nft_sell':GS['nsl'],'sources':src}
    sw.writerow(srow)
    if is_hit: hitw.writerow(srow)
    return is_hit

# ═══════════════ MAIN ══════════════════════════════════════════
def main():
    banner()
    try: entries = load_wallets(INPUT_FILE)
    except FileNotFoundError: print('[!] wallets.txt not found'); sys.exit(1)
    total = len(entries)
    print('  \033[93mLoaded {} entries\033[0m  |  outputs: {}, {}, {}, {}, {}, {}\n'.format(
        total,OUT_REPORT,OUT_NFTS,OUT_HISTORY,OUT_SUMMARY,OUT_HITS,OUT_DEFI))
    FF=['label','seed_or_key','address','type','chain','usd','tokens','summary','nfts','defi_usd','sources']
    NF=['label','address','seed_or_key','chain','collection','name','token_id','contract','token_type','qty','image_url']
    HF=['label','address','chain','tx_hash','timestamp','category','direction','summary','usd_value','gas_usd']
    SF=['label','seed_or_key','address','type','net_worth_usd','defi_usd','tokens','nfts','defi_positions',
       'chains','yr_txs','yr_sent','yr_recv','yr_swap','yr_gas','yr_pnl','yr_nft_buy','yr_nft_sell','sources']
    DF=['label','address','chain','type','sym','name','bal','usd']
    tw=0; th=0
    with (open(OUT_REPORT,'w',newline='',encoding='utf-8') as f1,
          open(OUT_NFTS,  'w',newline='',encoding='utf-8') as f2,
          open(OUT_HISTORY,'w',newline='',encoding='utf-8') as f3,
          open(OUT_SUMMARY,'w',newline='',encoding='utf-8') as f4,
          open(OUT_HITS,  'w',newline='',encoding='utf-8') as f5,
          open(OUT_DEFI,  'w',newline='',encoding='utf-8') as f6):
        fw =csv.DictWriter(f1,fieldnames=FF); fw.writeheader()
        nfw=csv.DictWriter(f2,fieldnames=NF); nfw.writeheader()
        hw2=csv.DictWriter(f3,fieldnames=HF); hw2.writeheader()
        sw =csv.DictWriter(f4,fieldnames=SF); sw.writeheader()
        htw=csv.DictWriter(f5,fieldnames=SF); htw.writeheader()
        dfw=csv.DictWriter(f6,fieldnames=DF); dfw.writeheader()
        for idx,line in enumerate(entries,1):
            disp=line[:72]+'...' if len(line)>72 else line
            print('\033[90m[{}/{}]\033[0m {}'.format(idx,total,disp))
            if is_mnemonic(line):
                wc = len(line.strip().split())
                print('  \033[93mMnemonic ({} words)\033[0m'.format(wc))
                # Try original phrase first
                evm, priv = derive_evm(line)
                # If original fails with invalid mnemonic → try autocorrect as fallback
                if not evm and priv and 'valid BIP39' in str(priv):
                    fixed, changes = correct_phrase(line)
                    if changes and fixed != line.strip().lower():
                        print('  \033[90m[autocorrect attempt: {}]\033[0m'.format(', '.join(changes)))
                        evm2, priv2 = derive_evm(fixed)
                        if evm2:
                            evm, priv = evm2, priv2
                            line = fixed
                            print('  \033[92m[corrected phrase works!]\033[0m')
                if evm:
                    print('  \033[92mEVM\033[0m {} \033[91mkey:{}\033[0m'.format(evm,priv))
                    tw+=1; hit=inspect(evm,'mn{}_evm'.format(idx),'evm',line,fw,nfw,hw2,sw,htw,dfw)
                    if hit: th+=1
                    time.sleep(SLEEP)
                else: print('  \033[91m[!] EVM failed: {}\033[0m'.format(priv))
                sol, sol_path = derive_sol(line)
                if sol:
                    print('  \033[92mSOL\033[0m {} \033[90m({})\033[0m'.format(sol, sol_path))
                    tw+=1; hit=inspect(sol,'mn{}_sol'.format(idx),'solana',line,fw,nfw,hw2,sw,htw,dfw)
                    if hit: th+=1
                    time.sleep(SLEEP)
                else: print('  \033[91m[!] SOL derivation failed\033[0m')
                btca = derive_btc(line)
                if btca:
                    print('  \033[92mBTC\033[0m {}'.format(btca))
                    tw+=1; hit=inspect(btca,'mn{}_btc'.format(idx),'bitcoin',line,fw,nfw,hw2,sw,htw,dfw)
                    if hit: th+=1
                    time.sleep(SLEEP)
                else: print('  \033[91m[!] BTC failed\033[0m')
            elif is_privkey(line):
                try:
                    addr,pk=derive_privkey(line)
                    print('  \033[93mPrivate Key\033[0m -> \033[96m{}\033[0m'.format(addr))
                    tw+=1; hit=inspect(addr,'pk{}'.format(idx),'evm',line,fw,nfw,hw2,sw,htw,dfw)
                    if hit: th+=1; time.sleep(SLEEP)
                except Exception as e: print('  [!] privkey err: {}'.format(e))
            elif is_evm(line):
                print('  \033[93mEVM Address\033[0m')
                tw+=1; hit=inspect(line,'a{}'.format(idx),'evm',line,fw,nfw,hw2,sw,htw,dfw)
                if hit: th+=1; time.sleep(SLEEP)
            elif is_tron(line):
                print('  \033[93mTron Address\033[0m')
                tw+=1; hit=inspect(line,'t{}'.format(idx),'tron',line,fw,nfw,hw2,sw,htw,dfw)
                if hit: th+=1; time.sleep(SLEEP)
            elif is_sol(line):
                print('  \033[93mSolana Address\033[0m')
                tw+=1; hit=inspect(line,'s{}'.format(idx),'solana',line,fw,nfw,hw2,sw,htw,dfw)
                if hit: th+=1; time.sleep(SLEEP)
            elif is_btc(line):
                print('  \033[93mBitcoin Address\033[0m')
                tw+=1; hit=inspect(line,'b{}'.format(idx),'bitcoin',line,fw,nfw,hw2,sw,htw,dfw)
                if hit: th+=1; time.sleep(SLEEP)
            else:
                print('  \033[90m[skip]\033[0m')
    print()
    print('\033[92m\u2554' + '\u2550'*56 + '\u2557')
    print('  KRYPTIE DONE  |  checked: {}  |  \033[93mHITS: {}\033[92m'.format(tw,th))
    print('\u255a' + '\u2550'*56 + '\u255d\033[0m')
    for f in [OUT_REPORT,OUT_NFTS,OUT_HISTORY,OUT_SUMMARY,OUT_HITS,OUT_DEFI]:
        print('  {}'.format(f))

if __name__ == '__main__':
    main()
