"""A lightweight product landing page; actions use the existing Streamlit workflow."""

from functools import partial
from html import escape
from pathlib import Path

import streamlit as st

from etl.demo import demo
from etl.engine import run
from ui.i18n import translate

CSS = Path(__file__).with_name("landing.css").read_text(encoding="utf-8")


def icon(name):
    names = {
        "flow": "account_tree",
        "files": "description",
        "tune": "tune",
        "check": "check_circle",
        "arrow": "arrow_forward",
        "repeat": "repeat",
    }
    return f'<span class="df-symbol" aria-hidden="true" translate="no">{names[name]}</span>'


@st.cache_data(max_entries=1, show_spinner=False)
def preview_data():
    """Only bundled synthetic data enters this shared cache, never user uploads."""
    datasets, recipe = demo()
    result = run(datasets, recipe)
    return datasets[0].frame, result["accepted"], result["report"]


@st.fragment
def render_preview(language):
    t = partial(translate, language=language)
    direction = "rtl" if language == "ar" else "ltr"

    def e(text):
        return escape(t(text))

    before, after, report = preview_data()
    with st.container(key="landing_preview", border=False):
        st.html(
            '<div class="df-preview-heading"><span class="df-window-dots" aria-hidden="true">'
            "<i></i><i></i><i></i></span><span>ventes_demo.csv</span>"
            f'<span class="df-preview-tag">{e("Aperçu interactif")}</span></div>'
        )
        view = st.segmented_control(
            t("Comparer les données"),
            ["Avant traitement", "Après traitement"],
            default="Après traitement",
            format_func=t,
            key="landing_preview_view",
            selection_mode="single",
            required=True,
            label_visibility="collapsed",
            width="stretch",
        )
        cleaned = view == "Après traitement"
        frame = after if cleaned else before
        rows = []
        for _, row in frame.head(4).iterrows():
            amount = str(row["montant"])
            if cleaned:
                amount = f"{float(row['montant']):,.2f}".replace(",", " ")
            rows.append(
                f"<tr><td>{escape(str(row['commande']))}</td>"
                f'<td class="df-client">{escape(str(row["client"]))}</td>'
                f'<td class="df-number">{escape(amount)}</td></tr>'
            )
        st.html(
            f'<div class="df-table-wrap" data-preview="{"after" if cleaned else "before"}">'
            '<table class="df-preview-table">'
            f"<caption>{e('Extrait de la démonstration · données fictives')}</caption>"
            f'<thead><tr><th scope="col">{e("Commande")}</th>'
            f'<th scope="col">{e("Client")}</th><th scope="col">{e("Montant")}</th></tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div>"
        )
        if cleaned:
            st.html(
                f'<div class="df-preview-result" dir="{direction}">'
                f'<span class="df-check">{icon("check")}</span><div><strong>'
                f"{report['accepted_rows']} {e('lignes prêtes à analyser')}</strong>"
                f"<span>{e('Types harmonisés. Origine conservée.')}</span></div></div>"
            )
        else:
            st.html(
                f'<div class="df-preview-result df-preview-raw" dir="{direction}">'
                f'<span class="df-check">{icon("files")}</span><div><strong>'
                f"{report['input_rows']} {e('lignes à préparer')}</strong>"
                f"<span>{e('Espaces, doublons et formats à vérifier.')}</span></div></div>"
            )
        st.caption(t("Extrait de la démonstration · données fictives"))


def render_landing(language, render_title, go, demo_start):
    t = partial(translate, language=language)

    def e(text):
        return escape(t(text))

    direction = "rtl" if language == "ar" else "ltr"
    st.html(f"<style>{CSS}</style>")
    with st.container(key="landing_root"):
        st.html(
            f'<div class="df-brand-line" dir="{direction}"><span class="df-brand">'
            f'<span class="df-brand-icon">{icon("flow")}</span>DataFlow Studio</span>'
            f'<span class="df-brand-note">{e("De la source à la décision.")}</span></div>'
        )
        with st.container(key="landing_hero"):
            left, right = st.columns([1.1, 1], gap="large", vertical_alignment="center")
            with left:
                render_title(language)
                st.html(
                    f'<div class="df-hero-copy" lang="{language}" dir="{direction}">'
                    f"<h2>{e('Vos données.')}<br><span>{e('Prêtes pour la suite.')}</span></h2>"
                    f"<p>{e('Importez vos fichiers. Affinez vos règles. Retrouvez des données claires, prêtes à être analysées.')}</p></div>"
                )
                with st.container(horizontal=True, key="landing_actions"):
                    st.button(
                        t("Importer mes fichiers"),
                        type="primary",
                        on_click=go,
                        args=("1 · Importer",),
                        icon=":material/arrow_forward:",
                        key="landing_import",
                    )
                    st.button(
                        t("Explorer la démonstration"),
                        on_click=demo_start,
                        key="demo_start",
                        icon=":material/play_arrow:",
                    )
                st.html(
                    f'<p class="df-formats" dir="{direction}">CSV <span>·</span> Excel <span>·</span> JSON '
                    f"<span>·</span> Parquet <span>·</span> PDF<small>{e('Vos fichiers, dans un même espace.')}</small></p>"
                )
            with right:
                render_preview(language)
        st.html(
            f'<div class="df-process" dir="{direction}" aria-label="{e("Import → Préparation → Contrôle → Export")}">'
            f"<span><b>01</b>{e('Importer')}</span>{icon('arrow')}"
            f"<span><b>02</b>{e('Préparer')}</span>{icon('arrow')}"
            f"<span><b>03</b>{e('Contrôler')}</span>{icon('arrow')}"
            f"<span><b>04</b>{e('Exporter')}</span></div>"
        )
        st.html(
            f'<div class="df-section-heading" dir="{direction}">'
            f"<p>{e('MOINS DE RÉPÉTITION. PLUS DE CLARTÉ.')}</p>"
            f"<h2>{e('Une préparation soignée.')}<br><span>{e('À chaque nouveau fichier.')}</span></h2></div>"
        )
        st.html(
            f'<div class="df-features" dir="{direction}">'
            f'<article class="df-feature df-feature-wide"><span class="df-feature-icon">{icon("repeat")}</span>'
            f"<h3>{e('Vos règles. Réutilisables.')}</h3>"
            f"<p>{e('Définissez votre préparation une fois. Enregistrez la recette pour les prochains fichiers de même structure.')}</p>"
            '<div class="df-recipe" aria-hidden="true"><span>recette_ventes.json</span>'
            f"<span>{icon('check')}{e('Espaces retirés')}</span>"
            f"<span>{icon('check')}{e('Types harmonisés')}</span>"
            f"<span>{icon('check')}{e('Doublons écartés')}</span></div></article>"
            f'<article class="df-feature"><span class="df-feature-icon">{icon("tune")}</span>'
            f"<h3>{e('Chaque détail compte.')}</h3>"
            f"<p>{e('Choisissez les types, les champs obligatoires et les valeurs à contrôler. Les lignes à revoir restent en quarantaine.')}</p>"
            f'<div class="df-quality"><span>{e("Données valides")}</span><span>{e("Quarantaine")}</span></div>'
            "</article>"
            f'<article class="df-feature"><span class="df-feature-icon">{icon("files")}</span>'
            f"<h3>{e('La source, toujours là.')}</h3>"
            f"<p>{e('Exportez vos données avec leur origine, votre recette et un rapport de traitement. Gardez une trace de chaque étape.')}</p>"
            '<div class="df-export-types" aria-hidden="true"><span>CSV</span><span>XLSX</span><span>PARQUET</span></div>'
            "</article></div>"
        )
        with st.container(key="landing_details"):
            st.html(
                f'<div class="df-details-heading" dir="{direction}"><h2>{e("Simple à commencer. Clair à utiliser.")}</h2>'
                f"<p>{e('Les repères utiles avant votre premier import.')}</p></div>"
            )
            with st.expander(t("Formats et limites d’import")):
                st.write(t("25 Mo par fichier · 20 fichiers par lot · 100 000 lignes par traitement."))
                st.caption(
                    t(
                        "PDF : tables textuelles avec vérification obligatoire. OCR et surveillance automatique de dossier non inclus."
                    )
                )
            with st.expander(t("Où sont traités mes fichiers ?")):
                st.write(
                    t(
                        "Les fichiers sont traités sur le serveur de l’application. Téléchargez vos résultats et vos recettes pour les conserver."
                    )
                )
        st.html(
            f'<footer class="df-landing-footer" dir="{direction}"><span>DataFlow Studio</span>'
            f"<span>{e('Préparer avec méthode. Analyser avec confiance.')}</span></footer>"
        )
