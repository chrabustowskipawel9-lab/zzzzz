from __future__ import annotations

from datetime import datetime
import random
import pandas as pd

DOMYSLNE_TOWARY: list[str] = [
    "Paleta drewniana EUR",
    "Folia stretch czarna",
    "Karton klapowy 600x400",
    "Taśma pakowa akrylowa",
    "Etykieta logistyczna termiczna",
    "Narożnik ochronny tekturowy",
    "Zafoliowany zestaw zgrzewek",
]


def pusta_historia() -> pd.DataFrame:
    """Tworzy pusty DataFrame historii operacji o wymaganych kolumnach."""
    return pd.DataFrame(
        {
            "czas": pd.Series(dtype="str"),
            "operacja": pd.Series(dtype="str"),
            "nazwa": pd.Series(dtype="str"),
            "zmiana": pd.Series(dtype="str"),
            "stan_po": pd.Series(dtype="int64"),
        }
    )


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy towarów dla zadanego ziarna (seed)."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": int(rng.randint(0, 30))}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype("str")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Realizuje dostawę: zwiększa stan o n sztuk na kopii DataFrame lub dopisuje nowy towar."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilość w dostawie musi być liczbą całkowitą większą lub równą 1.")

    out = df.copy()
    out["liczba"] = out["liczba"].astype("int64")

    maska = out["nazwa"] == nazwa_czyszczona
    if maska.any():
        obecny_stan = int(out.loc[maska, "liczba"].iloc[0])
        out.loc[maska, "liczba"] = obecny_stan + int(n)
        return out

    nowy_wiersz = pd.DataFrame(
        {"nazwa": [nazwa_czyszczona], "liczba": [int(n)]}
    )
    nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("str")
    nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")

    if out.empty:
        return nowy_wiersz.reset_index(drop=True)

    return pd.concat([out, nowy_wiersz], ignore_index=True)


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Realizuje wydanie: zmniejsza stan o n sztuk na kopii DataFrame; przy 0 wiersz zostaje."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilość wydania musi być liczbą całkowitą większą lub równą 1.")

    out = df.copy()
    out["liczba"] = out["liczba"].astype("int64")

    maska = out["nazwa"] == nazwa_czyszczona
    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    obecny_stan = int(out.loc[maska, "liczba"].iloc[0])
    if int(n) > obecny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {obecny_stan} szt., próba wydania {n} szt."
        )

    out.loc[maska, "liczba"] = obecny_stan - int(n)
    return out


def rejestruj_operacje(
    historia_df: pd.DataFrame,
    typ_operacji: str,
    nazwa: str,
    n: int,
    stan_po: int,
) -> pd.DataFrame:
    """Dopisuje wpis o wykonanej operacji na kopii DataFrame historii i zwraca nową tabelę."""
    if typ_operacji not in ("Dostawa", "Wydanie"):
        raise ValueError("Niepoprawny typ operacji. Dozwolone: 'Dostawa' lub 'Wydanie'.")

    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilość operacji musi być liczbą całkowitą większą lub równą 1.")
    if not isinstance(stan_po, int) or isinstance(stan_po, bool) or stan_po < 0:
        raise ValueError("Stan po operacji musi być liczbą całkowitą nieujemną.")

    out = historia_df.copy()
    znak = "+" if typ_operacji == "Dostawa" else "-"
    znacznik_czasu = datetime.now().strftime("%H:%M:%S")

    nowy_wpis = pd.DataFrame(
        {
            "czas": [znacznik_czasu],
            "operacja": [typ_operacji],
            "nazwa": [nazwa_czyszczona],
            "zmiana": [f"{znak}{int(n)}"],
            "stan_po": [int(stan_po)],
        }
    )
    nowy_wpis["czas"] = nowy_wpis["czas"].astype("str")
    nowy_wpis["operacja"] = nowy_wpis["operacja"].astype("str")
    nowy_wpis["nazwa"] = nowy_wpis["nazwa"].astype("str")
    nowy_wpis["zmiana"] = nowy_wpis["zmiana"].astype("str")
    nowy_wpis["stan_po"] = nowy_wpis["stan_po"].astype("int64")

    if out.empty:
        return nowy_wpis.reset_index(drop=True)

    return pd.concat([out, nowy_wpis], ignore_index=True)


def filtruj_towary(
    df: pd.DataFrame,
    szukaj: str = "",
    tylko_zero: bool = False,
    max_liczba: int |
