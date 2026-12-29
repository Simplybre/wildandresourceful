#!/usr/bin/env python3
"""Builds the Wild & Resourceful site.

Posts live in _src/posts/<slug>.html: a JSON header in an HTML comment, then the post body.
Run:  python3 _src/build.py   (writes the pages into the repo root)
"""
import json, re, html, datetime, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE_URL = "https://wildandresourceful.com"
SITE_NAME = "Wild & Resourceful"
TAGLINE = "Live smarter. Spend less. Explore more."
CATS = ["Family", "Outdoors", "Tech", "Trades", "Shopping", "AI", "Deals", "Travel"]

LINKS = [
    ("gumroad", "Gumroad", "https://wildandresourceful.gumroad.com", "All my products live here. This site just links out."),
    ("amazon", "Amazon", "https://link.amazon/B0ajHIUrO", "simplybre's Amazon Page: things I actually use."),
    ("pinterest", "Pinterest", "https://www.pinterest.com/SimplyBreBusiness/", "@SimplyBreBusiness: every post gets a pin."),
    ("instagram", "Instagram", "https://www.instagram.com/glowupinsilence91/", "@glowupinsilence91: products and books."),
]
ICONS = {
    "gumroad": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
    "amazon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/><path d="M3 4h2l2.4 11h10.4L20 7H6.2"/></svg>',
    "pinterest": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22v-7"/><path d="M8 3h8l-1 6 3 3H6l3-3-1-6z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
}
DEAL = ("The Subscription Audit Checklist is free on Gumroad right now. Find the subscriptions you're not using before the next renewal hits.",
        "https://wildandresourceful.gumroad.com/l/dmttiu", "Get it on Gumroad →")
# Trending: slugs in order (top = #1). Unknown slugs are skipped.
TRENDING = ["how-to-get-contractor-license-minnesota", "start-house-cleaning-business-school-hours"]

e = lambda s: html.escape(str(s), quote=True)
cslug = lambda c: c.lower()
cat_img = lambda c: f"/assets/img/cat-{cslug(c)}.png"
img_of = lambda p: p.get("photo") or p.get("cover") or cat_img(p["cat"])


def load_posts():
    posts = []
    for f in sorted((SRC / "posts").glob("*.html")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->\s*(.*)", raw, re.S)
        meta = json.loads(m.group(1)); meta["body"] = m.group(2).strip()
        meta.setdefault("slug", f.stem)
        posts.append(meta)
    return sorted(sorted(posts, key=lambda p: p.get("order", 99)), key=lambda p: p["date"], reverse=True)


def fdate(d):
    value = datetime.date.fromisoformat(d)
    return f"{value:%b} {value.day}, {value.year}"



def product_price(p):
    cents=p["priceCents"]
    if cents==0:
        return "Free · Pay what you want" if p.get("payWhatYouWant") else "Free"
    amount=f"${cents/100:.2f}".removesuffix(".00")
    return amount + ("+" if p.get("payWhatYouWant") else "")


def digital_product_card(p):
    price=product_price(p)
    cta="Get it on Gumroad ↗" if p["priceCents"]==0 else "View & buy on Gumroad ↗"
    return f'<article class="digital-product" id="product-{e(p["slug"])}"><a class="digital-cover" href="{e(p["url"])}" target="_blank" rel="noopener" aria-label="View {e(p["name"])} on Gumroad"><img src="{e(p["image"])}" alt="{e(p["name"])} product cover" loading="lazy"></a><div class="digital-copy"><span class="eyebrow">{e(p["format"])}</span><h3>{e(p["name"])}</h3><p>{e(p["dek"])}</p><div class="product-purchase"><strong class="product-price">{e(price)}</strong><a class="button product-button" href="{e(p["url"])}" target="_blank" rel="noopener" aria-label="{e(cta)}: {e(p["name"])}">{e(cta)}</a></div></div></article>'


def pin_card(p):
    save='https://www.pinterest.com/pin/create/button/?'+urllib.parse.urlencode({'url':p['url'],'media':SITE_URL+p['image'],'description':p['title']})
    return f'<figure class="pin-card"><a href="{e(p["url"])}" target="_blank" rel="noopener" aria-label="View {e(p["name"])} on Gumroad"><img src="{e(p["image"])}" alt="{e(p["title"])}" width="1000" height="1500" loading="lazy"></a><figcaption><a class="pin-save" href="{e(save)}" target="_blank" rel="noopener">Save to Pinterest</a><a class="text-link" href="{e(p["url"])}" target="_blank" rel="noopener">{e(p["name"])} ↗</a></figcaption></figure>'


def write(path, text):
    f = ROOT / path.strip("/") / "index.html" if not path.endswith(".xml") and not path.endswith(".txt") and not path.endswith(".json") else ROOT / path.strip("/")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")

# Editorial layout. Original category URLs remain public; four new topic pages
# group existing categories without rewriting article slugs or their content.
TOPICS = [
    ("everyday-life", "Everyday life", ("Family",), "/assets/photos/editorial/january-reset.webp",
     "Small ideas for busy households, family life and finding time for yourself."),
    ("outdoors", "Outdoors", ("Outdoors", "Travel"), "/assets/photos/editorial/campground.webp",
     "Camping, fishing, time outside and practical ways to plan your next adventure."),
    ("money-savings", "Money & savings", ("Deals", "Shopping"), "/assets/photos/editorial/coupon-stacking.webp",
     "Spend thoughtfully, keep more of your money and make better buying decisions."),
    ("work-tech", "Work, tech & creativity", ("Trades", "Tech", "AI"), "/assets/photos/editorial/checking-ai.webp",
     "Useful skills, independent work, creativity and everyday technology."),
]
DESCS = {
    "Family":"Practical ideas for busy households and family life.",
    "Outdoors":"Camping, time outside and your next adventure.",
    "Tech":"Everyday technology made approachable.",
    "Trades":"Practical skills for your work and small business.",
    "Shopping":"Thoughtful purchasing, useful finds and shopping guides.",
    "AI":"Learn to use AI thoughtfully, with clear practical examples.",
    "Deals":"Save money and get more from your everyday spending.",
    "Travel":"Plan your next change of scenery.",
}

# Editorial illustrations are distinct from the original article assets.
# Each is a generated photographic still-life; original photos and graphics stay intact.
EDITORIAL_PHOTOS = {'holiday-return-deadlines': 'holiday-returns', 'what-to-buy-in-january': 'winter-shopping', 'january-reset-for-tired-moms': 'january-reset', 'price-dropped-after-you-bought-it': 'price-adjustment', 'cashback-apps-worth-keeping': 'cashback-apps', 'stack-sale-coupon-cash-back': 'coupon-stacking', 'family-campground-packing-list': 'campground', 'write-contractor-bid-without-underpricing': 'contractor-bid', 'check-ai-answers-before-you-use-them': 'checking-ai', 'find-cancel-forgotten-subscriptions': 'subscriptions', 'how-to-get-contractor-license-minnesota': 'contractor-license', 'start-house-cleaning-business-school-hours': 'house-cleaning'}

def cover(p):
    scene = EDITORIAL_PHOTOS.get(p["slug"])
    return f"/assets/photos/editorial/{scene}.webp" if scene else (p.get("cover") or p.get("photo") or f"/assets/photos/{p['cat'].lower()}.jpg")


def card(p):
    return f'<article class="story"><a class="story-photo" href="/{e(p["slug"])}/" tabindex="-1" aria-hidden="true"><img src="{e(cover(p))}" alt="" loading="lazy"></a><div class="story-copy"><p class="story-category">{e(p["cat"])}</p><h3><a href="/{e(p["slug"])}/">{e(p["title"])}</a></h3><p>{e(p["dek"])}</p><small>{fdate(p["date"])} · {p["read"]} min read</small></div></article>'

def section_head(title, url=None, link=None):
    return f'<div class="editorial-section-heading"><h2>{e(title)}</h2>'+ (f'<a class="text-link" href="{url}">{e(link)}</a>' if url else '') + '</div>'

def topic_tiles():
    return '<div class="editorial-topics">'+''.join(
        f'<a class="editorial-topic" href="/topics/{slug}/"><img src="{photo}" alt="" loading="lazy"><h3>{e(label)}</h3></a>'
        for slug,label,cats,photo,description in TOPICS)+'</div>'

def topic_nav(active=None):
    links=[('/blog/','All articles')]+[(f'/topics/{slug}/',label) for slug,label,_,_,_ in TOPICS]
    return '<nav class="journal-topics" aria-label="Journal topics">'+''.join(
        f'<a href="{u}"'+(' aria-current="page"' if active==u else '')+f'>{e(label)}</a>' for u,label in links)+'</nav>'

def newsletter():
    return '''<section class="newsletter" id="subscribe" aria-labelledby="newsletter-title"><div><h2 id="newsletter-title">A note from Bre.</h2><p>New journal posts, practical tools and worthwhile finds, straight to your inbox.</p></div><div class="newsletter-form"><div class="ml-embedded" data-form="0EYfuG"></div><p class="signup-note">Free to join. Unsubscribe anytime. <a href="/privacy/">Privacy policy</a>.</p><noscript><p>Enable JavaScript to sign up or <a href="/contact/">contact Bre</a>.</p></noscript></div></section>'''

def page(title, desc, path, main, side="", active=None, extra_head="", image="/assets/photos/hero.jpg"):
    primary = [("/", "Home"),("/blog/", "Journal"),("/tools/", "Free tools"),("/shop/", "Shop"),("/about/", "About")]
    current = lambda u: ' aria-current="page"' if path==u or (u=='/blog/' and (path.startswith('/topics/') or path.startswith('/category/'))) or (u=='/tools/' and path.startswith('/tools/')) else ''
    nav=''.join(f'<a href="{u}"{current(u)}>{label}</a>' for u,label in primary)
    nav += '<a class="nav-newsletter" href="#subscribe">Newsletter</a>'
    layout = f'<div class="editorial-reading-layout wrap"><main id="main">{main}</main><aside class="editorial-aside">{side}</aside></div>' if side else f'<main id="main" class="editorial-main wrap">{main}</main>'
    footer_topics=''.join(f'<a href="/topics/{slug}/">{e(label)}</a>' for slug,label,_,_,_ in TOPICS)
    external=''.join(f'<a href="{u}" target="_blank" rel="noopener">{e(n)}</a>' for _,n,u,_ in LINKS)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE_URL}{path}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE_URL}{path}"><meta property="og:image" content="{SITE_URL}{e(image)}"><meta property="og:site_name" content="Wild &amp; Resourceful"><meta name="twitter:card" content="summary_large_image">{extra_head}<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet"><link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/launch.css"><link rel="stylesheet" href="/assets/editorial.css"></head><body class="editorial {'home' if path=='/' else 'interior'}"><a class="skip-link" href="#main">Skip to content</a><header class="header editorial-header"><div class="editorial-masthead wrap"><a class="editorial-brand" href="/">Wild <i>&amp;</i> Resourceful</a><p>A lifestyle journal by SimplyBre</p></div><div class="editorial-nav"><div class="wrap navigation"><button class="menu-toggle" aria-expanded="false" aria-controls="site-menu" type="button">Menu <span aria-hidden="true">☰</span></button><nav id="site-menu" aria-label="Main navigation">{nav}</nav><form class="search" action="/search/" role="search"><input type="search" name="q" aria-label="Search the site" placeholder="Search"><button aria-label="Search" type="submit">⌕</button></form></div></div></header>{layout}<div class="wrap newsletter-wrap">{newsletter()}</div><footer class="editorial-footer"><div class="wrap editorial-footer-grid"><div><a class="footer-brand" href="/">Wild &amp; Resourceful</a><p>A Minnesota mom, writer and maker sharing what she learns.</p><p class="affiliate-note">As an Amazon Associate I earn from qualifying purchases. I may earn commissions through affiliate links.</p></div><div><h2>Explore</h2><a href="/blog/">Journal</a>{footer_topics}</div><div><h2>More</h2><a href="/tools/">Free tools</a><a href="/shop/">Digital shop</a><a href="/about/">About Bre</a><a href="/contact/">Contact</a></div><div><h2>Elsewhere</h2>{external}</div></div><div class="wrap editorial-footer-bottom"><span>© {datetime.date.today().year} Wild &amp; Resourceful</span><div><a href="/privacy/">Privacy</a><a href="/disclosure/">Affiliate disclosure</a></div></div></footer><script src="/assets/site.js" defer></script><script src="/assets/mailerlite.js" defer></script></body></html>'''

def home_main(posts):
    # A designated featured post wins; otherwise give the newest non-shopping
    # story the lead while keeping the shopping guides in the date-sorted feed.
    lead = next((p for p in posts if p.get("featured")), next((p for p in posts if p["cat"] not in ("Shopping", "Deals")), posts[0] if posts else None))
    others=[p for p in posts if p is not lead]
    lead_title = "A January reset for tired moms" if lead and lead["slug"]=="january-reset-for-tired-moms" else (lead["title"] if lead else "")
    lead_image = cover(lead) if lead else ""
    feature = f'''<section class="editorial-feature"><a class="feature-image" href="/{e(lead["slug"])}/" tabindex="-1" aria-hidden="true"><img src="{e(lead_image)}" alt="" fetchpriority="high"></a><div class="feature-copy"><p class="story-category">Featured in {e(lead["cat"])}</p><h1><a href="/{e(lead["slug"])}/">{e(lead_title)}</a></h1><p>{e(lead["dek"])}</p><a class="button" href="/{e(lead["slug"])}/">Read the story</a><small>{fdate(lead["date"])} · {lead["read"]} min read</small></div></section>''' if lead else '<h1>Wild &amp; Resourceful</h1>'
    return f'''{feature}<section class="editorial-welcome"><h2>Hi, I'm Bre.</h2><div><p>I'm a Minnesota mom of two who loves being outside, saving money, learning new things and making life work a little better. This is where I share what I’m figuring out, from family adventures to technology and the things I build along the way.</p><a class="text-link" href="/about/">A little more about me</a></div></section>
<section class="editorial-section" id="topics">{section_head("Explore by interest")}{topic_tiles()}</section>
<section class="editorial-section" id="latest">{section_head("From the journal","/blog/","All articles")}<div class="stories-grid editorial-stories">{''.join(card(p) for p in others[:4])}</div></section>
<section class="editorial-section" id="resources">{section_head("Free tools","/tools/","View all tools")}{tool_cards()}</section>
<section class="editorial-shop"><div><h2>Made by SimplyBre.</h2><p>Digital planners, checklists and practical resources for home, work and learning.</p><a class="button" href="/shop/">Visit the shop</a></div><a href="/shop/#product-ubxcf" class="shop-preview" aria-label="Explore Dinner’s Decided"><img src="/assets/products/digital/ubxcf.jpg" alt="Dinner’s Decided digital meal planner" loading="lazy"></a></section>'''

def feed_main(posts, cat=None, topic=None):
    if topic:
        slug,title,cats,photo,description=topic
        selected=[p for p in posts if p['cat'] in cats]
        active=f'/topics/{slug}/'
    elif cat:
        selected=[p for p in posts if p['cat']==cat]
        title,description,active=cat,DESCS[cat],f'/category/{cslug(cat)}/'
    else:
        selected=posts;title,description,active='The journal','Stories and practical guides about everyday life, the outdoors, money, work and technology.','/blog/'
    cards='<div class="stories-grid editorial-stories">'+''.join(card(p) for p in selected)+'</div>' if selected else '<div class="empty"><p>No articles here yet.</p><a class="text-link" href="/blog/">Browse the journal</a></div>'
    subnav=''
    if topic and len(cats)>1:
        subnav='<nav class="subtopics" aria-label="More specific topics">'+''.join(f'<a href="/category/{cslug(c)}/">{e(c)}</a>' for c in cats)+'</nav>'
    return f'<header class="directory-intro"><h1>{e(title)}</h1><p>{e(description)}</p></header>{topic_nav(active)}{subnav}{cards}'

def post_main(p):
    photo = ''
    if p.get("photo"):
        cap=f'<figcaption>{e(p["photoCaption"])}</figcaption>' if p.get("photoCaption") else ''
        if p["slug"] in EDITORIAL_PHOTOS and p["cat"] != "Outdoors":
            photo=f'<figure class="article-lead-photo"><img src="{e(cover(p))}" alt="" loading="lazy"><figcaption>AI-generated editorial illustration.</figcaption></figure>'
        else:
            photo=f'<figure class="article-lead-photo"><img src="{e(p["photo"])}" alt="{e(p.get("photoCaption") or p["title"])}">{cap}</figure>' 
    tags=''.join(f'<span>{e(t)}</span>' for t in p.get("tags",[]))
    return f'''<article class="reading"><div class="crumb"><a href="/blog/">Journal</a> / <a href="/category/{cslug(p['cat'])}/">{e(p['cat'])}</a></div><p class="story-category">{e(p['cat'])}</p><h1>{e(p['title'])}</h1><p class="article-dek">{e(p['dek'])}</p><div class="meta">By <a href="/about/">SimplyBre</a> · {fdate(p['date'])} · {p['read']} min read</div>{photo}{p['body']}<div class="next"><b>Your next step</b>{e(p["next"])}</div><div class="tags">{tags}</div></article>'''

def sidebar(posts, current):
    related=sorted([p for p in posts if p is not current], key=lambda p:p["cat"]==current["cat"],reverse=True)[:3]
    return '<section class="about-aside"><h2>Hi, I’m Bre.</h2><p>Minnesota mom, writer and maker. I share practical ideas for a resourceful life.</p><a class="text-link" href="/about/">About me</a></section><section class="related-aside"><h2>Keep reading</h2>'+''.join(f'<a href="/{e(p["slug"])}/"><img src="{e(cover(p))}" alt="" loading="lazy"><span>{e(p["title"])}</span></a>' for p in related)+'</section>'

def tool_cards():
    return '''<div class="editorial-tools"><a href="/tools/campground-checklist/" class="editorial-tool"><img src="/assets/photos/editorial/campground.webp" alt="" loading="lazy"><div><h3>Campground packing checklist</h3><p>Make a family camping list, add your extras and print it before you go.</p><span class="text-link">Open checklist</span></div></a><a href="/tools/return-tracker/" class="editorial-tool"><img src="/assets/photos/editorial/holiday-returns.webp" alt="" loading="lazy"><div><h3>Holiday return tracker</h3><p>Know what has to go back first, with store deadlines in one place.</p><span class="text-link">Open tracker</span></div></a></div>'''

def tools_main():
    return '<header class="directory-intro"><h1>Free tools</h1><p>Useful browser tools you can use right now. No account or email required.</p></header>'+tool_cards()+'<p class="tool-footnote">The campground checklist keeps edits while its page is open; print it to keep a copy. The return tracker saves your list in this browser. Nothing you enter in these tools is sent to Wild &amp; Resourceful.</p>'

def shop_main(posts, products, pins):
    groups=''.join(f'<section class="product-group" aria-labelledby="group-{i}"><h2 id="group-{i}">{e(group)}</h2><div class="digital-grid">'+''.join(digital_product_card(p) for p in products if p['category']==group)+'</div></section>' for i,group in enumerate(['Everyday life','Work & business','Learning & curiosity']))
    gifts=[p for p in posts if p['cat'] in ('Shopping','Deals')][:3]
    return f'''<header class="directory-intro"><h1>The shop</h1><p>Digital products made by Bre to make everyday life, work and learning a little easier.</p></header><nav class="journal-topics" aria-label="Shop sections"><a href="#group-0">Everyday life</a><a href="#group-1">Work &amp; business</a><a href="#group-2">Learning &amp; curiosity</a><a href="/tools/">Free tools</a><a href="#shopping-guides">Shopping guides</a></nav><p class="shop-note">Prices are in USD and may change. Gumroad has the final price, included files, requirements and secure checkout details.</p>{groups}<p><a class="text-link" href="https://wildandresourceful.gumroad.com" target="_blank" rel="noopener">Browse the full Gumroad shop</a></p><details class="pin-directory" id="save-for-later"><summary>Save products to Pinterest</summary><div class="pin-grid">{''.join(pin_card(p) for p in pins)}</div><a class="text-link" href="https://www.pinterest.com/SimplyBreBusiness/" target="_blank" rel="noopener">Follow SimplyBre on Pinterest</a></details><section class="editorial-section" id="shopping-guides">{section_head("Thoughtful finds")}<p>I may earn a commission through affiliate links. As an Amazon Associate I earn from qualifying purchases.</p><div class="stories-grid editorial-stories">{''.join(card(p) for p in gifts)}</div><p><a class="text-link" href="https://link.amazon/B0ajHIUrO" target="_blank" rel="sponsored noopener">Browse my Amazon storefront</a></p><p><a class="text-link" href="/family-campground-packing-list/">Campground essentials</a></p></section>'''

def main():
    posts=load_posts()
    products=[p for p in json.loads((SRC/'products.json').read_text(encoding='utf-8')) if not p.get('hidden')]
    pins=json.loads((SRC/'pins.json').read_text(encoding='utf-8'))
    active_cats=[c for c in CATS if any(p['cat']==c for p in posts)]
    for p in posts: assert p['cat'] in CATS, f'{p["slug"]}: unknown category'
    urls=[]
    def emit(path,title,description,body,side="",extra_head="",image="/assets/photos/hero.jpg",index=True):
        write(path,page(title,description,path,body,side,extra_head=extra_head,image=image))
        if index: urls.append(path)
    emit('/','Wild & Resourceful — A lifestyle journal by SimplyBre','Personal lifestyle journal for busy women: practical ideas for everyday life, outdoors, saving money, work and technology.',home_main(posts))
    emit('/blog/','The journal — Wild & Resourceful','Read articles about family life, outdoors, money, business, and technology.',feed_main(posts))
    for topic in TOPICS:
        slug,title,cats,photo,description=topic
        emit(f'/topics/{slug}/',f'{title} — Wild & Resourceful',description,feed_main(posts,topic=topic),image=photo)
    for cat in CATS:
        emit(f'/category/{cslug(cat)}/',f'{cat} guides — Wild & Resourceful',DESCS[cat],feed_main(posts,cat=cat),extra_head='' if cat in active_cats else '<meta name="robots" content="noindex,follow">',index=cat in active_cats)
    for p in posts:
        ld=json.dumps({"@context":"https://schema.org","@type":"BlogPosting","headline":p["title"],"datePublished":p["date"],"author":{"@type":"Person","name":"SimplyBre","url":SITE_URL+"/about/"},"description":p["dek"],"mainEntityOfPage":f"{SITE_URL}/{p['slug']}/"}).replace('<','\\u003c')
        emit(f'/{p["slug"]}/',f'{p.get("seoTitle",p["title"])} — Wild & Resourceful',p['dek'],post_main(p),sidebar(posts,p),extra_head=f'<meta property="og:type" content="article"><script type="application/ld+json">{ld}</script>',image=cover(p))
    for slug,title,desc in [('about','Meet SimplyBre','Meet Bre, a Minnesota mom of two creating practical resources and sharing what she learns.'),('contact','Contact','Get in touch with SimplyBre.'),('disclosure','Affiliate disclosure','How affiliate links and digital products support Wild & Resourceful.'),('privacy','Privacy','How Wild & Resourceful handles email, newsletter subscriptions and website services.')]:
        emit(f'/{slug}/',f'{title} — Wild & Resourceful',desc,(SRC/'pages'/f'{slug}.html').read_text(encoding='utf-8'))
    emit('/tools/','Free tools — Wild & Resourceful','Free campground checklist and holiday return tracker.',tools_main())
    emit('/shop/','Shop — Wild & Resourceful','Digital products, practical resources, free tools and shopping guides.',shop_main(posts,products,pins))
    for slug,title,desc in [('campground-checklist','Family campground packing checklist','Build and print a family campground packing checklist.'),('return-tracker','Holiday return tracker','Track holiday returns by store and deadline.')]:
        emit(f'/tools/{slug}/',f'{title} — Wild & Resourceful',desc,(SRC/'tools'/f'{slug}.html').read_text(encoding='utf-8'),extra_head='<script src="/assets/tools.js" defer></script>')
    emit('/search/','Search — Wild & Resourceful','Search articles, products and free tools.','<header class="directory-intro"><h1 id="sh">Search</h1><p id="sc" role="status" aria-live="polite"></p></header><div id="results"></div>',extra_head='<meta name="robots" content="noindex">',index=False)
    (ROOT/'404.html').write_text(page('Page not found — Wild & Resourceful','Find something to read.','/404/','<header class="directory-intro not-found"><h1>Page not found</h1><p>This page may have moved. Try the journal or head back home.</p><a class="button" href="/">Back to homepage</a><a class="text-link" href="/blog/">Browse the journal</a></header>',extra_head='<meta name="robots" content="noindex">'),encoding='utf-8')
    idx=[dict(slug=p['slug'],title=p['title'],dek=p['dek'],cat=p['cat'],date=fdate(p['date']),read=p['read'],img=cover(p),text=re.sub(r'<[^>]+>',' ',p['body'])+' '+' '.join(p.get('tags',[]))) for p in posts]
    for slug,title,dek,image in [('tools/campground-checklist','Free campground packing checklist','Build and print a family camping checklist.','/assets/photos/editorial/campground.webp'),('tools/return-tracker','Free holiday return tracker','See what has to go back first, by store and deadline.','/assets/photos/editorial/holiday-returns.webp')]:
        idx.append(dict(slug=slug,title=title,dek=dek,cat='Free tools',date='',read=0,img=image,text=dek))
    for product in products:
        idx.append(dict(slug='shop',url='/shop/#product-'+product['slug'],title=product['name'],dek=product['dek'],cat='Digital products',date='',read=0,img=product['image'],text=' '.join([product['category'],product['dek'],product['verifiedTitle'],product['format'],*product.get('keywords',[])]),price=product_price(product),format=product['format'],searchTitle=product['verifiedTitle']))
    write('/posts.json',json.dumps(idx))
    write('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE_URL}{url}</loc></url>\n' for url in urls)+'</urlset>\n')
    write('/robots.txt',f'User-agent: *\nDisallow: /_src/\nDisallow: /search/\nSitemap: {SITE_URL}/sitemap.xml\n')
    print(f'Built {len(posts)} posts, {len(products)} products, {len(TOPICS)} topic collections and two tools.')

if __name__=='__main__':
    main()
