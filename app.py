import streamlit as st

from magazyn import (
    generuj_towary,
    przyjecie,
    pusta_historia,
    rejestruj_operacje,
    towary_ponizej_progu,
    wydanie,
)

st.set_page_config(page_title="Magazyn: dostawa i wydanie — Etap 2", layout="centered")

st.title("Obsługa dostaw i wydań towarów")
st.caption("Etap 2/3: stan magazynowy oraz dziennik operacji w pamięci bieżącej sesji.")

# Inicjalizacja danych i historii tylko raz dla danej sesji użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = pusta_historia()

df_aktualny = st.session_state["towary"]
df_historia = st.session_state["historia"]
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
        nazwa_czyszczona = towar.strip()
        if operacja == "Dostawa":
            nowy_df = przyjecie(df_aktualny, nazwa_czyszczona, ilosc)
            stan_po = int(nowy_df.loc[nowy_df["nazwa"] == nazwa_czyszczona, "liczba"].iloc[0])
            st.session_state["towary"] = nowy_df
            st.session_state["historia"] = rejestruj_operacje(
                df_historia, "Dostawa", nazwa_czyszczona, ilosc, stan_po
            )
            st.success(f"Zarejestrowano dostawę: {nazwa_czyszczona} (+{ilosc} szt.).")
        else:
            nowy_df = wydanie(df_aktualny, nazwa_czyszczona, ilosc)
            stan_po = int(nowy_df.loc[nowy_df["nazwa"] == nazwa_czyszczona, "liczba"].iloc[0])
            st.session_state["towary"] = nowy_df
            st.session_state["historia"] = rejestruj_operacje(
                df_historia, "Wydanie", nazwa_czyszczona, ilosc, stan_po
            )
            st.success(f"Zarejestrowano wydanie: {nazwa_czyszczona} (-{ilosc} szt.).")
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

st.subheader("Aktualny stan magazynowy")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

# Metryki operacji zarejestrowanych w bieżącej sesji
liczba_dostaw = int((st.session_state["historia"]["operacja"] == "Dostawa").sum())
liczba_wydan = int((st.session_state["historia"]["operacja"] == "Wydanie").sum())

col1, col2 = st.columns(2)
col1.metric("Liczba dostaw w sesji", liczba_dostaw)
col2.metric("Liczba wydań w sesji", liczba_wydan)

st.subheader("Historia operacji (dziennik sesji)")
if st.session_state["historia"].empty:
    st.info("Brak zarejestrowanych operacji w tej sesji.")
else:
    # Najnowsze operacje na górze bez modyfikowania oryginalnego kolejnego indeksu
    historia_widok = st.session_state["historia"].iloc[::-1].reset_index(drop=True)
    st.dataframe(historia_widok, use_container_width=True, hide_index=True)

with st.expander("Towary poniżej progu uzupełnienia (domyślnie < 5 szt.)"):
    prog = st.slider("Próg uzupełnienia (szt.)", min_value=1, max_value=20, value=5)
    df_alerty = towary_ponizej_progu(st.session_state["towary"], prog=prog)
    if df_alerty.empty:
        st.info("Wszystkie pozycje są powyżej wybranego progu.")
    else:
        st.dataframe(df_alerty, use_container_width=True, hide_index=True)
