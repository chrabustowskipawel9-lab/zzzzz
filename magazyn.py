from datetime import datetime
import random
import pandas as pd


DOMYSLNE_TOWARY = [
    "Paleta drewniana EUR",
    "Folia stretch czarna",
    "Karton klapowy 600x400",
    "Tasma pakowa akrylowa",
    "Etykieta logistyczna termiczna",
    "Naroznik ochronny tekturowy",
    "Zafoliowany zestaw zgrzewek",
]


def pusta_historia():
    return pd.DataFrame(
        {
            "czas": pd.Series(dtype="str"),
            "operacja": pd.Series(dtype="str"),
            "nazwa": pd.Series(dtype="str"),
            "zmiana": pd.Series(dtype="str"),
            "stan_po": pd.Series(dtype="int64"),
        }
    )


def generuj_towary(seed=42):
    rng = random.Random(seed)
    dane = []
    for nazwa in DOMYSLNE_TOWARY:
        dane.append({"nazwa": nazwa, "liczba": int(rng.randint(0, 30))})
    df = pd.DataFrame(dane, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype("str")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df, nazwa, n):
    nazwa_ok = str(nazwa).strip()
    if not nazwa_ok:
        raise ValueError("Nazwa towaru nie moze byc pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilosc musi byc liczba calkowita >= 1.")

    out = df.copy()
    out["liczba"] = out["liczba"].astype("int64")

    maska = out["nazwa"] == nazwa_ok
    if maska.any():
        stan_teraz = int(out.loc[maska, "liczba"].iloc[0])
        out.loc[maska, "liczba"] = stan_teraz + int(n)
        return out

    nowy = pd.DataFrame({"nazwa": [nazwa_ok], "liczba": [int(n)]})
    nowy["nazwa"] = nowy["nazwa"].astype("str")
    nowy["liczba"] = nowy["liczba"].astype("int64")

    if out.empty:
        return nowy.reset_index(drop=True)
    return pd.concat([out, nowy], ignore_index=True)


def wydanie(df, nazwa, n):
    nazwa_ok = str(nazwa).strip()
    if not nazwa_ok:
        raise ValueError("Nazwa towaru nie moze byc pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilosc musi byc liczba calkowita >= 1.")

    out = df.copy()
    out["liczba"] = out["liczba"].astype("int64")

    maska = out["nazwa"] == nazwa_ok
    if not maska.any():
        raise ValueError(f"Towar '{nazwa_ok}' nie istnieje w magazynie.")

    stan_teraz = int(out.loc[maska, "liczba"].iloc[0])
    if int(n) > stan_teraz:
        raise ValueError(
            f"Za malo towaru '{nazwa_ok}': dostepne {stan_teraz} szt., proba wydania {n} szt."
        )

    out.loc[maska, "liczba"] = stan_teraz - int(n)
    return out


def rejestruj_operacje(historia_df, typ_operacji, nazwa, n, stan_po):
    if typ_operacji not in ("Dostawa", "Wydanie"):
        raise ValueError("Niepoprawny typ operacji.")
    nazwa_ok = str(nazwa).strip()
    if not nazwa_ok:
        raise ValueError("Nazwa towaru nie moze byc pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilosc musi byc liczba calkowita >= 1.")
    if not isinstance(stan_po, int) or isinstance(stan_po, bool) or stan_po < 0:
        raise ValueError("Stan po operacji musi byc >= 0.")

    out = historia_df.copy()
    znak = "+" if typ_operacji == "Dostawa" else "-"
    czas = datetime.now().strftime("%H:%M:%S")

    wpis = pd.DataFrame(
        {
            "czas": [czas],
            "operacja": [typ_operacji],
            "nazwa": [nazwa_ok],
            "zmiana": [f"{znak}{int(n)}"],
            "stan_po": [int(stan_po)],
        }
    )
    wpis["czas"] = wpis["czas"].astype("str")
    wpis["operacja"] = wpis["operacja"].astype("str")
    wpis["nazwa"] = wpis["nazwa"].astype("str")
    wpis["zmiana"] = wpis["zmiana"].astype("str")
    wpis["stan_po"] = wpis["stan_po"].astype("int64")

    if out.empty:
        return wpis.reset_index(drop=True)
    return pd.concat([out, wpis], ignore_index=True)


def filtruj_towary(df, szukaj="", tylko_zero=False, max_liczba=None):
    out = df.copy()
    out["liczba"] = out["liczba"].astype("int64")

    fraza = str(szukaj).strip().lower()
    if fraza:
        out = out[out["nazwa"].str.lower().str.contains(fraza, na=False)]

    if tylko_zero:
        out = out[out["liczba"] == 0]

    if max_liczba is not None:
        out = out[out["liczba"] <= int(max_liczba)]

    return out.reset_index(drop=True)
