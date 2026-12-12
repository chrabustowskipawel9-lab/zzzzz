import streamlit as st

from magazyn import (
    generuj_towary,
    przyjecie,
    towary_ponizej_progu,
    wydanie,
)

st.set_page_config(page_title="Magazyn: dostawa i wydanie — Etap 1", layout="centered")

st.title("Obsługa dostaw i wydań towarów")
st.caption("Etap 1/3: dane przechowywane wyłącznie w pamięci RAM bieżącej sesji.")

# Generowanie danych tylko raz dla danej sesji użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
istniejace_nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz_dostawa_wydanie", clear_on_submit=False):
    st.subheader("Rejestracja dostawy lub wydania")

    tryb_wpisu = st.radio(
        "Źródło nazwy towaru",
        options=["Wybierz z listy", "Wpisz nazwę ręcznie (nowa dostawa lub wydanie)"],
        horizontal=True,
    )

    if tryb_wpisu == "Wybierz z listy" and istniejace_nazwy:
        towar = st.selectbox("Towar", options=istniejace_nazwy)
    else:
        towar = st.text_input("Towar", placeholder="np. Folia bąbelkowa")

    ilosc = int(st.number_input("Ilość", min_value=1, step=1, value=1))
    operacja = st.selectbox("Operacja", options=["Dostawa", "Wydanie"])

    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Dostawa":
            st.session_state["towary"] = przyjecie(df_aktualny, towar, ilosc)
            st.success(f"Zarejestrowano dostawę: {towar.strip()} (+{ilosc} szt.).")
        else:
            st.session_state["towary"] = wydanie(df_aktualny, towar, ilosc)
            st.success(f"Zarejestrowano wydanie: {towar.strip()} (-{ilosc} szt.).")
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

st.subheader("Aktualny stan magazynowy")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

with st.expander("Towary poniżej progu uzupełnienia (domyślnie < 5 szt.)"):
    prog = st.slider("Próg uzupełnienia (szt.)", min_value=1, max_value=20, value=5)
    df_alerty = towary_ponizej_progu(st.session_state["towary"], prog=prog)
    if df_alerty.empty:
        st.info("Wszystkie pozycje są powyżej wybranego progu.")
    else:
        st.dataframe(df_alerty, use_container_width=True, hide_index=True)
