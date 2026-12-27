import json, re, sys
import numpy as np
import onnxruntime as ort
from scipy.io import wavfile
sys.path.insert(0, '/home/claude/vid4')
from script_data import SENTENCES

K = '/home/claude/dl/kokoro-multi-lang-v1_0'
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'am_michael'
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1
SR = 24000

vocab = {}
for line in open(f'{K}/tokens.txt', encoding='utf-8'):
    line = line.rstrip('\n')
    if not line:
        continue
    tok, idx = line[:-1].rsplit(' ', 1)[0] if False else None, None
    parts = line.rsplit(' ', 1)
    sym = parts[0] if parts[0] != '' else ' '
    vocab[sym] = int(parts[1])
if ' ' not in vocab:
    vocab[' '] = 16

lex = {}
for line in open(f'{K}/lexicon-us-en.txt', encoding='utf-8'):
    p = line.rstrip('\n').split(' ')
    if p[0] not in lex:
        lex[p[0]] = ''.join(p[1:])

MANUAL = {'lonnie': 'lˈɑni', 'johnson': 'ʤˈɑnsən', 'cooling': 'kˈulɪŋ', 'copied': 'kˈɑpid', 'soaker': 'sˈOkəɹ', 
    'whittier': 'wˈɪɾiəɹ', "can't": 'kˈænt', "isn't": 'ˈɪzᵊnt', "haven't": 'hˈævᵊnt', "there's": 'ðˈɛɹz', "you're": 'jʊɹ', "we've": 'wiv', 'snuck': 'snˈʌk', 'peeked': 'pˈikt', 'kept': 'kˈɛpt',
    'harvey': 'hˈɑɹvi', 'adams': 'ˈædəmz', 'mustaches': 'mˈʌstˌæʃɪz', 'left-handed': 'lˈɛft hˈændɪd', 'melted': 'mˈɛltɪd', 'fancy': 'fˈænsi',
    'jeans': 'ʤˈinz', "levi's": 'lˈivˌIz', 'seventy-three': 'sˈɛvᵊnti θɹˈi', 'rivets': 'ɹˈɪvɪts', "doesn't": 'dˈʌzᵊnt', 'balm': 'bˈɑm',
    'belonged': 'bɪlˈɔŋd', 'duncan': 'dˈʌŋkən', 'hines': 'hˈInz', 'hines,': 'hˈInz', 'he\'s': 'hˈiz',
    'countries': 'kˈʌntɹiz', 'typo': 'tˈIpˌO', 'pharmacies': 'fˈɑɹməsiz', 'ovaltine': 'ˈOvəltˌin', 'ovaltine?': 'ˈOvəltˌin', "ovaltine's": 'ˈOvəltˌinz', 'ovomaltine': 'ˌOvOmˈɔltin', 'ovo': 'ˈOvO', 'english-speaking': 'ˈɪŋɡlɪʃ spˈikɪŋ', 'ovals': 'ˈOvᵊlz',
    'henri': 'ɑnɹˈi', 'nestlé': 'nˈɛslA', 'nestle': 'nˈɛslA', "you'd": 'jˈud', "he'd": 'hˈid',
    'microsoft': 'mˈIkɹOsˌɔft',
    'footrests': 'fˈʊtɹˌɛsts', 'janitor': 'ʤˈænəɾəɹ',
    'orange-red': 'ˈɔɹᵊnʤ ɹˈɛd', 'yellow-orange': 'jˈɛlO ˈɔɹᵊnʤ', 'horse-drawn': 'hˈɔɹs dɹˈɔn',
    'pringles': 'pɹˈɪŋɡᵊlz', 'procter': 'pɹˈɑktəɹ', 'bagged': 'bˈæɡd', 'regulators': 'ɹˈɛɡjəlˌAɾəɹz', 'fifties': 'fˈɪftiz', 'seventy-five': 'sˈɛvᵊnti fˈIv', 'molded': 'mˈOldɪd',
    'copying': 'kˈɑpiɪŋ', 'takis': 'tˈɑkˌiz', 'taki': 'tˈɑkˌi', 'taquis': 'tˈɑkˌiz', 'taquito': 'tɑkˈitO', 'barcel': 'bɑɹsˈɛl', 'fuego': 'fwˈAɡO', 'tortilla': 'tɔɹtˈijə', 'ninety-nine': 'nˈInti nˈIn', 'q-u': 'kjˈu jˈu', "they're": 'ðˈɛɹ', "here's": 'hˈɪɹz', "weren't": 'wˈɜɹᵊnt',
    'mcflurry': 'məkflˈɜɹi', 'mcflurries': 'məkflˈɜɹiz', "mcdonald's": 'məkdˈɑnᵊldz', "spoon's": 'spˈunz', 'twenty-one': 'twˈɛnti wˈʌn', 'twenty-three': 'twˈɛnti θɹˈi', 'u-s': 'jˌuˈɛs', "wasn't": 'wˈʌzᵊnt',
    'glico': 'ɡlˈikO', 'pokkin': 'pˈOkˌin', 'skewers': 'skjˈuəɹz', 'pocky': 'pˈɑkɪ', 'chocolate-coated': 'ʧˈɔklət kˈOtɪd', 'guinness': 'ɡˈɪnəs', 'plus': 'plˈʌs',
    'moji': 'mˈOʤi', 'kurita': 'kuɹˈiɾə', 'shigetaka': 'ʃˌiɡətˈɑkə', 'iphone': 'ˈIfˌOn',
    'nutella': 'nutˈɛlə', 'ferrero': 'fəɹˈɛɹO', 'pietro': 'piˈAtɹO', 'supercrema': 'sˌupəɹkɹˈɛmə', 'michele': 'mikˈɛlA', 'hazelnuts': 'hˈAzəlnˌʌts', "everyone's": 'ˈɛvɹiwˌʌnz', "world's": 'wˈɜɹldz', 'ella': 'ˈɛlə',
    'crocs': 'kɹˈɑks', 'floated': 'flˈOɾɪd', 'sheri': 'ʃˈɛɹi', 'jibbitz': 'ʤˈɪbɪts', "kids'": 'kˈɪdz', 'clog': 'klˈɑɡ',
    'doritos': 'dəɹˈiɾOz', 'billion-dollar': 'bˈɪljən dˈɑləɹ', 'fritos': 'fɹˈiɾOz', 'tortillas': 'tɔɹtˈijəz', 'frito-lay': 'fɹˈiɾO lˈA', 'nacho': 'nˈɑʧO',
    'earle': 'ˈɜɹl', "dickson's": 'dˈɪksənz', 'dickson': 'dˈɪksən', 'accidents': 'ˈæksədᵊnts', "wife's": 'wˈIfs',
    "soldiers'": 'sˈOlʤəɹz', 'twenties': 'twˈɛntiz', 'fifty-one': 'fˈɪfti wˈʌn', 'chrysler': 'kɹˈIsləɹ', 'carmakers': 'kˈɑɹmˌAkəɹz',
    'kleen': 'klˈin', 'borrowed': 'bˈɑɹOd', 'kotex': 'kˈOtˌɛks',
    'anchovies': 'ˈænʧˌOviz', 'fries': 'fɹˈIz', 'recipes': 'ɹˈɛsəpˌiz', 'americans': 'əmˈɛɹəkᵊnz', 'laxatives': 'lˈæksəɾɪvz', 'walnuts': 'wˈɔlnˌʌts', 'kay': 'kˈA', 'chap': 'ʧˈɑp',
    'betty': 'bˈɛɾi', 'blibber-blubber': 'blˈɪbəɹ blˈʌbəɹ', 'dubble': 'dˈʌbᵊl', 'salesmen': 'sˈAlzmən', 'diemer': 'dˈiməɹ', 'mestral': 'mɛstɹˈɑl', 'burrs': 'bˈɜɹz', 'cities': 'sˈɪɾiz', 'coated': 'kˈOtɪd', 'minutes': 'mˈɪnəts',
    'havilland': 'hˈævɪlənd', 'de': 'də', 'comets': 'kˈɑməts', 'the': 'ðə', 'a': 'ɐ', 'ullrich': 'ˈʊlɹɪk', 'palms': 'pˈɑmz',
    'swallowed': 'swˈɑlOd', 'raced': 'ɹˈAst', 'centuries': 'sˈɛnʧəɹiz', 'bodies': 'bˈɑdiz', 'to': 'tə',
    'forties': 'fˈɔɹtiz', 'raytheon': 'ɹˈAθiˌɑn', 'percy': 'pˈɜɹsi', 'gets': 'ɡˈɛts',
    'chavannes': 'ʃɑvˈɑn', 'sealed': 'sˈild', 'ibm': 'ˌIbˌiˈɛm',
    'coover': 'kˈuvəɹ', 'joyner': 'ʤˈYnəɹ', 'canopies': 'kˈænəpiz', 'hardens': 'hˈɑɹdᵊnz', 'tv': 'tˌivˈi', 'realized': 'ɹˈiəlˌIzd', 'howe': 'hˈW', 'noticed': 'nˈOtɪst', 'goldman': 'ɡˈOldmən', 'orla': 'ˈɔɹlə', 'thirties': 'θˈɜɹtiz', 'wanted': 'wˈɑntɪd', 'ed': 'ˈɛd', 'frisbie': 'fɹˈɪzbi', 'hated': 'hˈAɾɪd', 'headrick': 'hˈɛdɹɪk', 'lucile': 'lusˈil', 'morrison': 'mˈɔɹɪsən', 'opened': 'ˈOpənd', 'renamed': 'ɹinˈAmd', 'students': 'stˈudᵊnts', 'kutol': 'kjˈutɔl', 'zufall': 'zˈufɔl', "mcvicker's": 'məkvˈɪkəɹz', 'cans': 'kˈænz', 'remembers': 'ɹəmˈɛmbəɹz', 'lockheed': 'lˈɑkhˌid', "that's": 'ðˈæts', 'epperson': 'ˈɛpəɹsən', 'epsicle': 'ˈɛpsɪkᵊl', "pop's": 'pˈɑps', 'patented': 'pˈætᵊntɪd', 'waited': 'wˈAɾɪd', 'icicle': 'ˈIsɪkᵊl', 'oh': 'ˈO', "here's": 'hˈɪɹz', "it's": 'ˈɪts', 'pea-sized': 'pˈisˌIzd', 'pre-scored': 'pɹˌiskˈɔɹd', 'hodgson': 'hˈɑʤsən', 'mentioned': 'mˈɛnʃənd',
    'ceo': 'sˌiˌiˈO', 'eighty-nine': 'ˈAɾi nˈIn', 'ninety-one': 'nˈInti wˈʌn', 'eva': 'ˈAvə', 'montañez': 'mˌɑntənjˈɛz', "flamin'": 'flˈAmɪn', 'longoria': 'lˌɔŋɡˈɔɹiə', 'cheetos': 'ʧˈiɾOz', 'doolin': 'dˈulɪn', 'antonio': 'æntˈOniˌO', "lay's": 'lˈAz',
    "shepherds'": 'ʃˈɛpəɹdz', 'staffs': 'stˈæfs', 'shush': 'ʃˈʌʃ', 'j': 'ʤˈA', 'brother-in-law': 'bɹˈʌðəɹ ɪn lˌɔ', 'sixteen': 'sɪkstˈin', 'seventy': 'sˈɛvənti', 'canes': 'kˈAnz', 'snapped': 'snˈæpt', 'bent': 'bˈɛnt',
    'cadbury': 'kˈædbəɹi', 'crumbliest': 'kɹˈʌmbliəst', 'dried-out': 'dɹˈId ˈWt', 'u-k': 'jˌukˈA', 'ninety-nines': 'nˈInti nˈInz', "nobody's": 'nˈObˌɑdiz',
}
# Words with two pronunciations. The dictionary only knows one, and it is often the wrong one
# ("lives" came out like "nine lives"). The first entry is the default. To force the other one,
# write the spoken form as word=2, e.g. ('lives', 'lives=2') for "a cat has nine lives".
HETERO = {
    'lives': ('lˈɪvz', 'lˈIvz'), 'live': ('lˈɪv', 'lˈIv'),            # she lives here / nine lives, live TV
    'close': ('klˈOz', 'klˈOs'), 'read': ('ɹˈid', 'ɹˈɛd'),             # close the door / close by; read now / read yesterday
    'used': ('jˈuzd', 'jˈust'), 'use': ('jˈuz', 'jˈus'),                # they used it / used to (automatic); use it / the use
    'wind': ('wˈɪnd', 'wˈInd'), 'tear': ('tˈɛɹ', 'tˈɪɹ'), 'tears': ('tˈɛɹz', 'tˈɪɹz'),
    'lead': ('lˈid', 'lˈɛd'), 'minute': ('mˈɪnət', 'mInjˈut'), 'wound': ('wˈWnd', 'wˈund'),
    'record': ('ɹˈɛkəɹd', 'ɹəkˈɔɹd'), 'object': ('ˈɑbʤəkt', 'əbʤˈɛkt'), 'content': ('kˈɑntˌɛnt', 'kəntˈɛnt'),
    'bow': ('bˈO', 'bˈW'), 'bass': ('bˈAs', 'bˈæs'), 'row': ('ɹˈO', 'ɹˈW'), 'dove': ('dˈʌv', 'dˈOv'),
    'present': ('pɹˈɛzᵊnt', 'pɹəzˈɛnt'), 'produce': ('pɹədˈus', 'pɹˈOdus'), 'refuse': ('ɹəfjˈuz', 'ɹˈɛfjˌus'),
}
VOWEL_START = set('aeiouæɑɐɒɔəɛɜɪʊʌAIOWYˈˌ')

def word_ph(w, nxt=None):
    w = w.lower()
    if w == 'the' and nxt is not None:
        nph = word_ph(nxt)
        first = nph.lstrip('ˈˌ')[:1]
        return 'ði' if first in 'aeiouæɑɐɒɔəɛɜɪʊʌAIOWY' else 'ðə'
    if w.endswith('*'):                      # my* = say it with emphasis
        ph = word_ph(w[:-1], nxt).replace('ˌ', 'ˈ')
        return ph if 'ˈ' in ph else re.sub(r'([aeiouæɑɐɒɔəɛɜɪʊʌAIOWY])', r'ˈ\1', ph, count=1)
    if w[:-2] in HETERO and w[-2:] in ('=1', '=2'):
        return HETERO[w[:-2]][int(w[-1]) - 1]
    if w == 'used' and (nxt or '').lower() == 'to':
        return 'jˈust'
    if w in HETERO:
        print(f'  two-way word "{w}" read as {HETERO[w][0]} (use {w}=2 for {HETERO[w][1]})')
        return HETERO[w][0]
    if w in MANUAL:
        return MANUAL[w]
    if w in lex:
        return lex[w]
    for suf, add in (("'s", 'z'), ('s', 'z')):
        if w.endswith(suf) and w[:-len(suf)] in lex:
            return lex[w[:-len(suf)]] + add
    raise KeyError(w)

PUNCT = set(',.!?:;')

def sentence_phonemes(sent):
    """Returns phoneme string plus per-display-word phoneme spans."""
    items = []  # (display_index, spoken_word, trailing_punct)
    for di, (disp, spoken) in enumerate(sent):
        ws = spoken.split(' ')
        for j, w in enumerate(ws):
            m = re.match(r"^(.*?)([,.!?:;]*)$", w)
            items.append((di, m.group(1), m.group(2)))
    out = ''
    spans = {}
    for k, (di, w, p) in enumerate(items):
        nxt = items[k + 1][1] if k + 1 < len(items) else None
        ph = word_ph(w, nxt)
        if out and not out.endswith(' '):
            out += ' '
        s = len(out)
        out += ph
        out += p
        e = len(out)
        if di in spans:
            spans[di] = (spans[di][0], e)
        else:
            spans[di] = (s, e)
    return out, [spans[i] for i in range(len(sent))]

sess = ort.InferenceSession(f'/home/claude/dl/kokoro/kokoro-v1.0.onnx', providers=['CPUExecutionProvider'])
voices = np.load('/home/claude/dl/kokoro/voices-v1.0.bin')
def _style(spec):
    # "af_heart" or "af_heart:0.5+af_bella:0.5" (weights are normalized)
    parts = [x.split(':') for x in spec.split('+')]
    tot = sum(float(w[1]) if len(w) > 1 else 1.0 for w in parts)
    return sum(voices[w[0]] * ((float(w[1]) if len(w) > 1 else 1.0) / tot) for w in parts)
vstyle = _style(VOICE)

meta = []
for i, sent in enumerate(SENTENCES):
    ps, spans = sentence_phonemes(sent)
    if ps.startswith('wˌI ɑɹ '):      # crisp 'Why are' (otherwise it sounds like 'wire')
        ps = 'wˈI ˈɑɹ ' + ps[len('wˌI ɑɹ '):]
    toks = [vocab[c] for c in ps if c in vocab]
    dropped = [c for c in ps if c not in vocab]
    if dropped:
        print('dropped', dropped)
    style = vstyle[len(toks)]
    audio = sess.run(None, {'tokens': np.array([[0, *toks, 0]], dtype=np.int64),
                            'style': style.astype(np.float32),
                            'speed': np.array([SPEED], dtype=np.float32)})[0]
    wavfile.write(f"/home/claude/vid4/voice/s{i:02d}.wav", SR, (np.clip(audio,-1,1)*32767).astype(np.int16))
    meta.append({'i': i, 'phonemes': ps, 'spans': spans, 'dur': len(audio) / SR})
    print(i, f'{len(audio)/SR:.2f}s', ps)

json.dump(meta, open('/home/claude/vid4/voice/meta.json', 'w'), ensure_ascii=False, indent=1)
print('total', sum(m['dur'] for m in meta))
