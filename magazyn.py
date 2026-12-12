from __future__ import annotations

import random
import pandas as pd

DOMYSLNE_TOWARY: list[str] = [
    "Filtr oleju hydraulicznego",
    "Rolka prowadząca masztu",
    "Klocki hamulcowe osi przedniej",
    "Wąż hydrauliczny wysokiego ciśnienia",
    "Światło ostrzegawcze LED",
    "Szczotka węglowa silnika",
    "Uszczelniacz siłownika podnoszenia",
]


def _pusty_magazyn() -> pd.DataFrame:
    """Tworzy pusty DataFrame o wymaganej strukturze kolumn i typach."""
    return pd.DataFrame({"nazwa": pd.Series(dtype="str"), "liczba": pd.Series(dtype="int64")})


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy magazynu dla zadanego ziarna (seed)."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": int(rng.randint(0, 25))}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype("str")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan towaru o n sztuk na kopii DataFrame lub dopisuje nowy towar."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Ilość przyjęcia musi być liczbą całkowitą większą lub równą 1.")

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
    """Zmniejsza stan towaru o n sztuk na kopii DataFrame; przy stanie 0 wiersz pozostaje."""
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


def towary_ponizej_progu(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Dodatkowa funkcja: zwraca kopię pozycji ze stanem poniżej zadanego progu."""
    if not isinstance(prog, int) or isinstance(prog, bool) or prog < 0:
        raise ValueError("Próg musi być liczbą całkowitą nieujemną.")

    out = df.copy()
    out["liczba"] = out["liczba"].astype("int64")
    filtrowane = out[out["liczba"] < int(prog)].sort_values(
        by=["liczba", "nazwa"], ascending=[True, True]
    )
    return filtrowane.reset_index(drop=True)
