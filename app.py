import streamlit as st
import magazyn as mag


st.set_page_config(page_title="Magazyn - dostawy i wydania")
st.title("Magazyn - dostawy i wydania")

if "towary" not in st.session_state:
    st.session_state["towary"] = mag.generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = mag.pusta_historia()

df_aktualny = st.session_state["towary"]
df_historia = st.session_state["historia"]
nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz_ruchu", clear_on_submit=False):
    st.subheader("Dostawa / Wydanie")
    tryb = st.radio("Towar", ["Z listy", "Recznie"], horizontal=True)

    if tryb == "Z listy" and nazwy:
        towar = st.selectbox("Wybierz towar", nazwy)
    else:
        towar = st.text_input("Wpisz nazwe towaru")

    ilosc = int(st.number_input("Ilosc", min_value=1, step=1, value=1))
    operacja = st.selectbox("Operacja", ["Dostawa", "Wydanie"])
    zatwierdz = st.form_submit_button("Zatwierdz")

if zatwierdz:
    try:
        nazwa_ok = towar.strip()
        if operacja == "Dostawa":
            nowy_df = mag.przyjecie(df_aktualny, nazwa_ok, ilosc)
        else:
            nowy_df = mag.wydanie(df_aktualny, nazwa_ok, ilosc)

        stan_po = int(nowy_df.loc[nowy_df["nazwa"] == nazwa_ok, "liczba"].iloc[0])
        st.session_state["towary"] = nowy_df
        st.session_state["historia"] = mag.rejestruj_operacje(
            df_historia, operacja, nazwa_ok, ilosc, stan_po
        )
        st.rerun()
    except ValueError as err:
        st.error(str(err))

st.subheader("Wyszukiwanie i filtry")
szukaj = st.text_input("Szukaj po nazwie")
tylko_zero = st.checkbox("Tylko towar z zerowym stanem (liczba == 0)")
uzyj_limitu = st.checkbox("Filtruj po maksymalnej ilosci")
max_ilosc = (
    int(st.number_input("Maksymalna liczba sztuk", min_value=0, step=1, value=10))
    if uzyj_limitu
    else None
)

df_widok = mag.filtruj_towary(
    st.session_state["towary"],
    szukaj=szukaj,
    tylko_zero=tylko_zero,
    max_liczba=max_ilosc,
)

st.subheader("Wykres stanu towarow (szt.)")
if df_widok.empty:
    st.write("Brak towarow spelniajacych kryteria filtra.")
else:
    st.bar_chart(df_widok.set_index("nazwa")["liczba"])

st.subheader("Stan magazynowy")
st.dataframe(df_widok, use_container_width=True, hide_index=True)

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
