"""Shop signs picture (4 x 32 cells; the last column = white boards with black letters as in the old bazaars). All shop names are invented general ones."""
import random, os, subprocess; from PIL import Image, ImageDraw, ImageFont; from fontTools.ttLib import TTFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'; DEV = R + 'assets/kit/devanagari.ttf'
if not os.path.exists(DEV): f = TTFont('/usr/share/blender/5.3/datafiles/fonts/NotoSansDevanagari-Regular.woff2'); f.flavor = None; f.save(DEV)
lat = subprocess.run(['fc-match', '-f', '%{file}', 'sans:bold'], capture_output=True, text=True).stdout
H = 'श्री राम वस्त्र भंडार|जयपुर साड़ी एम्पोरियम|गणपति ज्वैलर्स|राजस्थानी जूती घर|शर्मा मिष्ठान भंडार|लस्सी वाला|गुलाबी नगर टेक्सटाइल|किराना स्टोर|माँ दुर्गा मेडिकल|लाख की चूड़ियाँ|बंधेज और लहरिया|जौहरी एंड संस|रजाई घर|मसाला भंडार|चाय नाश्ता|पुस्तक भंडार|मोबाइल रिपेयर|नमकीन और घेवर|हस्तशिल्प कला|कपड़ा बाज़ार|टेलर मास्टर|बर्तन भंडार|अनाज मंडी|फूल माला|पान भंडार|इलेक्ट्रिकल्स|जूते चप्पल|खिलौना घर|रत्न आभूषण|चाँदी महल|कुल्फी फालूदा|प्याज़ कचौरी'.split('|')
E = 'SHREE JEWELLERS|PINK CITY SAREES|RAJ TEXTILES|GEMS & SILVER|BLUE POTTERY|LASSI & SWEETS|MOBILE POINT|CITY MEDICAL STORE|ROYAL FOOTWEAR|HANDICRAFTS|BLOCK PRINT HOUSE|KIRANA & GENERAL|TAILORS|BOOK DEPOT|QUILTS & RAZAI|BANGLES|SPICE MART|ELECTRICALS|HARDWARE STORE|DAIRY & PANEER|CYBER CAFE|PHOTO STUDIO|AUTO PARTS|OPTICALS|FRUIT JUICE|BATTERY HOUSE|CARPET PALACE|HAIR SALON|MARBLE ART|TEA STALL|BAKERY|GIFT CENTRE'.split('|')
r = random.Random(3); W, h = 512, 96; im = Image.new('RGB', (W * 4, h * 32)); d = ImageDraw.Draw(im); bg = [('#b3261e', '#fff'), ('#f5c518', '#7a1010'), ('#0c4a8a', '#fff'), ('#fff', '#0c4a8a'), ('#14623a', '#ffe'), ('#fff8e0', '#a01818'), ('#5b1a66', '#ffd84a'), ('#e86a10', '#fff'), ('#111', '#f5c518')]
def put(x, y, t, font, fg, w):
    s = 58
    while True:
        F = ImageFont.truetype(font, s); b = d.textbbox((0, 0), t, font=F)
        if b[2] - b[0] < w: break
        s -= 2
    d.text((x + (W - (b[2] - b[0])) / 2 - b[0], y + (h - (b[3] - b[1])) / 2 - b[1]), t, font=F, fill=fg, stroke_width=1 if font == DEV else 0, stroke_fill=fg)
for c in range(4):
    for i in range(32):
        x, y = c * W, i * h; a, b = ('#ece8dd', '#161616') if c == 3 else r.choice(bg); d.rectangle((x, y, x + W, y + h), fill=a); d.rectangle((x + 3, y + 3, x + W - 4, y + h - 4), outline=b, width=2)
        if c == 3: put(x, y, H[i], DEV, b, W - 60)
        elif r.random() < .5: put(x, y, r.choice(H), DEV, b, W - 40)
        else: put(x, y, E[(i * 7 + c * 11) % 32], lat, b, W - 40)
im.save(R + 'assets/kit/signs.png')
