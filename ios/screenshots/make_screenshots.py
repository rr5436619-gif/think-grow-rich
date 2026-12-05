#!/usr/bin/env python3
"""App Store screenshots: 1320x2868 (iPhone 6.9") for ar / en / de.
usage: make_screenshots.py path/to/index.html out_dir"""
import asyncio, json, sys, pathlib, datetime
from playwright.async_api import async_playwright

page_path = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)

SAMPLE = {
 "ar": dict(give="متجر إلكتروني يخدم 100 عميل بجودة وأمانة", plan="منتج جديد كل شهر وتسويق يومي", why="أمان عائلتي وتعليم أولادي",
            steps=["التواصل مع 10 عملاء جدد هذا الأسبوع", "إطلاق صفحة المتجر", "تعلّم التسويق الرقمي"],
            team=[("سامر", "محاسب"), ("ليلى", "تصميم")], dec="أبدأ مشروعي هذا الشهر"),
 "en": dict(give="an online shop serving 100 customers with quality and honesty", plan="One new product every month and daily marketing", why="Security for my family",
            steps=["Contact 10 new customers this week", "Launch the shop page", "Learn digital marketing"],
            team=[("Sam", "Accountant"), ("Lena", "Design")], dec="I start my project this month"),
 "de": dict(give="einen Onlineshop, der 100 Kunden mit Qualität und Ehrlichkeit bedient", plan="Jeden Monat ein neues Produkt und tägliches Marketing", why="Sicherheit für meine Familie",
            steps=["Diese Woche 10 neue Kunden kontaktieren", "Shopseite starten", "Digitales Marketing lernen"],
            team=[("Sami", "Buchhalter"), ("Lena", "Design")], dec="Ich starte mein Projekt diesen Monat"),
}

def state(lang):
    s = SAMPLE[lang]; today = datetime.date.today()
    days = {}
    for i in range(1, 22):
        d = today - datetime.timedelta(days=i)
        days[d.isoformat()] = {"am": True, "pm": i % 4 != 0, "note": ""}
    days[today.isoformat()] = {"am": True, "pm": False, "note": ""}
    steps = [{"id": f"s{i}", "text": t, "date": (today + datetime.timedelta(days=7*(i+1))).isoformat(), "done": i == 0} for i, t in enumerate(s["steps"])]
    return {"goal": {"amount": "100000", "cur": "€", "give": s["give"], "date": (today + datetime.timedelta(days=345)).isoformat(),
                     "plan": s["plan"], "why": s["why"], "statement": ""},
            "days": days, "pr": {str(i): v for i, v in enumerate([5,4,5,3,4,4,3,5,2,3,4,3,2])},
            "steps": steps, "revs": [], "decs": [{"id": "d1", "date": today.isoformat(), "text": s["dec"]}],
            "team": [{"id": f"t{i}", "name": n, "role": r} for i, (n, r) in enumerate(s["team"])], "meets": [],
            "fears": [6,4,2,3,5,2],
            "fearHist": [{"date": today.isoformat(), "s": [6,4,2,3,5,2]}, {"date": (today - datetime.timedelta(days=30)).isoformat(), "s": [8,7,3,4,6,3]}]}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for lang in ("ar", "en", "de"):
            ctx = await b.new_context(viewport={"width": 440, "height": 956}, device_scale_factor=3, locale=lang)
            pg = await ctx.new_page()
            await pg.goto(page_path.as_uri())
            await pg.evaluate(f"localStorage.setItem('tgr_v1', {json.dumps(json.dumps(state(lang)))}); localStorage.setItem('tgr_lang','{lang}')")
            await pg.reload(); await pg.wait_for_timeout(800)
            await pg.evaluate("regenStatement()"); await pg.wait_for_timeout(2000)  # let toast fade
            shots = [("1_home", "go('home')"), ("2_goal", "go('goal')"),
                     ("3_principles", "go('principles'); togglePr(2)"), ("4_plan", "go('plan')"), ("5_fears", "go('fears')")]
            for name, js in shots:
                await pg.evaluate(js); await pg.wait_for_timeout(400)
                await pg.screenshot(path=str(out / f"{lang}_{name}.png"))
            await ctx.close()
        await b.close()
    print("done:", sorted(x.name for x in out.iterdir()))

asyncio.run(main())
