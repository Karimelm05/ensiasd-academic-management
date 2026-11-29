"""Build the v2 presentation (French) without touching G1's deck.

Usage:
    python presentations/build_presentation_v2.py

The script writes ``presentations/presentation_v2.pptx`` and embeds the
occupancy heatmap from ``presentations/assets/`` when it is available.
"""

from __future__ import annotations

import os
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "presentation_v2.pptx"
HEATMAP = HERE / "assets" / "occupancy_heatmap.png"

NAVY = RGBColor(0x0B, 0x25, 0x45)
TEAL = RGBColor(0x1B, 0x99, 0x8B)
ORANGE = RGBColor(0xF4, 0xA2, 0x61)
BG = RGBColor(0xF7, 0xF9, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT = RGBColor(0x1B, 0x2A, 0x3A)
MUTED = RGBColor(0x5B, 0x6B, 0x7C)
LIGHT_LINE = RGBColor(0xD8, 0xE0, 0xE8)
SOFT_TEAL = RGBColor(0xE6, 0xF4, 0xF1)
SOFT_ORANGE = RGBColor(0xFD, 0xF0, 0xE6)

FONT = "Calibri"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def _set_bg(slide, color: RGBColor = BG) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_text(
    slide,
    text: str,
    left,
    top,
    width,
    height,
    *,
    size: int = 18,
    bold: bool = False,
    color: RGBColor = TEXT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font: str = FONT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def _add_bullets(
    slide,
    items: list[str],
    left,
    top,
    width,
    height,
    *,
    size: int = 17,
    color: RGBColor = TEXT,
    space_after: int = 8,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = 1.05
        if item.startswith("  - "):
            paragraph.level = 1
            prefix = "– "
            text = item[4:]
            font_size = size - 2
            font_color = MUTED
        else:
            prefix = "• "
            text = item
            font_size = size
            font_color = color
        run = paragraph.add_run()
        run.text = prefix + text
        run.font.name = FONT
        run.font.size = Pt(font_size)
        run.font.color.rgb = font_color
    return box


def _header(slide, title: str, kicker: str | None = None) -> None:
    _set_bg(slide)
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(1.18))
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(1.18), SLIDE_W, Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    _add_text(slide, title, Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.75),
              size=28, bold=True, color=WHITE)
    if kicker:
        _add_text(slide, kicker, Inches(0.58), Inches(0.82), Inches(12.0), Inches(0.3),
                  size=12, color=RGBColor(0xBF, 0xD4, 0xE6))


def _footer(slide, number: int, note: str = "ENSIASD Academic Management · v2 · basé sur le projet G1") -> None:
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.02), Inches(12.2), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = LIGHT_LINE
    line.line.fill.background()
    _add_text(slide, note, Inches(0.55), Inches(7.08), Inches(10.8), Inches(0.25),
              size=9, color=MUTED)
    _add_text(slide, str(number), Inches(12.2), Inches(7.08), Inches(0.55), Inches(0.25),
              size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def _card(slide, left, top, width, height, title: str, body: str, accent: RGBColor = TEAL,
          fill: RGBColor = WHITE) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = LIGHT_LINE
    shape.line.width = Pt(1)
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Inches(0.07))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    _add_text(slide, title, left + Inches(0.18), top + Inches(0.16), width - Inches(0.36),
              Inches(0.35), size=14, bold=True, color=NAVY)
    _add_text(slide, body, left + Inches(0.18), top + Inches(0.52), width - Inches(0.36),
              height - Inches(0.62), size=11, color=TEXT)


def _title_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide, NAVY)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.05), Inches(0.12), Inches(2.45))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    _add_text(slide, "ENSIASD Academic Management System", Inches(1.05), Inches(1.0),
              Inches(11.3), Inches(1.1), size=38, bold=True, color=WHITE)
    _add_text(slide, "Améliorations v2 : sécurité, fiabilité, analytique", Inches(1.08), Inches(2.05),
              Inches(11.2), Inches(0.55), size=22, color=RGBColor(0xD6, 0xE6, 0xF2))
    _add_text(slide, "Basé sur le projet de l'équipe G1", Inches(1.08), Inches(2.75),
              Inches(8.5), Inches(0.45), size=17, bold=True, color=ORANGE)

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.05), Inches(3.55),
                                  Inches(7.9), Inches(0.55))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(0x14, 0x36, 0x5C)
    pill.line.color.rgb = TEAL
    _add_text(slide, "Audit · corrections · tests · analytique · documentation", Inches(1.22), Inches(3.66),
              Inches(7.6), Inches(0.3), size=12, color=WHITE)

    _add_text(slide, "Mostafa  ·  Karim  ·  Yahya", Inches(1.08), Inches(5.55),
              Inches(8.0), Inches(0.4), size=18, bold=True, color=WHITE)
    _add_text(slide, "M237 — Programmation Python · 2026", Inches(1.08), Inches(5.95),
              Inches(8.0), Inches(0.35), size=13, color=RGBColor(0xBF, 0xD4, 0xE6))
    _add_text(slide, "Le code original et son histoire restent crédités à G1 (tag v1-g1-original).",
              Inches(1.08), Inches(6.65), Inches(11.2), Inches(0.35), size=10,
              color=RGBColor(0x8F, 0xA9, 0xC0))


def _contexte_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Contexte : un système complet, trois rôles",
            "Ce que fait le projet G1, et ce que nous avons trouvé")

    _add_text(slide, "Le projet G1", Inches(0.65), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Gestion des ressources académiques : départements, filières, modules, éléments.",
        "Affectation des professeurs, des salles et des séances.",
        "Génération d'emplois du temps avec OR-Tools CP-SAT.",
        "Trois interfaces : administrateur, professeur, étudiant.",
    ], Inches(0.65), Inches(2.0), Inches(5.9), Inches(3.6), size=15)

    _add_text(slide, "Notre point de départ", Inches(6.95), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=ORANGE)
    _add_bullets(slide, [
        "Prototype fonctionnel, mais aucune authentification.",
        "Aucune suite de tests automatisés.",
        "Validation des entrées limitée à la présence des champs.",
        "Documentation qui annonçait « production ready » sans preuve.",
    ], Inches(6.95), Inches(2.0), Inches(5.8), Inches(3.6), size=15)

    role_cards = [
        ("Admin", "Ressources, génération, conflits, analytique."),
        ("Professeur", "Emploi du temps, charge, disponibilités."),
        ("Étudiant", "Emploi du temps de sa filière."),
    ]
    x = Inches(0.65)
    for title, body in role_cards:
        _card(slide, x, Inches(4.45), Inches(3.85), Inches(1.35), title, body, accent=TEAL)
        x += Inches(4.15)

    _add_text(slide, "Stack : Flask 3 · SQLAlchemy 2 · MySQL/MariaDB · OR-Tools  |  Next.js 16 · React 19 · TypeScript",
              Inches(0.65), Inches(6.25), Inches(12.1), Inches(0.35), size=11, color=MUTED)
    _footer(slide, 2)


def _demarche_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Notre démarche : auditer, corriger, prouver",
            "Une méthode traçable, une branche et une PR par tâche")

    steps = [
        ("1. Audit", "CODE_ANALYSIS_AND_BUG_FIXES.md : bugs vérifiés dans le code."),
        ("2. Issues", "Chaque problème devient une tâche avec un périmètre."),
        ("3. Branches + PR", "Une branche par tâche, une PR, une revue croisée."),
        ("4. Tests", "pytest sur SQLite en mémoire ; non-régression."),
        ("5. Docs", "OUR_IMPROVEMENTS.md : quoi, pourquoi, qui."),
    ]
    x = Inches(0.55)
    for index, (title, body) in enumerate(steps):
        _card(slide, x, Inches(1.65), Inches(2.35), Inches(1.55), title, body,
              accent=TEAL if index % 2 == 0 else ORANGE)
        x += Inches(2.48)

    _add_bullets(slide, [
        "Revue croisée : Karim révise Yahya, Yahya révise Mostafa, Mostafa révise Karim.",
        "Chaque correction est couverte par un test ; les tests tournent sans MySQL.",
        "Le travail de G1 reste crédité : rien n'est présenté comme le nôtre.",
        "Les décisions et les chiffres sont centralisés dans docs/OUR_IMPROVEMENTS.md.",
    ], Inches(0.7), Inches(3.65), Inches(12.0), Inches(2.5), size=16)
    _footer(slide, 3)


def _audit_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Audit : les problèmes qui comptent",
            "Priorisés par impact : sécurité, fiabilité, fonctionnel, qualité")

    cards = [
        ("Sécurité", "Aucune authentification, CORS ouvert, SECRET_KEY publique.", ORANGE),
        ("Conflits", "resolve_conflict défini deux fois ; statut 'resolved' absent de l'enum.", ORANGE),
        ("Validation", "Seule la présence des champs était vérifiée : emails, capacités, dates.", TEAL),
        ("Fiabilité", "Pas de pytest, prints, échecs de génération non enregistrés.", TEAL),
        ("Code mort", "Ancien solveur, scripts de debug, fichier backup.", TEAL),
        ("Documentation", "« Production ready » non vérifié ; README Windows-only.", TEAL),
    ]
    positions = [
        (Inches(0.55), Inches(1.55)), (Inches(4.55), Inches(1.55)), (Inches(8.55), Inches(1.55)),
        (Inches(0.55), Inches(3.55)), (Inches(4.55), Inches(3.55)), (Inches(8.55), Inches(3.55)),
    ]
    for (title, body, accent), (left, top) in zip(cards, positions):
        _card(slide, left, top, Inches(3.75), Inches(1.65), title, body, accent=accent)

    _add_text(slide, "Exemples vérifiés : resolve_conflict lignes 420 et 657 ; statut 'resolved' lignes 438, 449, 455, 461, 507, 521 ; get_json() ligne 423.",
              Inches(0.65), Inches(5.55), Inches(12.0), Inches(0.45), size=11, color=MUTED)
    _add_text(slide, "L'audit complet est dans CODE_ANALYSIS_AND_BUG_FIXES.md ; les corrections sont dans les PR.",
              Inches(0.65), Inches(6.05), Inches(12.0), Inches(0.35), size=11, color=MUTED)
    _footer(slide, 4)


def _securite_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Sécurité : token, rôles, CORS", "Présenté par Karim")

    _add_text(slide, "Ce qui a changé", Inches(0.65), Inches(1.55), Inches(5.7), Inches(0.4),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Login → JWT signé avec un SECRET_KEY obligatoire.",
        "Authorization: Bearer <token> sur les routes protégées.",
        "Rôles admin / professeur / étudiant ; écritures réservées à l'admin.",
        "CORS limité aux origines configurées (localhost:3000).",
        "Frontend : token envoyé, 401 → déconnexion propre.",
    ], Inches(0.65), Inches(2.0), Inches(5.9), Inches(3.8), size=15)

    _card(slide, Inches(6.95), Inches(1.75), Inches(5.75), Inches(1.55),
          "Avant", "POST /auth/login renvoyait l'utilisateur, sans token ni session. Toutes les routes étaient ouvertes.",
          accent=ORANGE, fill=SOFT_ORANGE)
    _card(slide, Inches(6.95), Inches(3.55), Inches(5.75), Inches(1.55),
          "Après", "Token JWT, hook before_request, rôles vérifiés, tests 401/403 et CORS restreint.",
          accent=TEAL, fill=SOFT_TEAL)
    _add_text(slide, "Le token est la seule preuve d'identité ; le frontend ne peut plus appeler l'API sans lui.",
              Inches(6.95), Inches(5.35), Inches(5.75), Inches(0.6), size=12, color=MUTED)
    _footer(slide, 5)


def _fiabilite_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Fiabilité : tests, logs, nettoyage", "Présenté par Yahya")

    _add_bullets(slide, [
        "pytest + conftest.py : base SQLite en mémoire, MAIL_SUPPRESS_SEND.",
        "Tests de non-régression : auth, validation, conflits, analytique.",
        "Échec de génération : status='failed', error_message, completed_at.",
        "print() remplacés par logging dans le solveur.",
        "7 fichiers morts supprimés : ancien solveur, scripts de debug, backup.",
    ], Inches(0.65), Inches(1.55), Inches(7.1), Inches(4.2), size=15)

    _card(slide, Inches(8.15), Inches(1.65), Inches(4.55), Inches(1.35),
          "Avant", "1 fichier unittest nécessitant MySQL + 4 scripts manuels sans asserts.",
          accent=ORANGE, fill=SOFT_ORANGE)
    _card(slide, Inches(8.15), Inches(3.2), Inches(4.55), Inches(1.35),
          "Après", "Suite pytest exécutable par une commande ; 23 tests ajoutés pour nos corrections.",
          accent=TEAL, fill=SOFT_TEAL)
    _add_text(slide, "Objectif : rendre les régressions visibles avant la démo, pas pendant.",
              Inches(8.15), Inches(4.85), Inches(4.55), Inches(0.55), size=12, color=MUTED)
    _footer(slide, 6)


def _corrections_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Corrections fonctionnelles : conflits et validation", "Présenté par Mostafa")

    _add_text(slide, "Conflits", Inches(0.65), Inches(1.5), Inches(5.9), Inches(0.35),
              size=17, bold=True, color=ORANGE)
    _add_bullets(slide, [
        "Avant : resolve_conflict ligne 420 puis 657 → la seconde écrase la première.",
        "Avant : statut 'resolved' (lignes 438, 449, 455, 461, 507, 521) absent de l'enum.",
        "Avant : request.get_json() ligne 423 → AttributeError si corps vide.",
        "Après : une seule fonction, stratégies appliquées, statuts valides.",
        "Après : filtrage 'pending', 400 si corps vide, récupération des échecs.",
    ], Inches(0.65), Inches(1.95), Inches(5.9), Inches(4.0), size=14)

    _add_text(slide, "Validation", Inches(6.95), Inches(1.5), Inches(5.8), Inches(0.35),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Avant : seule la présence des champs était vérifiée ('name' in data).",
        "Après : validators.py — email, entier positif, plage de dates, champs requis.",
        "4 contrôleurs : student, professor, classroom, academic_session (+ updates).",
        "Erreurs 400 {\"error\": \"...\"} ; le frontend lit déjà data.error.",
        "Tests : email invalide, capacité 0 ou \"abc\", fin avant début.",
    ], Inches(6.95), Inches(1.95), Inches(5.8), Inches(4.0), size=14)
    _footer(slide, 7)


def _analytique_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Analytique : mesurer la qualité de l'emploi du temps", "Présenté par Mostafa")

    _add_bullets(slide, [
        "GET /api/v1/analytics/overview (admin).",
        "pandas : heures planifiées vs affectées, sessions par type, matrice d'occupation.",
        "Score = 100 × (1 − (0.6·min(G,1) + 0.4·W)).",
        "  - G = heures de trous / heures de séances (trous ≥ 1 h, hors pause déjeuner).",
        "  - W = gaspillage moyen de capacité sur les cours.",
        "Heatmap : docs/images/occupancy_heatmap.png (script make_heatmap.py).",
    ], Inches(0.55), Inches(1.55), Inches(6.3), Inches(4.6), size=14)

    if HEATMAP.exists():
        pic = slide.shapes.add_picture(str(HEATMAP), Inches(7.0), Inches(1.65), width=Inches(5.75))
        _add_text(slide, "Occupation des salles (heures) — exemple généré depuis les données.",
                  Inches(7.0), Inches(6.25), Inches(5.75), Inches(0.35), size=10, color=MUTED)
    else:
        _card(slide, Inches(7.0), Inches(1.65), Inches(5.75), Inches(4.4),
              "Heatmap", "Image absente : lancer backend/scripts/make_heatmap.py.", accent=TEAL)
    _footer(slide, 8)


def _resultats_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Résultats en chiffres", "Avant / après, mesurés dans le dépôt")

    rows = [
        ("Indicateur", "Avant (G1)", "Après (v2)"),
        ("Authentification API", "aucune", "JWT + rôles"),
        ("Tests automatisés", "1 unittest + 4 scripts manuels", "23 tests ajoutés (3 suites)"),
        ("Fichiers morts", "7", "0"),
        ("print() dans le solveur", "84", "0"),
        ("Validation des entrées", "présence seulement", "email, capacité, dates → 400"),
        ("Conflits", "statut invalide, stratégie ignorée", "statuts valides, stratégies appliquées"),
        ("Qualité de l'emploi du temps", "non mesurée", "score + heatmap"),
        ("Documentation", "README Windows-only", "README Linux-first + docs archivés"),
    ]
    table_shape = slide.shapes.add_table(len(rows), 3, Inches(0.55), Inches(1.55),
                                         Inches(12.2), Inches(4.85))
    table = table_shape.table
    table.columns[0].width = Inches(3.2)
    table.columns[1].width = Inches(4.4)
    table.columns[2].width = Inches(4.6)

    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = ""
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            elif r % 2 == 0:
                cell.fill.fore_color.rgb = RGBColor(0xEF, 0xF4, 0xF8)
            else:
                cell.fill.fore_color.rgb = WHITE
            paragraph = cell.text_frame.paragraphs[0]
            run = paragraph.add_run()
            run.text = value
            run.font.name = FONT
            run.font.size = Pt(11 if r else 12)
            run.font.bold = r == 0
            run.font.color.rgb = WHITE if r == 0 else TEXT

    _add_text(slide, "Chiffres vérifiés dans le dépôt ; la couverture pytest détaillée est consolidée avec le tableau T14.",
              Inches(0.6), Inches(6.55), Inches(12.1), Inches(0.3), size=10, color=MUTED)
    _footer(slide, 9)


def _perspectives_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Perspectives : aller plus loin", "Non implémenté — pistes pour la suite")

    _card(slide, Inches(0.55), Inches(1.55), Inches(3.95), Inches(3.3),
          "Objectif pondéré CP-SAT",
          "Minimiser Z = w1·Gaps + w2·Discomfort + w3·Waste avec model.Minimize(...), "
          "au lieu de seulement trouver une solution faisable. Le score d'efficacité est "
          "l'instrument de mesure de cet objectif.", accent=TEAL)
    _card(slide, Inches(4.7), Inches(1.55), Inches(3.95), Inches(3.3),
          "Diagnostic d'infaisabilité",
          "Identifier les contraintes qui se contredisent et guider l'administrateur "
          "au lieu de renvoyer un échec opaque.", accent=ORANGE)
    _card(slide, Inches(8.85), Inches(1.55), Inches(3.95), Inches(3.3),
          "Replanification intelligente",
          "Geler presque toutes les séances et déplacer seulement celles qui sont "
          "affectées par un changement, sans tout régénérer.", accent=TEAL)

    _add_text(slide, "La génération asynchrone existe déjà (thread + polling) ; ajouter un suivi de progression serait l'amélioration suivante.",
              Inches(0.65), Inches(5.2), Inches(12.0), Inches(0.55), size=14, color=TEXT)
    _add_text(slide, "Ces pistes dépassent le cadre du cours : elles sont documentées, pas implémentées.",
              Inches(0.65), Inches(5.85), Inches(12.0), Inches(0.4), size=13, bold=True, color=ORANGE)
    _footer(slide, 10)


def _conclusion_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _header(slide, "Conclusion", "Ce qui change, et ce que nous montrons en démo")

    _add_text(slide, "Ce qui change", Inches(0.65), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=TEAL)
    _add_bullets(slide, [
        "Sécurité : token, rôles, CORS, SECRET_KEY.",
        "Fiabilité : pytest, logs, nettoyage, échecs enregistrés.",
        "Fonctionnel : conflits résolus, entrées validées.",
        "Analytique : heures, occupation, score, heatmap.",
        "Documentation : README Linux-first, docs G1 archivés.",
    ], Inches(0.65), Inches(2.0), Inches(5.9), Inches(3.8), size=15)

    _add_text(slide, "Démo", Inches(6.95), Inches(1.55), Inches(5.8), Inches(0.4),
              size=17, bold=True, color=ORANGE)
    _add_bullets(slide, [
        "Login admin et appel protégé.",
        "Génération d'un emploi du temps.",
        "Résolution d'un conflit (change_room).",
        "GET /analytics/overview + heatmap.",
    ], Inches(6.95), Inches(2.0), Inches(5.8), Inches(2.8), size=15)

    badges = [
        ("23", "tests ajoutés"),
        ("5", "corrections majeures"),
        ("1", "endpoint analytique"),
        ("0", "fichier mort"),
    ]
    x = Inches(0.65)
    for value, label in badges:
        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(4.45),
                                       Inches(2.9), Inches(0.75))
        badge.fill.solid()
        badge.fill.fore_color.rgb = SOFT_TEAL
        badge.line.color.rgb = TEAL
        _add_text(slide, f"{value} {label}", x + Inches(0.12), Inches(4.56),
                  Inches(2.66), Inches(0.45), size=14, bold=True, color=NAVY,
                  align=PP_ALIGN.CENTER)
        x += Inches(3.0)

    _add_text(slide, "Merci — questions.", Inches(6.95), Inches(5.55), Inches(5.8), Inches(0.5),
              size=26, bold=True, color=NAVY)
    _add_text(slide, "Basé sur le projet de l'équipe G1 (tag v1-g1-original).",
              Inches(0.65), Inches(6.35), Inches(12.0), Inches(0.35), size=11, color=MUTED)
    _footer(slide, 11)


def build() -> Path:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    _title_slide(prs)
    _contexte_slide(prs)
    _demarche_slide(prs)
    _audit_slide(prs)
    _securite_slide(prs)
    _fiabilite_slide(prs)
    _corrections_slide(prs)
    _analytique_slide(prs)
    _resultats_slide(prs)
    _perspectives_slide(prs)
    _conclusion_slide(prs)

    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print(f"Presentation written to: {path}")
    print(f"Slides: {len(Presentation(path).slides)}")
