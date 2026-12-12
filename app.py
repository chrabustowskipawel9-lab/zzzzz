import streamlit as st

from magazyn import (
    filtruj_towary,
    generuj_towary,
    przyjecie,
    pusta_historia,
    rejestruj_operacje,
    wydanie,
)

st.set_page_config(page_title="Magazyn — dostawy i wydania")
st.title("Magazyn — dostawy i wydania")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = pusta_historia()

df_aktualny = st.session_state["towary"]
df_historia = st.session_state["historia"]
nazwy = df_aktualny["nazwa"].tolist()

# Formularz dostawy i wydania
with st.form("formularz_ruchu", clear_on_submit=False):
    st.subheader("Dostawa / Wydanie")
    tryb = st.radio("Towar", ["Z listy", "Ręcznie"], horizontal=True)

    if tryb == "Z listy" and nazwy:
        towar = st.selectbox("Wybierz towar", nazwy)
    else:
        towar = st.text_input("Wpisz nazwę towaru", placeholder="np. Folia bąbelkowa")

    ilosc = int(st.number_input("Ilość", min_value=1, step=1, value=1))
    operacja = st.selectbox("Operacja", ["Dostawa", "Wydanie"])
    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    try:
        nazwa_ok = towar.strip()
        if operacja == "Dostawa":
            nowy_df = przyjecie(df_aktualny, nazwa_ok, ilosc)
        else:
            nowy_df = wydanie(df_aktualny, nazwa_ok, ilosc)

        stan_po = int(nowy_df.loc[nowy_df["nazwa"] == nazwa_ok, "liczba"].iloc[0])
        st.session_state["towary"] = nowy_df
        st.session_state["historia"] = rejestruj_operacje(
            df_historia, operacja, nazwa_ok, ilosc, stan_po
        )
        st.rerun()
    except ValueError as err:
        st.error(str(err))

# Wyszukiwanie i filtrowanie towarów
st.subheader("Wyszukiwanie i filtry")
szukaj = st.text_input("Szukaj po nazwie", placeholder="np. paleta, folia, karton...")
tylko_zero = st.checkbox("Tylko towar z zerowym stanem (liczba == 0)")
uzyj_limitu = st.checkbox("Filtruj po maksymalnej ilości")
max_ilosc = (
    int(st.number_input("Maksymalna liczba sztuk", min_value=0, step=1, value=10))
    if uzyj_limitu
    else None
)

df_widok = filtruj_towary(
    st.session_state["towary"],
    szukaj=szukaj,
    tylko_zero=tylko_zero,
    max_liczba=max_ilosc,
)

# Wykres i tabela stanów
st.subheader("Wykres stanu towarów (szt.)")
if df_widok.empty:
    st.write("Brak towarów spełniających kryteria filtra.")
else:
    st.bar_chart(df_widok.set_index("nazwa")["liczba"])

st.subheader("Stan magazynowy")
st.dataframe(df_widok, use_container_width=True, hide_index=True)

# Wykres ruchu w sesji i historia operacji
st.subheader("Ruch w sesji (dostawy / wydania)")
if st.session_state["historia"].empty:
    st.write("Brak zarejestrowanych operacji w tej sesji.")
else:
    ruch = st.session_state["historia"].copy()
    ruch["ilosc"] = ruch["zmiana"].str.lstrip("+-").astype("int64")
    pivot = ruch.pivot_table(
        index="nazwa",
        columns="operacja",
        values="ilosc",
        aggfunc="sum",
        fill_value=0,
    )
    st.bar_chart(pivot)

    st.subheader("Historia operacji")
    historia_widok = st.session_state["historia"].iloc[::-1].reset_index(drop=True)
    st.dataframe(historia_widok, use_container_width=True, hide_index=True)
