#!/usr/bin/env python3
"""Rodos Makina static site builder.

Kaynaklar:  src/partials/*.html  (ortak header/footer)
            src/pages/*.html     (sayfa içerikleri, en üstte <!--meta ... --> bloğu)
            SERVICES (aşağıda)   (hizmet detay sayfaları bu veriden üretilir)
Çıktı:      proje kökündeki .html dosyaları

Çalıştırma: python3 build.py
"""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SITE = "https://www.rodosmakina.com"


def img(photo_id, w=1600, q=72):
    return f"https://images.unsplash.com/photo-{photo_id}?auto=format&fit=crop&w={w}&q={q}"


def a(s):
    """Attribute-safe text."""
    return escape(s, quote=True)


# ---------------------------------------------------------------- navigation
NAV = [
    ("hizmetler.html", "Hizmetler", "Services"),
    ("hakkimizda.html", "Hakkımızda", "About"),
    ("markalar.html", "Markalar", "Brands"),
    ("sss.html", "SSS", "FAQ"),
    ("iletisim.html", "İletişim", "Contact"),
]

# ---------------------------------------------------------------- services
SERVICES = [
    {
        "slug": "motor", "no": "01",
        "tr": "Motor & Aktarım", "en": "Engine & Drivetrain",
        "img": "1552656967-7a0991a13906", "img2": "1767884162326-54d3e26d444a",
        "alt": "Paslanmaz çelik motor bloğu detayı", "alt2": "Motor mekanizması yakın plan",
        "lead_tr": "Marin dizel motorlarda periyodik bakım, arıza tespiti ve revizyon; üretici prosedürlerine uygun olarak.",
        "lead_en": "Periodic servicing, fault diagnosis and overhaul of marine diesel engines, in line with manufacturer procedures.",
        "tags": ["Yanmar", "FPT"],
        "items": [
            ("Periyodik bakım: yağ, filtre, impeller, kayış", "Periodic servicing: oil, filters, impeller, belts"),
            ("Arıza tespiti ve elektronik diagnostik", "Fault finding and electronic diagnostics"),
            ("Üst ve komple motor revizyonu", "Top-end and full engine overhauls"),
            ("Eşanjör, egzoz dirseği ve soğutma devresi", "Heat exchanger, exhaust elbow and cooling circuit"),
            ("Şaft, saildrive, şanzıman ve pervane", "Shaft, saildrive, gearbox and propeller"),
            ("Kışlama ve sezon açılışı", "Winterisation and season commissioning"),
        ],
        "faq": [
            ("Motor bakımı ne sıklıkla yapılmalı?", "How often should the engine be serviced?",
             "Çoğu marin dizel için üreticiler belirli çalışma saatlerinde ya da yılda bir bakım önerir — hangisi önce gelirse. Motorunuzun kılavuzuna göre bir bakım planı çıkarırız.",
             "Most marine diesel manufacturers specify service intervals by running hours or once a year — whichever comes first. We set up a plan based on your engine's manual."),
            ("Tekne suda iken servis verebilir misiniz?", "Can you work while the boat is in the water?",
             "Evet. Motor, jeneratör ve elektrik işlerinin çoğu ponton başında yapılabilir. Şaft, pervane ve saildrive körüğü gibi işler için çekek gerekir.",
             "Yes. Most engine, generator and electrical work can be done at the berth. Shaft, propeller and saildrive-gaiter jobs need a haul-out."),
        ],
    },
    {
        "slug": "jenerator", "no": "02",
        "tr": "Jeneratör", "en": "Generators",
        "img": "1523559094051-53bac879eb80", "img2": "1729997309795-203b2e1b0234",
        "alt": "Kırmızı-siyah jeneratör ünitesi", "alt2": "Makine üzerinde çalışan teknisyen",
        "lead_tr": "Tekne jeneratörlerinin periyodik bakımı, arıza onarımı ve montaj hizmetleri.",
        "lead_en": "Periodic servicing, fault repair and installation of onboard generators.",
        "tags": ["Genset", "AVR"],
        "items": [
            ("Periyodik bakım ve yük testi", "Periodic servicing and load testing"),
            ("Voltaj, frekans ve çalışmama arızaları", "Voltage, frequency and no-start faults"),
            ("Soğutma devresi ve impeller", "Cooling circuit and impeller"),
            ("Ses kabini ve titreşim takozları", "Sound shield and anti-vibration mounts"),
            ("Yeni jeneratör montajı ve devreye alma", "New generator installation and commissioning"),
            ("Transfer panosu ve kara elektriği geçişi", "Transfer switch and shore-power changeover"),
        ],
        "faq": [
            ("Jeneratör çalışıyor ama elektrik vermiyor, neden?", "The generator runs but gives no power — why?",
             "Genellikle AVR, kondansatör, fırça ya da sigorta kaynaklıdır. Yerinde ölçüm yaparak nedeni kesinleştiririz.",
             "Usually the AVR, capacitor, brushes or a breaker. We measure on site to pin down the cause."),
            ("Hangi gücü seçmeliyim?", "What size generator do I need?",
             "Klima, su yapıcı, mutfak ve şarj yüklerinizi birlikte hesaplar, teknenize uygun gücü öneririz.",
             "We add up your A/C, watermaker, galley and charging loads and recommend the right size for your boat."),
        ],
    },
    {
        "slug": "konfor", "no": "03",
        "tr": "Konfor Sistemleri", "en": "Comfort Systems",
        "img": "1604671801989-586dde3c1574", "img2": "1684965413057-e060f78a435d",
        "alt": "Marinada bağlı beyaz-mavi motor yat", "alt2": "Teknenin tik ahşap güvertesi",
        "lead_tr": "Marin klima, su yapıcı ve soğutma sistemlerinin kurulum, bakım ve onarım hizmetleri.",
        "lead_en": "Installation, maintenance and repair of marine air-conditioning, watermaker and refrigeration systems.",
        "tags_tr": ["Klima", "Su yapıcı", "Soğutma"], "tags_en": ["A/C", "Watermaker", "Refrigeration"],
        "items": [
            ("Marin klima bakımı, gaz ve deniz suyu pompası", "Marine A/C servicing, refrigerant and raw-water pump"),
            ("Su yapıcı membran, ön filtre ve pompa bakımı", "Watermaker membranes, pre-filters and pumps"),
            ("Su yapıcı sezon koruması (pickling)", "Watermaker winter protection (pickling)"),
            ("Buzdolabı ve soğutucu sistemleri", "Fridge and freezer systems"),
            ("Boyler ve sıcak su devresi", "Water heater and hot-water circuit"),
            ("Hidrofor ve tatlı su pompaları", "Pressure and fresh-water pumps"),
        ],
        "faq": [
            ("Su yapıcıyı kışın nasıl korumalıyım?", "How should I protect the watermaker over winter?",
             "Uzun süre çalışmayacaksa membran koruyucu solüsyonla korunmalıdır (pickling). Bunu sezon kapanışında sizin için yaparız.",
             "If it will stand idle for a long time the membrane should be pickled with a preservative. We do this for you at season close."),
            ("Klima soğutmuyor, ilk neye bakmalı?", "The A/C isn't cooling — what to check first?",
             "Deniz suyu girişinin ve süzgecin tıkalı olmadığını kontrol edin. Sorun devam ederse pompa, gaz ve kompresörü yerinde kontrol ederiz.",
             "Check the raw-water intake and strainer aren't blocked. If it persists we inspect the pump, refrigerant and compressor on board."),
        ],
    },
    {
        "slug": "elektrik", "no": "04",
        "tr": "Elektrik & Elektronik", "en": "Electrical & Electronics",
        "img": "1544724569-5f546fd6f2b5", "img2": "1635335874521-7987db781153",
        "alt": "Sigorta ve kablolama içeren elektrik panosu", "alt2": "Panoya bağlı kablolar",
        "lead_tr": "Akü grupları, şarj sistemleri, panolar, kara elektriği ve güneş paneli entegrasyonu.",
        "lead_en": "Battery banks, charging systems, panels, shore power and solar integration.",
        "tags": ["12/24V", "230V", "Victron"],
        "items": [
            ("Akü grupları ve akü izleme sistemleri", "Battery banks and battery monitoring"),
            ("Şarj cihazı, inverter ve alternatör", "Chargers, inverters and alternators"),
            ("Kara elektriği bağlantısı ve güvenliği", "Shore-power connection and safety"),
            ("Pano ve kablo yenileme", "Panel and wiring renewal"),
            ("Güneş paneli entegrasyonu", "Solar panel integration"),
            ("Galvanik korozyon ve anot kontrolü", "Galvanic corrosion and anode checks"),
        ],
        "faq": [
            ("Akülerim çabuk bitiyor, neden?", "My batteries drain fast — why?",
             "Akü yaşı, yanlış şarj profili, zayıf alternatör ya da kaçak akım olabilir. Sistemi ölçerek gerçek nedeni buluruz.",
             "It could be battery age, a wrong charge profile, a weak alternator or a parasitic draw. We measure the system to find the real cause."),
            ("Lityum aküye geçebilir miyim?", "Can I switch to lithium batteries?",
             "Çoğu teknede mümkündür ama şarj cihazı, alternatör regülatörü ve koruma sisteminin uyumlu olması gerekir. Mevcut sistemi inceleyip yol haritası çıkarırız.",
             "On most boats yes, but the charger, alternator regulation and protection must be compatible. We review your system and plan the upgrade."),
        ],
    },
    {
        "slug": "govde", "no": "05",
        "tr": "Gövde & Polyester", "en": "Hull & Polyester",
        "img": "1663674672961-bb3fcdbccd60", "img2": "1789943416860-48626db541c5",
        "alt": "Karaya çekilmiş teknenin boyalı gövdesi", "alt2": "Güvertede sarılı halatlar ve usturmaça",
        "lead_tr": "Çekek döneminde zehirli boya, jelkot tamiri, ozmoz uygulaması ve anot değişimi.",
        "lead_en": "Antifouling, gelcoat repair, osmosis treatment and anode replacement during haul-out.",
        "tags_tr": ["Zehirli boya", "Jelkot", "Ozmoz"], "tags_en": ["Antifouling", "Gelcoat", "Osmosis"],
        "items": [
            ("Zehirli boya (antifouling) uygulaması", "Antifouling application"),
            ("Jelkot tamiri, pasta ve cila", "Gelcoat repair, compounding and polishing"),
            ("Ozmoz tespiti ve tedavisi", "Osmosis survey and treatment"),
            ("Polyester tamir ve güçlendirme", "Polyester repair and reinforcement"),
            ("Anot değişimi", "Anode replacement"),
            ("Tik güverte bakımı", "Teak deck care"),
        ],
        "faq": [
            ("Zehirli boya ne zaman yenilenmeli?", "When should antifouling be renewed?",
             "Kullanıma ve boya tipine bağlı olarak genellikle her sezon ya da iki sezonda bir. Çekek sırasında gövdeyi inceleyip öneri veririz.",
             "Typically every season or two depending on use and paint type. We inspect the hull during haul-out and advise."),
            ("Ozmoz olup olmadığını nasıl anlarım?", "How do I know if my hull has osmosis?",
             "Gövdede kabarcıklar ozmoz belirtisi olabilir. Nem ölçümü ve inceleme ile durumu netleştirip seçenekleri anlatırız.",
             "Blisters on the hull can be a sign. We confirm with moisture readings and inspection, then explain the options."),
        ],
    },
    {
        "slug": "yedek-parca", "no": "06",
        "tr": "Yedek Parça", "en": "Spare Parts",
        "img": "1567177173026-402dd75a5ab7", "img2": "1619642751034-765dfdf7c58e",
        "alt": "Pirinç ve gri metal mekanik parçalar", "alt2": "Motor üzerinde anahtarla çalışan teknisyen",
        "lead_tr": "Servis verdiğimiz motor ve ekipmanlar için orijinal ve muadil yedek parça tedariki ve montajı.",
        "lead_en": "Supply and fitting of genuine and equivalent parts for the engines and equipment we service.",
        "tags_tr": ["Filtre", "Impeller", "Bakım kiti"], "tags_en": ["Filters", "Impellers", "Kits"],
        "items": [
            ("Yağ, yakıt ve hava filtreleri", "Oil, fuel and air filters"),
            ("Impeller ve pompa kitleri", "Impellers and pump kits"),
            ("Kayış, conta ve bakım kitleri", "Belts, gaskets and service kits"),
            ("Anotlar", "Anodes"),
            ("Motor ve jeneratör yedek parçaları", "Engine and generator spares"),
            ("Teknede bulundurulacak yedek seti önerisi", "Recommended onboard spares kit"),
        ],
        "faq": [
            ("Parçayı ne kadar sürede getirirsiniz?", "How fast can you get a part?",
             "Stoktaki parçalar aynı gün takılabilir. Sipariş gereken parçaların süresi markaya göre değişir; teklifte net olarak belirtiriz.",
             "In-stock parts can be fitted the same day. Lead times for ordered parts vary by brand; we state them clearly in the quote."),
            ("Teknede hangi yedekleri bulundurmalıyım?", "Which spares should I keep on board?",
             "En azından filtre seti, impeller, kayış ve birkaç sigorta. Motorunuza özel bir liste hazırlayabiliriz.",
             "At minimum a filter set, impeller, belt and some fuses. We can prepare a list specific to your engine."),
        ],
    },
]

GENERAL_FAQ = [
    ("Hangi bölgelere hizmet veriyorsunuz?", "Which areas do you cover?",
     "Merkezimiz Sığacık'tadır (Akkum Caddesi 4/26C). Teos Marina ve çevresindeki teknelere hizmet veriyoruz; uzak noktalar için lütfen arayın.",
     "We are based in Sığacık (Akkum Caddesi 4/26C) and serve boats at Teos Marina and the surrounding area; for other locations please call."),
    ("Yabancı tekne sahiplerine hizmet veriyor musunuz?", "Do you work with foreign boat owners?",
     "Evet. İletişim ve teklifleri İngilizce de yürütebiliriz.",
     "Yes. We can handle communication and quotes in English."),
    ("Teklif ücretsiz mi?", "Is the quote free?",
     "Arıza tespiti gerektiren durumlarda keşif yapılır; keşif ve işçilik koşullarını işe başlamadan önce açıkça paylaşırız.",
     "Where diagnosis is needed we inspect first; inspection and labour terms are shared clearly before any work starts."),
    ("Acil durumda ne yapmalıyım?", "What should I do in an emergency?",
     "Bizi arayın veya WhatsApp'tan konumunuzu ve arızanın kısa bir videosunu gönderin.",
     "Call us, or send your location and a short video of the fault on WhatsApp."),
]


def svc_tags(s, lang):
    if "tags" in s:
        return s["tags"]
    return s["tags_tr"] if lang == "tr" else s["tags_en"]


def tags_html(s, cls="tags mono"):
    tr, en = svc_tags(s, "tr"), svc_tags(s, "en")
    extra = f' data-en-list="{a("|".join(en))}"' if tr != en else ""
    return f'<ul class="{cls}"{extra}>' + "".join(f"<li>{escape(t)}</li>" for t in tr) + "</ul>"


def faq_html(items):
    out = []
    for q_tr, q_en, a_tr, a_en in items:
        out.append(
            f'''<details class="faq">
              <summary><span data-en="{a(q_en)}">{escape(q_tr)}</span><i aria-hidden="true"></i></summary>
              <p data-en="{a(a_en)}">{escape(a_tr)}</p>
            </details>''')
    return "\n".join(out)


def page_hero(photo, alt, crumbs, title_tr, title_en, lead_tr, lead_en, kicker_tr="", kicker_en=""):
    """title_tr may contain <em>; title_en uses 'plain|emphasis'."""
    crumb_html = '<a href="index.html" data-en="Home">Ana sayfa</a>'
    for href, tr, en in crumbs:
        crumb_html += '<span aria-hidden="true">/</span>'
        crumb_html += (f'<a href="{href}" data-en="{a(en)}">{escape(tr)}</a>' if href
                       else f'<span aria-current="page" data-en="{a(en)}">{escape(tr)}</span>')
    kicker = (f'<p class="eyebrow mono reveal-up"><span class="dot"></span><span data-en="{a(kicker_en)}">{escape(kicker_tr)}</span></p>'
              if kicker_tr else "")
    return f'''
    <section class="page-hero">
      <div class="hero__media"><img src="{img(photo, 2000, 72)}" alt="{a(alt)}" fetchpriority="high"></div>
      <div class="hero__veil"></div>
      <div class="wrap page-hero__content">
        <nav class="crumbs mono reveal-up" aria-label="Breadcrumb">{crumb_html}</nav>
        {kicker}
        <h1 class="page-hero__title"><span class="line"><span data-en="{a(title_en)}">{title_tr}</span></span></h1>
        <p class="hero__lead reveal-up" data-en="{a(lead_en)}">{escape(lead_tr)}</p>
      </div>
    </section>'''


CTA_BAND = '''
    <section class="cta cta--compact">
      <div class="cta__bg parallax-wrap" aria-hidden="true">
        <img class="parallax" src="https://images.unsplash.com/photo-1773593893090-27d17a880a07?auto=format&fit=crop&w=2000&q=70" alt="" loading="lazy">
      </div>
      <div class="wrap cta__inner">
        <p class="kicker mono kicker--light" data-en="Service request">Servis talebi</p>
        <h2 class="cta__title split" data-en="Contact us for|service requests.">Servis talepleriniz için <em>bize ulaşın.</em></h2>
        <div class="hero__cta">
          <a class="btn btn--signal" href="https://wa.me/905323115642?text=Merhaba%2C%20teknem%20i%C3%A7in%20servis%20talebim%20var.%20Konumum%3A" target="_blank" rel="noopener" data-en="Contact via WhatsApp">WhatsApp ile İletişim</a>
          <a class="btn btn--ghost" href="tel:+902324790855">+90 232 479 08 55</a>
        </div>
      </div>
    </section>'''

STEPS = [
    ("Bildirim", "Request", "Telefon veya WhatsApp üzerinden arıza bildirimi.", "Fault report by phone or WhatsApp."),
    ("Teşhis", "Diagnosis", "Yerinde inceleme ve arıza kaynağının tespiti.", "On-site inspection and root-cause identification."),
    ("Teklif", "Quotation", "Parça, işçilik ve süreyi içeren yazılı teklif.", "Written quotation covering parts, labour and duration."),
    ("Teslim", "Delivery", "Onarım, deneme seyri ve teslim raporu.", "Repair, sea trial and handover report."),
]


def steps_row():
    lis = "".join(
        f'''<li class="mini-step reveal-up"><span class="mono">0{i}</span><h3 data-en="{a(en)}">{tr}</h3><p data-en="{a(pen)}">{ptr}</p></li>'''
        for i, (tr, en, ptr, pen) in enumerate(STEPS, 1))
    return f'''
    <section class="section section--tint">
      <div class="wrap">
        <p class="kicker mono" data-en="Process">Süreç</p>
        <h2 class="h2 split" data-en="Service|process.">Servis <em>süreci.</em></h2>
        <ol class="mini-steps">{lis}</ol>
      </div>
    </section>'''


def service_card(s, big=False):
    return f'''
          <a class="scard{' scard--big' if big else ''}" href="hizmet-{s['slug']}.html">
            <div class="scard__img"><img src="{img(s['img'], 900)}" alt="{a(s['alt'])}" loading="lazy"></div>
            <div class="scard__body">
              <span class="svc__no mono">/{s['no']}</span>
              <h3 data-en="{a(s['en'])}">{escape(s['tr'])}</h3>
              <p data-en="{a(s['lead_en'])}">{escape(s['lead_tr'])}</p>
              <span class="scard__more mono"><span data-en="Details">Detaylar</span> <i aria-hidden="true">→</i></span>
            </div>
          </a>'''


def service_page(s):
    items = "".join(
        f'<li class="reveal-up"><span class="mono">{i:02d}</span><span data-en="{a(en)}">{escape(tr)}</span></li>'
        for i, (tr, en) in enumerate(s["items"], 1))
    others = "".join(service_card(o) for o in SERVICES if o is not s)
    wa = f"https://wa.me/905323115642?text=" + escape(
        "Merhaba%2C%20" + s["tr"].replace(" ", "%20").replace("&", "%26") + "%20i%C3%A7in%20servis%20talebim%20var.")
    main = page_hero(
        s["img"], s["alt"], [("hizmetler.html", "Hizmetler", "Services"), (None, s["tr"], s["en"])],
        escape(s["tr"]), s["en"], s["lead_tr"], s["lead_en"],
        f"Hizmet /{s['no']}", f"Service /{s['no']}")
    main += f'''
    <section class="section">
      <div class="wrap detail">
        <div class="detail__main">
          <p class="kicker mono" data-en="Scope">Kapsam</p>
          <h2 class="h2 split" data-en="Scope of|service.">Hizmet <em>kapsamı.</em></h2>
          <ul class="checklist">{items}</ul>
          <figure class="frame frame--wide parallax-wrap">
            <img class="parallax" src="{img(s['img2'], 1400)}" alt="{a(s['alt2'])}" loading="lazy">
          </figure>
        </div>
        <aside class="detail__side">
          <div class="sidecard">
            <p class="mono sidecard__label" data-en="Quick service request">Hızlı servis talebi</p>
            <p class="sidecard__title" data-en="Share your boat, engine and fault details.">Tekne, motor ve arıza bilgilerinizi iletin.</p>
            <a class="btn btn--signal btn--block" href="{wa}" target="_blank" rel="noopener" data-en="Contact via WhatsApp">WhatsApp ile İletişim</a>
            <a class="btn btn--line btn--block" href="tel:+905323115642">+90 532 311 56 42</a>
            <p class="mono sidecard__label sidecard__label--gap" data-en="Related">İlgili</p>
            {tags_html(s, "tags tags--dark mono")}
          </div>
        </aside>
      </div>
    </section>
    {steps_row()}
    <section class="section">
      <div class="wrap faq-wrap">
        <div>
          <p class="kicker mono" data-en="FAQ">SSS</p>
          <h2 class="h2 split" data-en="Frequently asked|questions.">Sık sorulan <em>sorular.</em></h2>
          <a class="link-arrow" href="sss.html"><span data-en="All questions">Tüm sorular</span> →</a>
        </div>
        <div class="faq-list">{faq_html(s['faq'])}</div>
      </div>
    </section>
    <section class="section section--dark">
      <div class="wrap">
        <p class="kicker mono kicker--light" data-en="Other services">Diğer hizmetler</p>
        <div class="scard-grid scard-grid--5">{others}</div>
      </div>
    </section>
    {CTA_BAND}'''
    return {
        "file": f"hizmet-{s['slug']}.html",
        "title": f"{s['tr']} — Rodos Makina · Teos Marina",
        "description": s["lead_tr"],
        "og": s["img"],
        "active": "hizmetler.html",
        "main": main,
    }


# ---------------------------------------------------------------- page files
META_RE = re.compile(r"<!--meta\s*(.*?)-->", re.S)


def load_page(path):
    raw = path.read_text(encoding="utf-8")
    meta = {}
    m = META_RE.match(raw.lstrip())
    if m:
        for line in m.group(1).strip().splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        raw = raw.lstrip()[m.end():]
    return meta, raw


def render_tokens(html):
    """Replace build-time tokens inside page sources."""
    html = html.replace("{{SERVICE_CARDS}}", "".join(service_card(s, big=True) for s in SERVICES))
    html = html.replace("{{GENERAL_FAQ}}", faq_html(GENERAL_FAQ))
    html = html.replace("{{STEPS}}", steps_row())
    html = html.replace("{{CTA}}", CTA_BAND)
    # FAQ page: one group per service
    groups = []
    for s in SERVICES:
        groups.append(f'''
        <div class="faq-group" id="sss-{s['slug']}">
          <h2 class="faq-group__h"><a href="hizmet-{s['slug']}.html" data-en="{a(s['en'])}">{escape(s['tr'])}</a></h2>
          <div class="faq-list">{faq_html(s['faq'])}</div>
        </div>''')
    html = html.replace("{{SERVICE_FAQ}}", "".join(groups))
    # page-hero helper: {{HERO photo|alt|crumbTR|crumbEN|titleTR|titleEN|leadTR|leadEN|kickerTR|kickerEN}}
    def hero_sub(m):
        p = [x.strip() for x in m.group(1).split("||")]
        return page_hero(p[0], p[1], [(None, p[2], p[3])], p[4], p[5], p[6], p[7], p[8], p[9])
    html = re.sub(r"\{\{HERO\s+(.*?)\}\}", hero_sub, html, flags=re.S)
    return html


def nav_links(active):
    out = []
    for href, tr, en in NAV:
        cur = ' aria-current="page"' if href == active else ""
        out.append(f'<a href="{href}"{cur} data-en="{a(en)}">{escape(tr)}</a>')
    return "\n        ".join(out)


def footer_services():
    return "\n          ".join(
        f'<a href="hizmet-{s["slug"]}.html" data-en="{a(s["en"])}">{escape(s["tr"])}</a>' for s in SERVICES)


HEAD = '''<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{og}">
  <meta name="theme-color" content="#0A1724">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preconnect" href="https://images.unsplash.com">
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=GFS+Didot&family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230A1724'/%3E%3Cpath d='M20 46V18h13a9 9 0 0 1 0 18H20m13 0 11 10' stroke='%23FF5A2C' stroke-width='5' fill='none' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
  <script type="application/ld+json">
  {{"@context":"https://schema.org","@type":"AutoRepair","name":"Rodos Makina","legalName":"Rodos Makina Motor Sanayi ve Ticaret Ltd. Şti.","foundingDate":"1950","sameAs":["https://www.instagram.com/rodosmakina/","https://rodosmakina35.sahibinden.com"],"url":"{site}","email":"info@rodosmakina.com","telephone":"+90 232 479 08 55","address":{{"@type":"PostalAddress","streetAddress":"Akkum Caddesi 4/26C, Sığacık","addressLocality":"Seferihisar","addressRegion":"İzmir","addressCountry":"TR"}},"areaServed":"Teos Marina, Sığacık, Seferihisar, İzmir"}}
  </script>
</head>
<body class="{body_class}">
'''


LOGO_RAW = (ROOT / "assets/logo.svg").read_text(encoding="utf-8")
LOGO = re.sub(r'<svg [^>]*?viewBox="([^"]+)"[^>]*>', r'<svg class="logo" viewBox="\1" aria-hidden="true" focusable="false">', LOGO_RAW, count=1)


def assemble(page):
    header = (SRC / "partials/header.html").read_text(encoding="utf-8").replace("{{NAV_LINKS}}", nav_links(page["active"])).replace("{{LOGO}}", LOGO)
    footer = (SRC / "partials/footer.html").read_text(encoding="utf-8").replace("{{FOOTER_SERVICES}}", footer_services()).replace("{{LOGO}}", LOGO)
    head = HEAD.format(
        title=a(page["title"]), desc=a(page["description"]),
        url=f'{SITE}/{"" if page["file"] == "index.html" else page["file"]}',
        og=img(page.get("og", "1545179966-52eca1ba8d6a"), 1200, 70), site=SITE,
        body_class=page.get("body_class", ""))
    return f'{head}{header}\n  <main id="main">\n{page["main"]}\n  </main>\n\n{footer}</body>\n</html>\n'


def main():
    pages = []
    for path in sorted((SRC / "pages").glob("*.html")):
        meta, body = load_page(path)
        name = path.name.replace(".main", "")
        pages.append({
            "file": name,
            "title": meta.get("title", "Rodos Makina"),
            "description": meta.get("description", ""),
            "og": meta.get("og", "1545179966-52eca1ba8d6a"),
            "active": meta.get("active", name),
            "body_class": meta.get("body", ""),
            "main": render_tokens(body),
        })
    pages += [service_page(s) for s in SERVICES]
    for p in pages:
        (ROOT / p["file"]).write_text(assemble(p), encoding="utf-8")
        print("wrote", p["file"])

    urls = "".join(f"  <url><loc>{SITE}/{'' if p['file'] == 'index.html' else p['file']}</loc></url>\n"
                   for p in pages if p["file"] != "404.html")
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n',
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print("wrote sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
