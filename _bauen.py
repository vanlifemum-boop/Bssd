#!/usr/bin/env python3
"""Baut die statischen BSSD-Seiten aus den Inhalten in _inhalt/.

Jede Datei in _inhalt/ beginnt mit einem Kopfblock (Schlüssel: Wert), getrennt
durch eine Zeile '---' vom HTML-Inhalt. Kopf, Säulen-Umschalter und Fuß werden
hier einheitlich ergänzt. Aufruf:  python3 _bauen.py
"""
import pathlib
import html
import re

WURZEL = pathlib.Path(__file__).resolve().parent
QUELLE = WURZEL / "_inhalt"

# ---- Kontaktangaben: zentral für alle Seiten ------------------------------
STAMM = {
    "email": "info@bssd-abi.de",
    "messenger": "0176 41504753",  # Schriftlicher Kontakt, keine Anrufzusage
    "messenger_international": "+4917641504753",
    "telefon": "",    # Optional: separate Nummer für Telefonanrufe
    "ort": "",        # z. B. Einsatzgebiet / Stadt
}

def wert(schluessel, text):
    if schluessel in {"whatsapp", "telegram"}:
        nummer = re.sub(r"[^0-9]", "", STAMM["messenger_international"])
        ziel = ("https://wa.me/" if schluessel == "whatsapp" else "https://t.me/+") + nummer
        label = html.escape(STAMM["messenger"])
        return f'<a href="{ziel}" rel="noreferrer">{label}</a>'
    v = STAMM[schluessel].strip()
    if not v:
        return '<span class="leise">Noch nicht hinterlegt</span>'
    label = html.escape(v)
    if schluessel == "email":
        return f'<a href="mailto:{html.escape(v, quote=True)}">{label}</a>'
    if schluessel == "telefon":
        nummer = re.sub(r"[^+0-9]", "", v)
        return f'<a href="tel:{nummer}">{label}</a>'
    return label

NAV = [
    ("beratung/", "Beratung", "beratung"),
    ("sport/", "Sport", "sport"),
    ("schulungen/", "Schulungen", "schulungen"),
    ("anti-gewalt-training/", "Anti-Gewalt-Training", "aat"),
    ("ueber-mich/", "Über mich", "ueber"),
]
SAEULEN = [("01", "Beratung", "beratung"), ("02", "Sport", "sport"), ("03", "Schulungen", "schulungen")]

AKTIV_ATTR = ' aria-current="page"'

def kopf(r, aktiv):
    links = "\n".join(
        f'        <a href="{r}{h}"{AKTIV_ATTR if k == aktiv else ""}>{t}</a>'
        for h, t, k in NAV
    )
    return f"""  <a class="skip-link" href="#inhalt">Zum Inhalt springen</a>

  <header class="kopf">
    <div class="container kopf__inner">
      <a class="marke" href="{r}index.html" aria-label="BSSD — zur Startseite">
        <span class="marke-icon" aria-hidden="true"><i></i><i></i><i></i></span>
        <span class="marke__wort">BSSD</span>
        <span class="marke__zusatz">Beratung · Schulungen · Sport · Dienstleistungen</span>
      </a>
      <button type="button" class="burger" aria-label="Menü öffnen" aria-expanded="false" aria-controls="hauptnav">☰</button>
      <nav class="nav" id="hauptnav" aria-label="Hauptnavigation">
{links}
        <a class="knopf" href="{r}kontakt/"{AKTIV_ATTR if aktiv == "kontakt" else ""}>Kontakt <span aria-hidden="true">↗</span></a>
      </nav>
    </div>
  </header>
"""

def umschalter(r, aktiv):
    if aktiv not in {k for _, _, k in SAEULEN}:
        return ""
    punkte = "\n".join(
        f'      <li><a href="{r}{k}/" data-s="{k}"{AKTIV_ATTR if k == aktiv else ""}><span>{n}</span>{t}</a></li>'
        for n, t, k in SAEULEN
    )
    return f"""
  <nav class="umschalter" aria-label="Die drei Säulen">
    <ul class="umschalter__liste container">
{punkte}
    </ul>
  </nav>
"""

def fuss(r):
    return f"""
  <footer class="fuss">
    <div class="container">
      <div class="fuss__raster">
        <div>
          <a class="marke" href="{r}index.html"><span class="marke__wort">BSSD</span></a>
          <p style="margin-top:16px">Beratung &amp; Schulungen &amp; Sport &amp; Dienstleistungen<br />Gregor Nebel</p>
        </div>
        <div>
          <h4>Säulen</h4>
          <ul>
            <li><a href="{r}beratung/">01 · Beratung</a></li>
            <li><a href="{r}sport/">02 · Sport</a></li>
            <li><a href="{r}schulungen/">03 · Schulungen</a></li>
            <li><a href="{r}anti-gewalt-training/">Einzel-AAT®</a></li>
          </ul>
        </div>
        <div>
          <h4>BSSD</h4>
          <ul>
            <li><a href="{r}ueber-mich/">Über mich</a></li>
            <li><a href="{r}kontakt/">Kontakt</a></li>
            <li><a href="{r}impressum/">Impressum</a></li>
            <li><a href="{r}datenschutz/">Datenschutz</a></li>
          </ul>
        </div>
        <div>
          <h4>Kontakt</h4>
          <ul>
            <li><span class="kontakt-label">E-Mail &amp; Anfragen</span>{wert("email", "E-Mail")}</li>
            <li><span class="kontakt-label">WhatsApp · schriftlich</span>{wert("whatsapp", "WhatsApp")}</li>
            <li><span class="kontakt-label">Telegram · schriftlich</span>{wert("telegram", "Telegram")}</li>
          </ul>
        </div>
      </div>
      <div class="fuss__unten">
        <span>© <span id="jahr">2026</span> BSSD · Gregor Nebel</span>
        <span>Aggression verstehen · Verhalten ändern · Zukunft gestalten</span>
      </div>
    </div>
  </footer>
"""

def seite(meta, inhalt):
    tiefe = len(pathlib.PurePosixPath(meta["pfad"]).parts) if meta["pfad"] else 0
    r = "../" * tiefe
    saeule = meta.get("saeule", "beratung")
    aktiv = meta.get("aktiv", "")
    inhalt = (inhalt.replace("{R}", r)
              .replace("{EMAIL}", wert("email", "E-Mail"))
              .replace("{TELEFON}", wert("telefon", "Telefon"))
              .replace("{WHATSAPP}", wert("whatsapp", "WhatsApp"))
              .replace("{TELEGRAM}", wert("telegram", "Telegram"))
              .replace("{ORT}", wert("ort", "Ort / Einsatzgebiet"))
              .replace("{EMAIL_ROH}", html.escape(STAMM["email"].strip(), quote=True))
              .replace("{SEND_DISABLED}", "disabled")
              .replace("{KONTAKT_STATUS}", "" if STAMM["email"].strip() else "Die Kontaktmöglichkeit wird gerade eingerichtet. E-Mail-Anfragen sind noch nicht verfügbar.")
              .replace("{KONTAKT_HINWEIS}", "Ihre Anfrage wird direkt an " + html.escape(STAMM["email"].strip()) + " gesendet. Sie erhalten zeitnah eine Antwort." if STAMM["email"].strip() else "Sobald die E-Mail-Adresse hinterlegt ist, können Sie hier eine Anfrage senden."))
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{meta["titel"]}</title>
  <meta name="description" content="{meta["beschreibung"]}" />
  <meta name="theme-color" content="#173c3e" />
  <link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml" />
  <link rel="stylesheet" href="{r}assets/css/bssd.css" />
</head>
<body data-saeule="{saeule}">
  <script>document.documentElement.classList.add("js");</script>
{kopf(r, aktiv)}{umschalter(r, aktiv)}
  <main id="inhalt">
{inhalt.rstrip()}
  </main>
{fuss(r)}
  <script src="{r}assets/js/bssd.js" defer></script>
</body>
</html>
"""

def main():
    for datei in sorted(QUELLE.glob("*.html")):
        roh = datei.read_text(encoding="utf-8")
        kopfteil, inhalt = roh.split("\n---\n", 1)
        meta = dict(z.split(": ", 1) for z in kopfteil.strip().splitlines())
        meta["pfad"] = "" if meta["pfad"] == "-" else meta["pfad"]  # "-" = Startseite
        ziel = WURZEL / meta["pfad"] / "index.html"
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(seite(meta, inhalt), encoding="utf-8")
        print("gebaut:", ziel.relative_to(WURZEL))

if __name__ == "__main__":
    main()
