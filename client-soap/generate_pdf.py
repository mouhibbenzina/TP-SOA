# -*- coding: utf-8 -*-
"""Builds a printable PDF report of the SOAP TP with the screenshots embedded."""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).parent
CAP = ROOT / "captures"
OUT = ROOT / "Rapport_TP_SOAP.pdf"

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=17, textColor=colors.HexColor("#1d4ed8"), spaceBefore=16, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12.5, textColor=colors.HexColor("#1e3a8a"), spaceBefore=11, spaceAfter=5)
BODY = ParagraphStyle("BODY", parent=styles["BodyText"], fontSize=9.5, leading=13.5, spaceAfter=7)
TITLE = ParagraphStyle("TITLE", parent=styles["Title"], fontSize=22, textColor=colors.HexColor("#1d4ed8"), spaceAfter=4)
SUB = ParagraphStyle("SUB", parent=BODY, alignment=TA_CENTER, textColor=colors.HexColor("#64748b"), spaceAfter=16)
CODE = ParagraphStyle("CODE", parent=styles["Code"], fontSize=7.2, leading=9.2, backColor=colors.HexColor("#111827"), textColor=colors.HexColor("#d1fae5"), borderPadding=6, leftIndent=2, spaceAfter=9)

story = []
p = lambda txt: story.append(Paragraph(txt, BODY))
h1 = lambda txt: story.append(Paragraph(txt, H1))
h2 = lambda txt: story.append(Paragraph(txt, H2))
code = lambda txt: story.append(Preformatted(txt, CODE))


def table(data, widths=None):
    data = data[1:]  # no header row
    t = Table(data, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    story.append(t)
    story.append(Spacer(1, 9))


def image(name, max_w=16.5 * cm):
    path = CAP / name
    with Image.open(path) as im:
        w, h = im.size
    scale = min(max_w / w, 21 * cm / h, 1.0)
    story.append(RLImage(str(path), width=w * scale, height=h * scale))
    story.append(Spacer(1, 10))


code("""mkdir soap-country-client
cd soap-country-client
npm init -y
npm install soap express
node client.js""")
p("Le client est instancié à partir du WSDL avec <b>soap.createClientAsync(wsdlUrl)</b>. Chaque opération est ensuite appelée avec sa méthode <b>NomOperationAsync()</b> :")
code("""const soap = require("soap");
const wsdlUrl = "http://webservices.oorsprong.org/websamples.countryinfo/CountryInfoService.wso?WSDL";

async function main() {
  const client = await soap.createClientAsync(wsdlUrl);
  console.log(client.describe());                                    // opérations disponibles
  const [continents]  = await client.ListOfContinentsByNameAsync({});
  const [isoCode]     = await client.CountryISOCodeAsync({ sCountryName: "Tunisia" });
  const [capital]     = await client.CapitalCityAsync({ sCountryISOCode: "TN" });
  const [currency]    = await client.CountryCurrencyAsync({ sCountryISOCode: "TN" });
  const [countryInfo] = await client.FullCountryInfoAsync({ sCountryISOCode: "TN" });
}
main();""")

p("La connexion au WSDL réussit et les 21 opérations des ports <b>CountryInfoServiceSoap</b> et <b>CountryInfoServiceSoap12</b> sont découvertes. Les cinq appels aboutissent.")
image("04_terminal_sorties.jpeg")
table([
    ["Appel SOAP", "Résultat obtenu"],
    ["ListOfContinentsByName", "6 continents"],
    ["CountryISOCode(\"Tunisia\")", "TN"],
    ["CapitalCity(\"TN\")", "Tunis"],
    ["CountryCurrency(\"TN\")", "TND — Dinars"],
    ["FullCountryInfo(\"TN\")", "Tunisia, Tunis, +216, AF, TND, Arabic (ara)"],
], [5.2 * cm, 11.3 * cm])

story.append(PageBreak())
p("Le dossier <b>public/</b> contient index.html, style.css et script.js. Le formulaire envoie le code ISO au serveur avec <b>POST /soap</b> (corps text/plain). Le serveur construit l’enveloppe SOAP FullCountryInfo, appelle le service distant avec fetch et renvoie le XML au navigateur, qui le parse avec DOMParser et affiche une carte (drapeau, détails, langues).")
code("""const soapRequest = `<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
  xmlns:web="http://www.oorsprong.org/websamples.countryinfo">
  <soap:Body>
    <web:FullCountryInfo>
      <web:sCountryISOCode>${countryCode}</web:sCountryISOCode>
    </web:FullCountryInfo>
  </soap:Body>
</soap:Envelope>`;

const response = await fetch(SOAP_URL, {
  method: "POST",
  headers: { "Content-Type": "text/xml; charset=utf-8" },
  body: soapRequest
});
res.type("text/xml").send(await response.text());""")
p("Serveur lancé avec <b>node server.js</b>, interface ouverte sur <b>http://localhost:3000</b>.")

image("01_interface_initiale.jpeg", max_w=15 * cm)
image("02_resultat_tunisie.jpeg", max_w=15 * cm)
image("03_resultat_france.jpeg", max_w=15 * cm)
code("""<m:FullCountryInfoResult>
  <m:sISOCode>TN</m:sISOCode>
  <m:sName>Tunisia</m:sName>
  <m:sCapitalCity>Tunis</m:sCapitalCity>
  <m:sPhoneCode>216</m:sPhoneCode>
  <m:sContinentCode>AF</m:sContinentCode>
  <m:sCurrencyISOCode>TND</m:sCurrencyISOCode>
  <m:sCountryFlag>http://www.oorsprong.org/WebSamples.CountryInfo/Flags/Tunisia.jpg</m:sCountryFlag>
  <m:Languages><m:tLanguage>
    <m:sISOCode>ara</m:sISOCode><m:sName>Arabic</m:sName>
  </m:tLanguage></m:Languages>
</m:FullCountryInfoResult>""")
p("La validation <b>/^[A-Z]{2}$/</b> est appliquée côté navigateur et côté serveur ; un code invalide donne <b>400 Invalid country code</b>.")

p("Le TP est réalisé intégralement : le client SOAP découvre le WSDL et appelle cinq opérations avec succès ; l’application Express sert une interface web qui interroge le service distant et affiche les informations du pays. Les tests TN et FR confirment le fonctionnement de bout en bout (HTTP 200 sur chaque appel SOAP).")

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=2.2 * cm, rightMargin=2.2 * cm,
    topMargin=2 * cm, bottomMargin=2 * cm,
    title="Rapport TP SOAP — Country Information Service",
    author="TP SOAP Node.js",
)
doc.build(story)
print("PDF written:", OUT, OUT.stat().st_size, "bytes")
