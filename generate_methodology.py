"""
Génération du document méthodologique — Banking Newsletter Agent
Ares & Co — GENESIS

Produit un document Word (.docx) décrivant la méthodologie complète
de production de la newsletter bancaire mensuelle :
pipeline, sources, analyse IA, curation, rédaction, audit trail.
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml
import datetime

# ── Ares & Co brand colors ──────────────────────────────────────────
NAVY_PRIMARY = RGBColor(0x05, 0x1E, 0x3B)
NAVY_SECONDARY = RGBColor(0x05, 0x1E, 0x5B)
ACCENT_BLUE = RGBColor(0x57, 0xAE, 0xE0)
TEXT_COLOR = RGBColor(0x2D, 0x37, 0x48)
GRAY = RGBColor(0x71, 0x80, 0x96)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x05, 0x96, 0x69)
ORANGE = RGBColor(0xEA, 0x58, 0x0C)
RED = RGBColor(0xDC, 0x26, 0x26)
LIGHT_BG = "F0F4F8"

# ── Document setup ──────────────────────────────────────────────────
doc = Document()

for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(10)
style.font.color.rgb = TEXT_COLOR
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.15

h1 = doc.styles['Heading 1']
h1.font.name = 'Arial'
h1.font.size = Pt(16)
h1.font.color.rgb = NAVY_PRIMARY
h1.font.bold = True
h1.paragraph_format.space_before = Pt(24)
h1.paragraph_format.space_after = Pt(10)

h2 = doc.styles['Heading 2']
h2.font.name = 'Arial'
h2.font.size = Pt(13)
h2.font.color.rgb = NAVY_SECONDARY
h2.font.bold = True
h2.paragraph_format.space_before = Pt(18)
h2.paragraph_format.space_after = Pt(6)

h3 = doc.styles['Heading 3']
h3.font.name = 'Arial'
h3.font.size = Pt(11)
h3.font.color.rgb = NAVY_SECONDARY
h3.font.bold = True
h3.paragraph_format.space_before = Pt(12)
h3.paragraph_format.space_after = Pt(4)


# ── Helper functions ────────────────────────────────────────────────

def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_text(cell, text, bold=False, color=TEXT_COLOR, size=Pt(9), align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align:
        p.alignment = align
    run = p.add_run(text)
    run.font.name = 'Arial'
    run.font.size = size
    run.font.bold = bold
    run.font.color.rgb = color


def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        set_cell_shading(table.rows[0].cells[i], "051E3B")
        set_cell_text(table.rows[0].cells[i], h, bold=True, color=WHITE)
    for r, row_data in enumerate(rows):
        for c, val in enumerate(row_data):
            if r % 2 == 1:
                set_cell_shading(table.rows[r + 1].cells[c], LIGHT_BG)
            set_cell_text(table.rows[r + 1].cells[c], str(val))
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph()


def add_body(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Arial'
    run.font.size = Pt(10)
    run.font.color.rgb = TEXT_COLOR
    return p


def add_bold_body(label, text):
    p = doc.add_paragraph()
    run_b = p.add_run(label)
    run_b.font.name = 'Arial'
    run_b.font.size = Pt(10)
    run_b.font.bold = True
    run_b.font.color.rgb = NAVY_PRIMARY
    run_t = p.add_run(text)
    run_t.font.name = 'Arial'
    run_t.font.size = Pt(10)
    run_t.font.color.rgb = TEXT_COLOR
    return p


def add_bullet(text, level=0, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0 + level * 0.8)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        run_b = p.add_run(f"{bold_prefix} ")
        run_b.font.name = 'Arial'
        run_b.font.size = Pt(10)
        run_b.font.bold = True
        run_b.font.color.rgb = NAVY_SECONDARY
    marker = "•" if level == 0 else "–"
    run = p.add_run(f"{marker} {text}")
    run.font.name = 'Arial'
    run.font.size = Pt(10)
    run.font.color.rgb = TEXT_COLOR
    return p


def add_highlight_box(text, bg_color="E8F5E9", text_color=GREEN, icon=""):
    table = doc.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, bg_color)
    cell.text = ""
    p = cell.paragraphs[0]
    prefix = f"{icon} " if icon else ""
    run = p.add_run(f"{prefix}{text}")
    run.font.name = 'Arial'
    run.font.size = Pt(9)
    run.font.color.rgb = text_color
    doc.add_paragraph()


def add_kpi_box(label, value, context=""):
    table = doc.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, "051E3B")
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"{value}\n")
    run.font.name = 'Arial'
    run.font.size = Pt(18)
    run.font.bold = True
    run.font.color.rgb = ACCENT_BLUE
    run = p.add_run(f"{label}")
    run.font.name = 'Arial'
    run.font.size = Pt(10)
    run.font.color.rgb = WHITE
    if context:
        run = p.add_run(f"\n{context}")
        run.font.name = 'Arial'
        run.font.size = Pt(8)
        run.font.color.rgb = GRAY
    doc.add_paragraph()


def add_separator():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("─" * 72)
    run.font.size = Pt(6)
    run.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)


# ════════════════════════════════════════════════════════════════════
# PAGE DE COUVERTURE
# ════════════════════════════════════════════════════════════════════

for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("ARES & CO")
run.font.name = 'Arial'
run.font.size = Pt(14)
run.font.bold = True
run.font.color.rgb = ACCENT_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Cabinet de conseil de Direction Générale")
run.font.name = 'Arial'
run.font.size = Pt(10)
run.font.color.rgb = GRAY

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("MÉTHODOLOGIE DE PRODUCTION")
run.font.name = 'Arial'
run.font.size = Pt(24)
run.font.bold = True
run.font.color.rgb = NAVY_PRIMARY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Newsletter Bancaire Mensuelle")
run.font.name = 'Arial'
run.font.size = Pt(18)
run.font.color.rgb = NAVY_SECONDARY

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Banking Newsletter Agent — GENESIS")
run.font.name = 'Arial'
run.font.size = Pt(12)
run.font.color.rgb = ACCENT_BLUE

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Document de référence méthodologique")
run.font.name = 'Arial'
run.font.size = Pt(10)
run.font.color.rgb = GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
today = datetime.date.today()
run = p.add_run(f"Version 1.0 — {today.strftime('%B %Y').capitalize()}")
run.font.name = 'Arial'
run.font.size = Pt(10)
run.font.color.rgb = GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("CONFIDENTIEL")
run.font.name = 'Arial'
run.font.size = Pt(10)
run.font.bold = True
run.font.color.rgb = RED

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SOMMAIRE
# ════════════════════════════════════════════════════════════════════

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("SOMMAIRE")
run.font.name = 'Arial'
run.font.size = Pt(16)
run.font.bold = True
run.font.color.rgb = NAVY_PRIMARY

doc.add_paragraph()

toc_items = [
    ("1.", "Vue d'ensemble et positionnement", "3"),
    ("2.", "Architecture éditoriale V3", "5"),
    ("3.", "Sources et collecte", "8"),
    ("4.", "Analyse IA (Claude)", "11"),
    ("5.", "Curation et sélection", "14"),
    ("6.", "Rédaction et mise en forme", "17"),
    ("7.", "Contrôle qualité et audit trail", "20"),
    ("8.", "Annexes", "22"),
]

for num, title, page in toc_items:
    p = doc.add_paragraph()
    run = p.add_run(f"{num}  ")
    run.font.name = 'Arial'
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = ACCENT_BLUE
    run = p.add_run(title)
    run.font.name = 'Arial'
    run.font.size = Pt(12)
    run.font.color.rgb = NAVY_PRIMARY

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 1 — VUE D'ENSEMBLE ET POSITIONNEMENT
# ════════════════════════════════════════════════════════════════════

doc.add_heading("1. Vue d'ensemble et positionnement", level=1)

doc.add_heading("1.1 Objectif de la newsletter", level=2)

add_body(
    "La newsletter bancaire mensuelle Ares & Co est un outil de veille stratégique "
    "destiné aux dirigeants du secteur financier français (CEO, CFO, CRO, membres de COMEX). "
    "Elle synthétise, analyse et hiérarchise l'actualité bancaire du mois pour en extraire "
    "les implications stratégiques concrètes."
)

add_body(
    "Ce document ne se positionne pas comme une revue de presse. C'est un instrument de "
    "positionnement intellectuel : chaque édition porte une thèse, défendue dans l'éditorial, "
    "documentée par les articles sélectionnés, et enrichie par la perspective du cabinet."
)

doc.add_heading("1.2 Audience cible", level=2)

add_table(
    ["Profil", "Besoin principal", "Usage attendu"],
    [
        ["DG / CEO", "Vision macro, tendances structurantes", "Préparation COMEX, échanges stratégiques"],
        ["CFO / DAF", "Impact financier, réglementaire, ALM", "Arbitrages budgétaires, anticipation"],
        ["CRO / DRC", "Risques émergents, supervision", "Mise à jour cadre de risques"],
        ["DGA / COO", "Performance opérationnelle, innovation", "Transformation, benchmark pairs"],
        ["DG Filiale", "Positionnement concurrentiel", "Stratégie locale vs. groupe"],
    ],
    col_widths=[3.5, 5.5, 5.5],
)

doc.add_heading("1.3 Pipeline de production — Vue synthétique", level=2)

add_body(
    "La production repose sur un pipeline automatisé en 4 étapes séquentielles, "
    "chacune pilotée par un module Python dédié :"
)

add_table(
    ["Étape", "Module", "Input", "Output", "Durée estimée"],
    [
        ["1. Collecte", "collector.py", "13 flux RSS + 2 sources web", "~80-120 articles bruts", "2-5 min"],
        ["2. Analyse IA", "analyzer.py", "Articles bruts", "Articles enrichis (score, catégorie, résumé)", "10-15 min"],
        ["3. Curation", "curator.py", "Articles enrichis", "12-20 articles dans 4 blocs", "< 1 min"],
        ["4. Rédaction", "writer.py", "Blocs curatés", "Newsletter HTML + Markdown + audit Excel", "1-2 min"],
    ],
    col_widths=[2.5, 2.5, 4, 4, 2.5],
)

add_highlight_box(
    "Temps total de production : 15-20 minutes par newsletter. "
    "Coût API Claude : ~0,50-1,00 $ par édition.",
    bg_color="E3F2FD",
    text_color=ACCENT_BLUE,
)

doc.add_heading("1.4 Principes fondateurs", level=2)

principles = [
    ("Voix Senior Partner", "Chaque mot est écrit comme si un Partner à 25 ans d'expérience s'adressait à un DG de banque. Pas de ton journalistique, pas de résumé passif."),
    ("Thèse éditoriale", "Chaque numéro porte UNE conviction contestable, pas un panorama neutre. L'éditorial défend une position."),
    ("Chiffres obligatoires", "Chaque résumé d'article contient au minimum un chiffre concret (montant, ratio, date). Zéro résumé vague."),
    ("Traçabilité complète", "Chaque décision (sélection, rejet, scoring) est documentée dans l'audit trail Excel pour gouvernance."),
    ("French-first", "Intégralité du contenu en français. Seuls les noms propres d'institutions conservent leur appellation officielle."),
]

for label, desc in principles:
    add_bold_body(f"{label} — ", desc)

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 2 — ARCHITECTURE ÉDITORIALE V3
# ════════════════════════════════════════════════════════════════════

doc.add_heading("2. Architecture éditoriale V3", level=1)

doc.add_heading("2.1 Structure de la newsletter", level=2)

add_body(
    "La newsletter V3 suit une architecture en 7 composants, conçue pour une lecture "
    "de 8-12 minutes par un dirigeant occupé. L'ordre n'est pas arbitraire : il guide le "
    "lecteur du macro (thèse) au micro (détails réglementaires)."
)

add_table(
    ["#", "Composant", "Contenu", "Volume"],
    [
        ["1", "Hashtags", "5-6 marqueurs thématiques du mois", "~30 mots"],
        ["2", "Sommaire", "Table des matières avec compteurs par bloc", "~50 mots"],
        ["3", "Éditorial", "Prise de position en 4 parties (accroche, constat, analyse, conviction)", "250-300 mots"],
        ["4", "Chiffre du mois", "Un KPI percutant avec contexte", "~40 mots"],
        ["5", "4 Blocs éditoriaux", "Articles sélectionnés et enrichis (12-20 items)", "2 000-2 500 mots"],
        ["6", "Terrain Ares & Co", "Mini cas anonymisé (optionnel)", "~100 mots"],
        ["7", "CTA", "Appel à l'action (prise de RDV)", "~20 mots"],
    ],
    col_widths=[1, 3, 6, 3],
)

add_bold_body("Volume total cible : ", "2 500 à 3 500 mots par newsletter.")

doc.add_heading("2.2 Les 4 blocs éditoriaux", level=2)

add_body(
    "Le coeur de la newsletter est organisé en 4 blocs thématiques. Chaque bloc a un rôle "
    "éditorial distinct, une profondeur de rédaction propre et des critères d'éligibilité définis."
)

add_table(
    ["Bloc", "Nom", "Rôle éditorial", "Profondeur", "Items"],
    [
        ["1", "L'essentiel",
         "Documente la thèse de l'éditorial avec des faits concrets. "
         "Sélection au service d'une conviction, pas un top news.",
         "Élevée\n4-6 phrases\n80-120 mots/item", "2-4"],
        ["2", "Stratégies & marchés",
         "Jeu d'acteurs : M&A, résultats structurants, plans de transformation, "
         "mouvements stratégiques majeurs.",
         "Moyenne\n3-4 phrases\n60-80 mots/item", "3-6"],
        ["3", "Nouveaux modèles",
         "Prospectif : fintech, BaaS, embedded finance, IA, "
         "innovations à impact démontré.",
         "Moyenne\n3-4 phrases\n60-80 mots/item", "3-5"],
        ["4", "Régulation & supervision",
         "Évolutions réglementaires traduites en implications opérationnelles "
         "concrètes. Pas de copie de communiqué.",
         "Concise\n2-3 phrases\n40-60 mots/item", "3-5"],
    ],
    col_widths=[1, 3, 5, 3, 1.5],
)

doc.add_heading("2.3 Conventions rédactionnelles par bloc", level=2)

add_bold_body("Bloc 1 — L'essentiel : ", "Chaque item se termine par '-> À retenir : [implication clé]' en gras. "
    "C'est la ligne que le DG retient et cite en COMEX.")

add_bold_body("Bloc 2 — Stratégies & marchés : ", "Chaque item répond à : 'En quoi ce mouvement "
    "redessine-t-il les équilibres compétitifs ?'")

add_bold_body("Bloc 3 — Nouveaux modèles : ", "Optionnellement, '-> Notre lecture : [conviction Ares & Co]' "
    "en italique. Réservé aux sujets où le cabinet a une position différenciante.")

add_bold_body("Bloc 4 — Régulation & supervision : ", "Chaque item répond à : 'Qu'est-ce qu'un DAF/DRC "
    "doit faire concrètement à cause de ça ?'")

doc.add_heading("2.4 Territoires éditoriaux", level=2)

add_body(
    "Chaque mois, la newsletter se concentre sur UN territoire parmi 6, en rotation semestrielle. "
    "Le territoire détermine le filtre thématique de la curation et l'angle de l'éditorial."
)

add_table(
    ["Mois", "Territoire", "Périmètre", "Couleur"],
    [
        ["Janvier / Juillet", "Croissance & Distribution", "Omnicanal, bancassurance, partenariats, PNB", "Bleu #2563eb"],
        ["Février / Août", "Expérience Client", "Parcours client, NPS, offres, tarification", "Vert #059669"],
        ["Mars / Septembre", "Performance Opérationnelle", "Coûts, automatisation, coefficient d'exploitation", "Rouge #dc2626"],
        ["Avril / Octobre", "Transition Démographique", "Silver économie, transmission, succession, 800 Mds EUR", "Violet #7c3aed"],
        ["Mai / Novembre", "Épargne Retraite", "PER, assurance vie, gestion pilotée, fonds euros", "Orange #ea580c"],
        ["Juin / Décembre", "Risk & Finance", "ALM, solvabilité, Bâle, ROE/ROTE, stress tests", "Gris #475569"],
    ],
    col_widths=[3, 3.5, 5, 3],
)

doc.add_heading("2.5 L'éditorial — Structure obligatoire", level=2)

add_body(
    "L'éditorial est la voix du cabinet. Ce n'est PAS un résumé de l'actualité — c'est une "
    "PRISE DE POSITION sur UN dilemme stratégique que vit le décideur FS en ce moment. "
    "Il suit une structure en 4 parties obligatoires :"
)

editorial_parts = [
    ("Partie 1 — L'accroche", "1-2 phrases, ~30 mots",
     "Formuler le point de tension comme une affirmation provocante. Nommer le problème sans détour. "
     "Créer une friction immédiate ('c'est exactement ce que je vis'). Ne pas annoncer la conclusion."),
    ("Partie 2 — Le constat ancré", "2-3 phrases, ~60 mots",
     "Un fait, un chiffre, un signal concret qui prouve que la tension est réelle. "
     "Un SEUL chiffre — le plus percutant. Sourcé. Ancré dans le contexte français ou européen."),
    ("Partie 3 — L'analyse", "4-6 phrases, ~120 mots",
     "2 à 3 dynamiques structurantes, pas une liste exhaustive. Connexions non évidentes "
     "(FR vs EU vs US, court terme vs long terme). Ton assertif, pas de 'il semblerait que'."),
    ("Partie 4 — La conviction", "1-2 phrases, ~40 mots",
     "Commence par 'Notre conviction :' en gras. Une SEULE thèse contestable. "
     "Ne pas se terminer par une question — trancher. Signature : — [Partner], Partner, Ares & Co."),
]

for title, volume, desc in editorial_parts:
    add_bold_body(f"{title} ({volume}) — ", desc)

add_highlight_box(
    "Exemples d'accroches (niveau attendu) :\n"
    "- 'Vos clients épargnent de plus en plus hors de chez vous — et ce n'est pas qu'une question de taux.'\n"
    "- 'Votre plan IA 2025 ressemble probablement à celui de vos concurrents. C'est un problème.'\n"
    "- 'Le modèle de bancassurance généraliste n'est pas en déclin. Il est en fin de vie.'",
    bg_color="FFF8E1",
    text_color=RGBColor(0x8D, 0x6E, 0x00),
)

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 3 — SOURCES ET COLLECTE
# ════════════════════════════════════════════════════════════════════

doc.add_heading("3. Sources et collecte", level=1)

doc.add_heading("3.1 Panorama des sources", level=2)

add_body(
    "Le module collector.py agrège les articles depuis 3 types de sources, couvrant "
    "l'écosystème complet de la veille bancaire : régulateurs institutionnels, presse spécialisée "
    "française et internationale, et acteurs fintech."
)

add_table(
    ["Type", "Source", "Méthode", "Catégorie", "Priorité"],
    [
        ["Régulateur", "BCE — Communiqués de presse", "RSS direct", "regulateur", "1"],
        ["Régulateur", "EBA — Press Releases", "RSS direct", "regulateur", "1"],
        ["Régulateur", "AMF — Actualités", "RSS direct", "regulateur", "1"],
        ["Régulateur", "ACPR — Actualités", "Web scraping", "regulateur", "1"],
        ["Régulateur", "Banque de France — Publications", "Web scraping", "regulateur", "1"],
        ["Presse FR", "Les Échos — Banque", "Google News RSS", "french_banks", "1"],
        ["Presse FR", "L'Agefi — Finance", "Google News RSS", "french_banks", "1"],
        ["Presse FR", "La Tribune — Banque", "Google News RSS", "french_banks", "2"],
        ["Presse FR", "Option Finance", "Google News RSS", "french_banks", "2"],
        ["Presse FR", "Revue Banque", "Google News RSS", "french_banks", "1"],
        ["Presse INT", "Financial Times — Banking", "Google News RSS", "market", "1"],
        ["Presse INT", "Wall Street Journal — Finance", "Google News RSS", "market", "1"],
        ["Innovation", "Finextra", "RSS direct", "innovation", "1"],
        ["Innovation", "Mind Fintech", "RSS direct", "fintech", "1"],
        ["Innovation", "C'est pas mon idée", "RSS direct", "innovation", "2"],
    ],
    col_widths=[2.5, 5, 2.5, 2.5, 1.5],
)

doc.add_heading("3.2 Stratégie de contournement des paywalls", level=2)

add_body(
    "Les médias premium français (Les Échos, L'Agefi, La Tribune, Option Finance) sont protégés "
    "par des paywalls. Le collecteur utilise Google News RSS comme proxy : les flux "
    "'site:lesechos.fr+banque+OR+finance' via news.google.com renvoient les titres, extraits et "
    "URLs des articles récents sans nécessiter d'abonnement."
)

add_body(
    "Cette stratégie permet de capter les signaux clés (titre, date, source, extrait) même "
    "si le contenu intégral n'est pas accessible. L'analyse IA travaille alors sur le titre "
    "et l'extrait disponible."
)

doc.add_heading("3.3 Processus de collecte", level=2)

steps = [
    ("Parsing RSS", "feedparser extrait titre, URL, date, contenu, résumé de chaque entrée RSS."),
    ("Scraping web", "BeautifulSoup extrait les articles des pages ACPR et Banque de France via sélecteurs CSS."),
    ("Validation temporelle", "DateValidator filtre les articles hors fenêtre (défaut : 30 derniers jours)."),
    ("Normalisation", "Chaque article reçoit un ID unique (hash MD5 de l'URL), un nettoyage HTML, et 8 champs normalisés."),
    ("Déduplication", "Les doublons sont éliminés par comparaison d'ID (URL normalisée)."),
]

for i, (step, desc) in enumerate(steps, 1):
    add_bold_body(f"Étape {i} — {step} : ", desc)

doc.add_heading("3.4 Structure d'un article collecté", level=2)

add_table(
    ["Champ", "Type", "Description", "Exemple"],
    [
        ["id", "str", "Hash MD5 de l'URL (unicité)", "a3f8c2..."],
        ["title", "str", "Titre original de l'article", "ECB holds rates at 2.00%"],
        ["url", "str", "URL source", "https://ecb.europa.eu/..."],
        ["source", "str", "Nom de la source", "BCE — Communiqués"],
        ["category", "str", "Catégorie pré-assignée", "regulateur"],
        ["published_date", "str", "Date de publication", "2026-03-15"],
        ["content", "str", "Contenu ou extrait HTML nettoyé", "The Governing Council..."],
        ["summary", "str", "Résumé RSS si disponible", "ECB maintains key rates..."],
        ["priority", "int", "Priorité source (1-3)", "1"],
    ],
    col_widths=[2.5, 1.5, 5, 5],
)

doc.add_heading("3.5 Mots-clés de scoring", level=2)

add_body("Deux niveaux de mots-clés alimentent le scoring initial des articles :")

add_bold_body("Haute priorité : ", "réglementation, Bâle, BCE, ECB, EBA, ACPR, AMF, taux directeur, "
    "BNP, Société Générale, Crédit Agricole, BPCE, fintech, DORA, MiCA, ESG, AML, M&A, fusion, acquisition")

add_bold_body("Priorité moyenne : ", "paiement, crédit, innovation, transformation, digital, IA, AI, "
    "blockchain, crypto, néobanque")

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 4 — ANALYSE IA (CLAUDE)
# ════════════════════════════════════════════════════════════════════

doc.add_heading("4. Analyse IA (Claude)", level=1)

doc.add_heading("4.1 Modèle et persona", level=2)

add_bold_body("Modèle : ", "Claude Sonnet 4 (claude-sonnet-4-20250514)")
add_bold_body("Persona : ", "Senior Partner de conseil en stratégie, 25 ans d'expérience secteur bancaire. "
    "Équivalent McKinsey / BCG / Oliver Wyman.")

add_body(
    "La persona n'est pas un gadget stylistique. Elle encode des contraintes cognitives précises : "
    "structurer en 'situation -> implications -> perspectives', répondre au 'so what?', "
    "relier les événements aux tendances de fond, faire des parallèles FR/EU/US, "
    "anticiper les effets de second ordre."
)

doc.add_heading("4.2 Dimensions d'analyse", level=2)

add_body(
    "Chaque article est analysé par Claude selon 8 dimensions. L'analyse est effectuée en batch "
    "(3-5 articles par appel API) pour optimiser les coûts et la latence."
)

add_table(
    ["Dimension", "Type", "Description"],
    [
        ["Score de pertinence", "0-10", "Importance stratégique pour un CEO/CFO de banque française"],
        ["Résumé", "Texte (2-3 phrases)", "Essence stratégique avec minimum 1 chiffre concret obligatoire"],
        ["Catégorie", "Enum (8 valeurs)", "regulation, monetary_policy, french_banks, innovation, ma, market, regulateur, fintech"],
        ["Key facts", "Liste", "Éléments actionnables pour un dirigeant"],
        ["Entités", "Liste", "Banques, régulateurs, personnes mentionnés"],
        ["Sentiment", "positive/negative/neutral", "Impact sectoriel, pas tonalité journalistique"],
        ["Priorité newsletter", "1-5", "Criticité pour publication"],
        ["Titre français (title_fr)", "Texte", "Traduction française forcée de tout titre non-FR"],
    ],
    col_widths=[3.5, 3, 7.5],
)

doc.add_heading("4.3 Optimisations de l'analyse", level=2)

add_bold_body("Batch processing : ", "Les articles sont analysés par lots de 3 à 5, réduisant le nombre "
    "d'appels API de ~80 à ~20 par newsletter. Gain de temps : ~60%.")

add_bold_body("Échantillonnage temporel : ", "Les articles sont distribués uniformément sur le mois "
    "avant sélection pour l'analyse, évitant le biais de récence (sur-représentation des derniers jours).")

add_bold_body("Gestion des erreurs : ", "En cas de rate-limiting API, pause de 30 secondes puis fallback "
    "vers analyse individuelle article par article. Mécanisme de retry avec Tenacity (1-3 tentatives).")

add_bold_body("Traduction forcée : ", "Tout article en anglais reçoit un titre traduit en français (title_fr) "
    "pour garantir l'homogénéité linguistique de la newsletter.")

doc.add_heading("4.4 Règles de qualité des résumés", level=2)

add_body("Chaque résumé d'article doit respecter des critères stricts :")

add_bullet("Minimum 1 chiffre concret (montant en EUR/Md EUR, %, ratio, effectif, date)")
add_bullet("2-3 phrases : fait principal, contexte, implication stratégique")
add_bullet("La dernière phrase répond à : 'Qu'est-ce que ça change pour un DG/CFO/CRO de banque française ?'")
add_bullet("Si l'article source ne contient pas de chiffre : contextualiser avec un chiffre de cadrage sectoriel")
add_bullet("Ne JAMAIS inventer un chiffre — utiliser 'estimé à', 'de l'ordre de' si approximatif")

add_highlight_box(
    "Exemple de résumé conforme :\n"
    "'La BCE maintient ses taux directeurs inchangés à 2,00%, confirmant sa posture attentiste "
    "face à une inflation sous-jacente à 2,7%. Pour les banques françaises, cette stabilité prolonge "
    "la compression des marges sur les dépôts à vue — un manque à gagner estimé à 2-3 bps de marge "
    "nette d'intérêt.'",
    bg_color="E3F2FD",
    text_color=ACCENT_BLUE,
)

add_highlight_box(
    "Exemple de résumé rejeté :\n"
    "'La BCE a décidé de maintenir ses taux. Cette décision était attendue par les marchés. "
    "Les taux restent donc au même niveau qu'avant.'\n"
    "-> Rejet : aucun chiffre, aucune implication concrète.",
    bg_color="FFEBEE",
    text_color=RED,
)

doc.add_heading("4.5 Expertise de la persona", level=2)

add_body("Les domaines d'expertise encodés dans la persona couvrent :")

expertise_items = [
    "Stratégie bancaire et modèles d'affaires (retail, corporate, investment banking)",
    "Transformations digitales et technologiques des banques",
    "Réglementation prudentielle (Bâle III/IV, DORA, MiCA, DSP2/3)",
    "Politique monétaire et ses impacts sur le secteur",
    "M&A bancaire et restructurations",
    "Fintech et disruption du secteur",
    "Gestion des risques et conformité",
]

for item in expertise_items:
    add_bullet(item)

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 5 — CURATION ET SÉLECTION
# ════════════════════════════════════════════════════════════════════

doc.add_heading("5. Curation et sélection", level=1)

doc.add_heading("5.1 Pipeline de curation", level=2)

add_body(
    "Le module curator.py applique 7 filtres séquentiels pour transformer ~80 articles analysés "
    "en 12-20 articles sélectionnés et distribués dans les 4 blocs éditoriaux. "
    "Chaque filtre élimine des articles et documente la raison du rejet dans l'audit trail."
)

add_table(
    ["Ordre", "Filtre", "Description", "Critère de rejet"],
    [
        ["1", "Qualité", "Élimine les résumés trop vagues ou courts", "Résumé < 50 caractères ou trop générique"],
        ["2", "Date", "Vérifie la fraîcheur dans la fenêtre", "Article hors de la période de collecte"],
        ["3", "Thème (optionnel)", "Booste les articles du territoire mensuel", "Pas d'élimination, bonus de score"],
        ["4", "Ranking", "Classe par score composite", "Score total sous le seuil de sélection"],
        ["5", "Déduplication", "Supprime les doublons sémantiques", "Similarité titre/résumé/entités trop élevée"],
        ["6", "Cap par source", "Limite la concentration", "> 3 articles de la même source"],
        ["7", "Distribution blocs", "Assigne aux 4 blocs par catégorie", "Bloc plein (quota atteint)"],
    ],
    col_widths=[1.2, 3, 4.5, 4.5],
)

doc.add_heading("5.2 Algorithme de scoring", level=2)

add_body("Le score final de chaque article combine 4 composantes :")

add_table(
    ["Composante", "Plage", "Description"],
    [
        ["Score de pertinence IA", "0-10", "Attribué par Claude lors de l'analyse"],
        ["Bonus source", "0-2", "Sources de priorité 1 : +2 ; priorité 2 : +1"],
        ["Bonus priorité newsletter", "0-2", "Priorité 1-2 : +2 ; priorité 3 : +1"],
        ["Bonus récence", "0-1", "Articles des 7 derniers jours : +1"],
        ["Bonus thème (si actif)", "0-5", "Overlap mots-clés avec le territoire mensuel"],
    ],
    col_widths=[4, 2, 8],
)

add_bold_body("Score maximum théorique : ", "20 (10 + 2 + 2 + 1 + 5)")
add_bold_body("Seuil de sélection typique : ", "Les articles sont classés par score décroissant, "
    "les meilleurs remplissent les blocs selon leurs quotas.")

doc.add_heading("5.3 Déduplication triple couche", level=2)

add_body(
    "La déduplication est un enjeu majeur : un même événement (ex. décision BCE) peut apparaître "
    "dans 5+ sources différentes. Le curator applique 3 niveaux :"
)

add_bullet("Titre : comparaison normalisée des titres originaux", bold_prefix="Couche 1 —")
add_bullet("Titre traduit : comparaison des title_fr (détecte les doublons FR/EN)", bold_prefix="Couche 2 —")
add_bullet("Résumé + entités : similarité sémantique sur le résumé et les entités extraites", bold_prefix="Couche 3 —")

doc.add_heading("5.4 Mapping catégorie -> bloc", level=2)

add_table(
    ["Catégorie d'article", "Bloc de destination"],
    [
        ["regulation, monetary_policy, regulateur", "Bloc 4 — Régulation & supervision"],
        ["innovation, fintech", "Bloc 3 — Nouveaux modèles"],
        ["ma, market", "Bloc 2 — Stratégies & marchés"],
        ["french_banks", "Bloc 2 (par défaut) ou Bloc 1 si haute pertinence thème"],
        ["Articles score >= 8 + thème", "Bloc 1 — L'essentiel (prioritaire)"],
    ],
    col_widths=[6, 8],
)

doc.add_heading("5.5 Diversité et équilibre", level=2)

add_body("Deux mécanismes garantissent la diversité :")

add_bold_body("Cap par source : ", "Maximum 3 articles par source dans la newsletter finale. "
    "Empêche la sur-représentation d'une source unique (ex. Financial Times).")

add_bold_body("Détection française : ", "Identification des articles centrés sur la France (source FR, "
    "entités FR, contenu FR) pour traitement préférentiel. L'audience étant française, "
    "les articles domestiques sont favorisés à score égal.")

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 6 — RÉDACTION ET MISE EN FORME
# ════════════════════════════════════════════════════════════════════

doc.add_heading("6. Rédaction et mise en forme", level=1)

doc.add_heading("6.1 Génération des composants", level=2)

add_body(
    "Le module writer.py génère séquentiellement les 7 composants de la newsletter, "
    "chacun via un appel Claude dédié avec un prompt spécialisé."
)

add_table(
    ["Composant", "Prompt utilisé", "Génération"],
    [
        ["Hashtags (5-6)", "Persona Senior Partner + contexte articles", "IA Claude"],
        ["Sommaire", "Template automatique à partir des blocs remplis", "Algorithmique"],
        ["Éditorial (250-300 mots)", "EDITORIAL_PERSONA (4 parties obligatoires)", "IA Claude"],
        ["Chiffre du mois", "Extraction du KPI le plus percutant des articles", "IA Claude"],
        ["Items Bloc 1", "BLOC_ESSENTIEL_PROMPT (80-120 mots, 'À retenir')", "IA Claude"],
        ["Items Bloc 2", "BLOC_STRATEGIES_PROMPT (60-80 mots)", "IA Claude"],
        ["Items Bloc 3", "BLOC_MODELES_PROMPT (60-80 mots, 'Notre lecture')", "IA Claude"],
        ["Items Bloc 4", "BLOC_REGULATION_PROMPT (40-60 mots)", "IA Claude"],
        ["Terrain Ares & Co", "Cas anonymisé optionnel", "IA Claude"],
        ["CTA", "Template standard", "Algorithmique"],
    ],
    col_widths=[3.5, 5.5, 2.5],
)

doc.add_heading("6.2 Formats de sortie", level=2)

add_bold_body("Markdown V3 : ", "Texte structuré avec headings (#), gras (**), liens, "
    "numérotation séquentielle des items (#1 à #20). Adapté à l'email texte et au CMS.")

add_bold_body("HTML V3 : ", "Template Jinja2 responsive (700px max, breakpoint 600px mobile). "
    "Charte graphique Ares & Co intégrée : palette navy/bleu, typographie Arial, "
    "espacement aéré, contraste WCAG AA.")

doc.add_heading("6.3 Charte graphique appliquée", level=2)

add_table(
    ["Élément", "Valeur", "Usage"],
    [
        ["Navy Primary", "#051E3B", "Headers, titres, fonds principaux"],
        ["Navy Secondary", "#051E5B", "Dégradés, variantes sombres"],
        ["Accent Blue", "#57AEE0", "Boutons, liens, éléments interactifs"],
        ["Texte principal", "#2d3748", "Corps, paragraphes"],
        ["Texte secondaire", "#718096", "Métadonnées, dates, info auxiliaire"],
        ["Fond léger", "#f7fafc", "Fonds de section"],
        ["Fond page", "#f0f4f8", "Fond général"],
        ["Bordures", "#e2e8f0", "Séparateurs, contours légers"],
    ],
    col_widths=[3.5, 2.5, 8],
)

doc.add_heading("6.4 Typographie", level=2)

add_body(
    "Une seule famille : Arial, Helvetica, sans-serif. La hiérarchie est créée uniquement "
    "par la taille et la graisse, jamais par le changement de police."
)

add_table(
    ["Niveau", "Taille", "Graisse", "Usage"],
    [
        ["H1", "28px", "700 (Bold)", "Titre de la newsletter"],
        ["H2", "20px", "600 (SemiBold)", "Noms des blocs"],
        ["H3", "16px", "600 (SemiBold)", "Titres d'articles"],
        ["Body", "14px", "400 (Regular)", "Corps des items"],
        ["Meta", "12px", "400 (Regular)", "Sources, dates"],
    ],
    col_widths=[2, 2, 3, 7],
)

doc.add_heading("6.5 Numérotation et formatage des items", level=2)

add_body("Chaque article dans la newsletter est numéroté séquentiellement de #1 à #20 maximum, "
    "avec le format suivant :")

add_bullet("Titre en gras, préfixé du numéro (#1, #2...)")
add_bullet("Corps du résumé enrichi (2-6 lignes selon le bloc)")
add_bullet("Source et date en métadonnées")
add_bullet("Lien vers l'article original")
add_bullet("'À retenir' (Bloc 1) ou 'Notre lecture' (Bloc 3) si applicable")

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 7 — CONTRÔLE QUALITÉ ET AUDIT TRAIL
# ════════════════════════════════════════════════════════════════════

doc.add_heading("7. Contrôle qualité et audit trail", level=1)

doc.add_heading("7.1 Audit trail Excel", level=2)

add_body(
    "Chaque exécution du pipeline produit un fichier Excel de traçabilité "
    "(audit_YYYY-MM-DD_HHmmss.xlsx) contenant 6 onglets. Ce fichier permet la "
    "reconstruction complète des décisions éditoriales pour revue de gouvernance."
)

add_table(
    ["Onglet", "Contenu", "Données clés"],
    [
        ["1. Summary", "KPIs globaux de l'exécution", "Nb articles collectés/analysés/sélectionnés, paramètres (mois, thème, modèle, partner)"],
        ["2. Sources", "État de santé des sources", "Statut (OK/timeout/error), nb articles par source, dernière mise à jour"],
        ["3. Analyzed Articles", "Détail de chaque article analysé", "Score, catégorie, résumé, entités, sentiment"],
        ["4. Curation", "Décisions de sélection/rejet", "Articles retenus/rejetés, bloc assigné, score final, motif de rejet"],
        ["5. Newsletter Final", "Contenu publié", "Items numérotés (#1-#20), titres, sources, blocs"],
        ["6. Quality Metrics", "Statistiques de diversité", "Distribution par catégorie, par source, couverture"],
    ],
    col_widths=[2.5, 3.5, 8],
)

doc.add_heading("7.2 Métriques de qualité", level=2)

add_body("Les métriques suivantes sont calculées et documentées à chaque exécution :")

add_table(
    ["Métrique", "Cible", "Description"],
    [
        ["Taux de sélection", "15-25%", "Ratio articles sélectionnés / articles analysés"],
        ["Diversité sources", "Min. 5 sources", "Nombre de sources distinctes dans la newsletter"],
        ["Cap source respecté", "Max 3/source", "Aucune source ne dépasse 3 articles"],
        ["Couverture catégorielle", "Min. 4 catégories", "Nombre de catégories représentées"],
        ["Remplissage blocs", "100%", "Chaque bloc atteint son quota minimum"],
        ["Chiffres dans résumés", "100%", "Chaque résumé contient min. 1 chiffre"],
        ["Volume éditorial", "250-300 mots", "Longueur de l'éditorial dans la cible"],
        ["Volume total", "2 500-3 500 mots", "Volume global de la newsletter"],
    ],
    col_widths=[3.5, 2.5, 8],
)

doc.add_heading("7.3 Diagnostic des sources", level=2)

add_body(
    "Le module check_sources.py permet de valider l'état des sources avant exécution. "
    "Il vérifie pour chaque source :"
)

add_bullet("Statut HTTP (200/403/404/timeout)")
add_bullet("Validité du flux RSS et nombre d'entrées")
add_bullet("Date de dernière publication")
add_bullet("Détection de blocage proxy")
add_bullet("Erreurs de connexion")

add_bold_body("Commande : ", "python src/check_sources.py")

doc.add_heading("7.4 Mode test", level=2)

add_body(
    "Le flag --test permet d'exécuter le pipeline complet sans appels API, "
    "avec 12 articles simulés. Utile pour :"
)

add_bullet("Validation de la structure de sortie sans coût API")
add_bullet("Tests de non-régression après modifications du code")
add_bullet("Démonstration et formation des utilisateurs")

doc.add_page_break()


# ════════════════════════════════════════════════════════════════════
# SECTION 8 — ANNEXES
# ════════════════════════════════════════════════════════════════════

doc.add_heading("8. Annexes", level=1)

doc.add_heading("8.1 Architecture technique", level=2)

add_table(
    ["Module", "Fichier", "Lignes", "Responsabilité"],
    [
        ["Orchestrateur", "agent.py", "~650", "Pipeline complet, CLI, coordination"],
        ["Collecteur", "collector.py", "~380", "RSS, scraping, normalisation, dédup"],
        ["Analyseur", "analyzer.py", "~510", "API Claude, batch, scoring, résumés"],
        ["Curateur", "curator.py", "~720", "Filtrage, ranking, dédup, distribution blocs"],
        ["Rédacteur", "writer.py", "~300+", "Markdown, HTML Jinja2, éditorial"],
        ["Persona", "persona.py", "~315", "Prompts Senior Partner, 4 blocs"],
        ["Audit", "audit_trail.py", "~150+", "Excel openpyxl, 6 onglets, styling"],
        ["Diagnostic", "check_sources.py", "~240", "Validation santé des sources"],
        ["Démo", "demo.py", "~100+", "Mode test sans API"],
    ],
    col_widths=[2.5, 3, 1.5, 7],
)

doc.add_heading("8.2 Dépendances", level=2)

add_table(
    ["Package", "Version min.", "Usage"],
    [
        ["anthropic", ">= 0.40.0", "Client API Claude"],
        ["feedparser", ">= 6.0.10", "Parsing des flux RSS"],
        ["requests", ">= 2.31.0", "Requêtes HTTP"],
        ["beautifulsoup4", ">= 4.12.0", "Parsing HTML (scraping)"],
        ["lxml", ">= 5.0.0", "Processeur XML/HTML"],
        ["jinja2", ">= 3.1.0", "Templates HTML newsletter"],
        ["openpyxl", ">= 3.1.0", "Export Excel (audit trail)"],
        ["pyyaml", ">= 6.0.0", "Parsing config YAML"],
        ["rich", ">= 13.0.0", "Console colorée"],
        ["tenacity", ">= 8.2.0", "Retry logic API"],
        ["python-docx", ">= 1.1.0", "Génération documents Word"],
        ["python-dotenv", ">= 1.0.0", "Variables d'environnement (.env)"],
        ["python-dateutil", ">= 2.8.0", "Utilitaires de dates"],
        ["markdown", ">= 3.5.0", "Rendu Markdown"],
    ],
    col_widths=[3.5, 2.5, 8],
)

doc.add_heading("8.3 Commandes CLI", level=2)

add_table(
    ["Commande", "Description"],
    [
        ["python src/agent.py", "Exécution standard (mois courant, thème auto)"],
        ["python src/agent.py --month 'Mars 2026'", "Mois spécifique"],
        ["python src/agent.py --theme operational_performance", "Territoire éditorial forcé"],
        ["python src/agent.py --format both", "Sortie HTML + Markdown"],
        ["python src/agent.py --days 14", "Fenêtre de collecte réduite à 14 jours"],
        ["python src/agent.py --max-articles 10", "Limiter le nombre d'articles analysés"],
        ["python src/agent.py --test", "Mode test sans API (données simulées)"],
        ["python src/agent.py --interactive", "Mode interactif guidé"],
        ["python src/agent.py --partner 'Jean Dupont'", "Nom du signataire de l'éditorial"],
        ["python src/agent.py --logo-url 'https://...'", "Logo personnalisé dans le HTML"],
        ["python src/check_sources.py", "Diagnostic de santé des sources"],
        ["python src/demo.py", "Démonstration avec données mock"],
    ],
    col_widths=[7, 7],
)

doc.add_heading("8.4 Catégories d'articles", level=2)

add_table(
    ["ID", "Nom", "Périmètre"],
    [
        ["regulation", "Actualités Réglementaires", "Évolutions réglementaires et décisions des superviseurs"],
        ["monetary_policy", "Politique Monétaire", "Décisions BCE, évolution des taux"],
        ["french_banks", "Banques Françaises", "Actualités des grandes banques françaises"],
        ["innovation", "Innovation & Digital", "Fintech, digital banking, nouvelles technologies"],
        ["ma", "M&A et Restructurations", "Fusions, acquisitions, réorganisations"],
        ["market", "Tendances Marché", "Évolutions du marché bancaire EU et international"],
        ["regulateur", "Régulateurs", "Publications officielles BCE, EBA, AMF, ACPR, BdF"],
        ["fintech", "Fintech", "Acteurs et innovations fintech spécifiquement"],
    ],
    col_widths=[3, 4, 7],
)

doc.add_heading("8.5 Nomenclature réglementaire", level=2)

add_table(
    ["Acronyme", "Nom complet", "Périmètre"],
    [
        ["Bâle IV / FRTB", "Fundamental Review of the Trading Book", "Capital réglementaire risque de marché"],
        ["DORA", "Digital Operational Resilience Act", "Résilience opérationnelle numérique"],
        ["MiCA", "Markets in Crypto-Assets Regulation", "Régulation des crypto-actifs"],
        ["DSP3", "Directive Services de Paiement 3", "Cadre des services de paiement"],
        ["CSRD", "Corporate Sustainability Reporting Directive", "Reporting développement durable"],
        ["AMLA", "Anti-Money Laundering Authority", "Autorité anti-blanchiment"],
        ["CRR3 / CRD6", "Capital Requirements Regulation/Directive", "Exigences de fonds propres"],
        ["IFRS 9", "International Financial Reporting Standard 9", "Norme comptable instruments financiers"],
        ["SREP", "Supervisory Review and Evaluation Process", "Processus d'évaluation prudentielle"],
    ],
    col_widths=[3, 5, 6],
)


# ── Pied de document ───────────────────────────────────────────────

doc.add_paragraph()
add_separator()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Ares & Co — Cabinet de conseil de Direction Générale")
run.font.name = 'Arial'
run.font.size = Pt(9)
run.font.color.rgb = GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("15 Av. de la Grande Armée, 75116 Paris | +33 1 40 20 44 49 | contact@aresandco.com")
run.font.name = 'Arial'
run.font.size = Pt(8)
run.font.color.rgb = GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("https://www.aresandco.com/fr")
run.font.name = 'Arial'
run.font.size = Pt(8)
run.font.color.rgb = ACCENT_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run(f"Document généré le {today.strftime('%d/%m/%Y')} — Version 1.0 — CONFIDENTIEL")
run.font.name = 'Arial'
run.font.size = Pt(8)
run.font.bold = True
run.font.color.rgb = RED


# ── Sauvegarde ─────────────────────────────────────────────────────

output_path = "Methodologie_Newsletter_Banking_AresCo.docx"
doc.save(output_path)
print(f"Document généré : {output_path}")
