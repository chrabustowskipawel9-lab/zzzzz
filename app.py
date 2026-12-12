import streamlit as st

from magazyn import (
    generuj_towary,
    przyjecie,
    pusta_historia,
    rejestruj_operacje,
    wydanie,
)

st.title("Wykresy magazynu")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = pusta_historia()

df_aktualny = st.session_state["towary"]
df_historia = st.session_state["historia"]
nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz"):
    tryb = st.radio("Towar", ["Z listy", "Ręcznie"], horizontal=True)
    if tryb == "Z listy" and nazwy:
        towar = st.selectbox("Wybierz towar", nazwy)
    else:
        towar = st.text_input("Wpisz nazwę towaru")

    ilosc = int(st.number_input("Ilość", min_value=1, step=1, value=1))
    operacja = st.selectbox("Operacja", ["Dostawa", "Wydanie"])
    ok = st.form_submit_button("Zatwierdź")

if ok:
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

st.subheader("Stan towarów (szt.)")
st.bar_chart(st.session_state["towary"].set_index("nazwa")["liczba"])

st.subheader("Tabela stanów")
st.dataframe(st.session_state["towary"], hide_index=True)

st.subheader("Ruch w sesji (dostawy / wydania)")
if st.session_state["historia"].empty:
    st.write("Brak operacji w tej sesji.")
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
    st.dataframe(st.session_state["historia"], hide_index=True)
