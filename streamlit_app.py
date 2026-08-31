import streamlit as st
import hmac

from src.schema import AlertAnalysis, AlertTreatment, AnalysisResponse
from src.workflow import compiled_graph

st.set_page_config(
    page_title="SOC IOC Analyzer",
    page_icon="🛡️",
    layout="centered"
)

st.session_state.status = st.session_state.get("status", "unverified")

st.title("🛡️ SOC IOC Analyzer")


def check_password():
    if hmac.compare_digest(
        st.session_state.password.encode(),
        st.secrets.password.encode()
    ):
        st.session_state.status = "verified"
    else:
        st.session_state.status = "incorrect"
    st.session_state.password = ""


def login_prompt():
    st.text_input(
        "Contraseña:",
        type="password",
        key="password",
        on_change=check_password
    )
    if st.session_state.status == "incorrect":
        st.warning("Contraseña incorrecta. Inténtalo de nuevo.")


if st.session_state.status != "verified":
    login_prompt()
    st.stop()


with st.sidebar:
    if st.button("Nueva consulta", type="primary"):
        st.session_state.pop("analysis_result", None)
        st.rerun()

form = st.form("ioc_form")
ioc_type = form.selectbox(
    "Selecciona el tipo de IOC",
    ("url", "ip", "hash"),
    index=None,
    placeholder="Selecciona el tipo de IOC...",
    key="ioc_type"
)
ioc = form.text_input("Ioc",key="ioc")
recipient = form.text_input(
        "Email del destinatario",
        placeholder="usuario@empresa.com"
    )
submitted=form.form_submit_button("Analizar y Enviar",type="primary", key="submit")
if submitted:
    try:
        state = compiled_graph.invoke({
            "request": ioc,
            "request_type": ioc_type,
            "recipient": recipient
            })

        # mismo mapeo que hacia /analyze antes de devolver el JSON
        st.session_state["analysis_result"] = AnalysisResponse(
            analysis=AlertAnalysis(
                alert_classification=state["alert_classification"],
                virus_total_evidence=state["virus_total_evidence"]
            ),
            treatment=AlertTreatment(
                short_term_measures=state["short_term_measures"],
                long_term_measures=state["long_term_measures"],
                web_search_evidence=state["web_search_evidence"]
            )
        ).model_dump()

    except Exception as e:
        st.error(f"No se pudo completar el análisis: {e}")


data = st.session_state.get("analysis_result")
if data:

    analysis = data["analysis"]
    treatment = data["treatment"]
    web_evidence = treatment["web_search_evidence"]

    classification = analysis["alert_classification"]

    st.subheader("Resultado del análisis")

    if classification == "Legitimate":
        st.success("El IOC es legítimo")
    else:
        st.error("El IOC es malicioso")

    with st.expander("Ver más detalles"):

        st.subheader("Medidas recomendadas")

        st.write(treatment["short_term_measures"])
        st.write(treatment["long_term_measures"])

        st.write(
            "Este es un análisis realizado por Inteligencia Artificial. "
            "Recuerda verificar toda la información del mismo."
        )

        st.subheader("Evidencias Encontradas")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Malicioso",
            analysis["virus_total_evidence"]["malicious"]
        )

        col2.metric(
            "Sospechoso",
            analysis["virus_total_evidence"]["suspicious"]
        )

        col3.metric(
            "Inofensivo",
            analysis["virus_total_evidence"]["harmless"]
        )

        col4.metric(
            "No detectado",
            analysis["virus_total_evidence"]["undetected"]
        )

        st.caption(
            f'Motores analizados: '
            f'{analysis["virus_total_evidence"]["total"]}'
        )

        for evidence in web_evidence:
            with st.container(border=True):
                st.markdown(f"**{evidence['title']}**")
                st.write(evidence["content"])

                st.link_button(
                    "Abrir fuente",
                    evidence["url"]
                )