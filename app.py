import streamlit as st

from magazyn import (
    generuj_towary,
    przyjecie,
    pusta_historia,
    rejestruj_operacje,
    towary_ponizej_progu,
    wydanie,
)

st.set_page_config(
    page_title="Magazyn — dostawy i wydania",
    page_icon="📦",
    layout="wide",
)

# Lekki CSS porządkujący odstępy i karty metryk bez komplikowania kodu
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1120px;
        }
        [data-testid="stMetric"] {
            background-color: rgba(128, 128, 128, 0.07);
            border: 1px solid rgba(128, 128, 128, 0.18);
            border-radius: 10px;
            padding: 12px 16px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Inicjalizacja w pamięci sesji (tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = pusta_historia()

# Nagłówek strony
st.title("Panel magazynu — dostawy i wydania")
st.caption("Etap 2/3 · Dane wyłącznie w pamięci bieżącej sesji (bez pliku i bazy danych)")

df_aktualny = st.session_state["towary"]
df_historia = st.session_state["historia"]

# Pasek kluczowych wskaźników na górze
suma_sztuk = int(df_aktualny["liczba"].sum())
liczba_pozycji = int(len(df_aktualny))
liczba_dostaw = int((df_historia["operacja"] == "Dostawa").sum()) if not df_historia.empty else 0
liczba_wydan = int((df_historia["operacja"] == "Wydanie").sum()) if not df_historia.empty else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Łączny stan (szt.)", suma_sztuk)
m2.metric("Liczba towarów", liczba_pozycji)
m3.metric("Dostawy w sesji", liczba_dostaw)
m4.metric("Wydania w sesji", liczba_wydan)

st.divider()

# Główny układ dwukolumnowy: po lewej formularz, po prawej wykres + tabela
kol_lewa, kol_prawa = st.columns([1, 1.45], gap="large")

with kol_lewa:
    st.subheader("Nowa operacja")
    istniejace_nazwy = df_aktualny["nazwa"].tolist()

    with st.form("formularz_dostawa_wydanie", clear_on_submit=False):
        tryb_wpisu = st.radio(
            "Wybór towaru",
            options=["Z listy", "Wpisz ręcznie"],
            horizontal=True,
        )

        if tryb_wpisu == "Z listy" and istniejace_nazwy:
            towar = st.selectbox("Towar", options=istniejace_nazwy)
        else:
            towar = st.text_input("Nazwa towaru", placeholder="np. Folia bąbelkowa")

        ilosc = int(st.number_input("Ilość (szt.)", min_value=1, step=1, value=1))
        operacja = st.selectbox("Typ operacji", options=["Dostawa", "Wydanie"])

        zatwierdz = st.form_submit_button("Zatwierdź", use_container_width=True)

    if zatwierdz:
        try:
            nazwa_czyszczona = towar.strip()
            if operacja == "Dostawa":
                nowy_df = przyjecie(df_aktualny, nazwa_czyszczona, ilosc)
                stan_po = int(
                    nowy_df.loc[nowy_df["nazwa"] == nazwa_czyszczona, "liczba"].iloc[0]
                )
                st.session_state["towary"] = nowy_df
                st.session_state["historia"] = rejestruj_operacje(
                    df_historia, "Dostawa", nazwa_czyszczona, ilosc, stan_po
                )
                st.success(f"Dostawa: {nazwa_czyszczona} (+{ilosc} szt.)")
            else:
                nowy_df = wydanie(df_aktualny, nazwa_czyszczona, ilosc)
                stan_po = int(
                    nowy_df.loc[nowy_df["nazwa"] == nazwa_czyszczona, "liczba"].iloc[0]
                )
                st.session_state["towary"] = nowy_df
                st.session_state["historia"] = rejestruj_operacje(
                    df_historia, "Wydanie", nazwa_czyszczona, ilosc, stan_po
                )
                st.success(f"Wydanie: {nazwa_czyszczona} (-{ilosc} szt.)")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    with st.expander("Alerty niskiego stanu"):
        prog = st.slider("Próg alarmowy (szt.)", min_value=1, max_value=20, value=5)
        df_alerty = towary_ponizej_progu(st.session_state["towary"], prog=prog)
        if df_alerty.empty:
            st.info("Wszystkie pozycje są na lub powyżej progu.")
        else:
            st.dataframe(df_alerty, use_container_width=True, hide_index=True)

with kol_prawa:
    st.subheader("Wykres stanu magazynu")
    # Sortowanie od najwyższego stanu ułatwia szybkie odczytanie wykresu słupkowego
    wykres_df = (
        st.session_state["towary"]
        .sort_values(by="liczba", ascending=False)
        .set_index("nazwa")[["liczba"]]
        .rename(columns={"liczba": "Stan (szt.)"})
    )
    st.bar_chart(wykres_df, height=280, use_container_width=True)

    st.subheader("Stan magazynowy")
    st.dataframe(
        st.session_state["towary"],
        use_container_width=True,
        hide_index=True,
        column_config={
            "nazwa": st.column_config.TextColumn("Towar"),
            "liczba": st.column_config.NumberColumn("Liczba (szt.)", format="%d"),
        },
    )

st.divider()

# Sekcja historii na dole w zakładkach dla porządku
zakladka_historia, zakladka_ruch = st.tabs(["Historia operacji", "Podsumowanie ruchu"])

with zakladka_historia:
    if st.session_state["historia"].empty:
        st.info("Brak zarejestrowanych operacji w tej sesji.")
    else:
        historia_widok = st.session_state["historia"].iloc[::-1].reset_index(drop=True)
        st.dataframe(historia_widok, use_container_width=True, hide_index=True)

with zakladka_ruch:
    if st.session_state["historia"].empty:
        st.info("Ruch pojawi się po pierwszej dostawie lub wydaniu.")
    else:
        ruch = st.session_state["historia"].copy()
        ruch["ilosc"] = ruch["zmiana"].str.lstrip("+-").astype("int64")
        tabela_ruchu = ruch.pivot_table(
            index="nazwa",
            columns="operacja",
            values="ilosc",
            aggfunc="sum",
            fill_value=0,
        )
        st.bar_chart(tabela_ruchu, height=240, use_container_width=True)
