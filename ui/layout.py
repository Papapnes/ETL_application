"""Shared presentation for the ETL workspace."""

import streamlit as st

from ui.i18n import translate

LINKEDIN_URL = "https://www.linkedin.com/in/abdelkader-bouzourine-data-analyst/"


def layout_css(language):
    direction, align = ("rtl", "right") if language == "ar" else ("ltr", "left")
    # Native bottom containers do not support sidebars. A flex footer stays in
    # document flow, so it cannot cover controls on small displays or at 200% zoom.
    return f"""
    <style>
    .st-key-sidebar_shell {{
        min-height: calc(100dvh - 7rem);
        justify-content: space-between;
    }}
    .st-key-professional_footer {{
        border-top: 1px solid var(--st-border-color, #d0d7de);
        padding-top: 1rem;
        margin-top: 1.5rem;
    }}
    [data-testid="stMain"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stWidgetLabel"], [data-testid="stAlert"] {{
        direction: {direction};
        text-align: {align};
    }}
    [data-testid="stRadio"], [data-testid="stCheckbox"],
    [data-testid="stSelectbox"] [data-baseweb="select"] {{ direction: {direction}; }}
    [data-testid="stTextInput"] input {{ unicode-bidi: plaintext; }}
    [data-testid="stDataFrame"], [data-testid="stNumberInput"] input,
    [data-testid="stMetricValue"], code, pre {{ direction: ltr; }}
    .st-key-professional_footer strong {{ direction: ltr; unicode-bidi: isolate; display: inline-block; }}
    :is(.st-key-source_filters, .st-key-review_filters) [data-testid="stWidgetLabel"] p {{
        font-weight: 600;
    }}
    :is(.st-key-source_filters, .st-key-review_filters) [data-baseweb="select"]:focus-within {{
        outline: 2px solid var(--st-primary-color, #16786c);
        outline-offset: 2px;
        border-radius: 0.5rem;
    }}
    .st-key-review_kpis [data-testid="stMetric"] {{
        background: var(--st-background-color, #f7f8fa);
        border-top: 3px solid var(--st-primary-color, #16786c);
        box-shadow: 0 3px 8px rgb(24 43 58 / 7%);
        min-height: 6rem;
    }}
    .st-key-review_kpis [data-testid="stMetricLabel"] p {{
        white-space: normal;
        font-weight: 600;
    }}
    .st-key-review_kpis [data-testid="stMetricValue"] {{
        width: fit-content;
        font-size: clamp(1.45rem, 4vw, 2.1rem);
        font-variant-numeric: tabular-nums;
    }}
    @media (max-width: 900px) {{
        .st-key-review_kpis [data-testid="stHorizontalBlock"] {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.65rem;
        }}
        .st-key-review_kpis [data-testid="stColumn"] {{ width: 100%; min-width: 0; }}
    }}
    @media (max-height: 650px) {{
        .st-key-sidebar_shell {{ min-height: 0; }}
    }}
    </style>
    """


def render_styles(language):
    st.html(layout_css(language))


def render_ranked_counts(frame, category, count, translate_text, color="#16786C"):
    """Show the ten largest nonzero counts. Callers display the full table."""
    plot = frame.loc[frame[count].gt(0), [category, count]].nlargest(10, count).copy()
    if plot.empty:
        return False
    if frame[count].gt(0).sum() > len(plot):
        st.caption(translate_text("Les 10 valeurs les plus élevées sont affichées dans le graphique."))
    plot.columns = ["category", "count"]
    st.vega_lite_chart(
        plot,
        {
            "height": {"step": 28},
            "mark": {"type": "bar", "color": color, "cornerRadiusEnd": 3},
            "encoding": {
                "x": {"field": "count", "type": "quantitative", "title": count, "axis": {"tickMinStep": 1}},
                "y": {
                    "field": "category",
                    "type": "nominal",
                    "title": None,
                    "sort": "-x",
                    "axis": {"labelLimit": 118},
                },
                "tooltip": [
                    {"field": "category", "type": "nominal", "title": category},
                    {"field": "count", "type": "quantitative", "title": count, "format": "d"},
                ],
            },
        },
        width="stretch",
    )
    return True


def render_contact(language):
    with st.container(key="professional_footer"):
        st.markdown("**Abdelkader Bouzourine**")
        st.caption(translate("Consultant en BI", language))
        st.link_button(
            translate("Voir mon profil LinkedIn", language),
            LINKEDIN_URL,
            icon=":material/open_in_new:",
            width="stretch",
        )
