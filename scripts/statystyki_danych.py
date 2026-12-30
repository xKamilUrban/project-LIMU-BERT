#!/usr/bin/env python3
"""Statystyki zebranych nagran: liczba plikow, probek i czas dla kazdej aktywnosci.

Uzycie (w katalogu z danymi):
    python3 statystyki_danych.py                  # pliki *.csv, 50 Hz
    python3 statystyki_danych.py --hz 20          # inna czestotliwosc
    python3 statystyki_danych.py sciezka/do/data
"""
import argparse
import csv
import re
import sys
from pathlib import Path

NAZWY = {
    "jumping_jacks": "Pajacyki",
    "pushups": "Pompki",
    "sitting": "Siedzenie",
    "squats": "Przysiady",
    "standing": "Stanie",
    "walking": "Chodzenie",
}
WZORZEC = re.compile(r"^(.+)_\d{8}_\d{6}\.csv$")


def policz_probki(sciezka):
    """Liczba wierszy z danymi (bez naglowka i pustych wierszy)."""
    with open(sciezka, newline="", encoding="utf-8") as f:
        wiersze = [w for w in csv.reader(f) if w]
    if wiersze and "acc_x" in wiersze[0]:
        wiersze = wiersze[1:]
    return len(wiersze)


def main():
    p = argparse.ArgumentParser(description="Statystyki zebranych danych")
    p.add_argument("katalog", nargs="?", default=".")
    p.add_argument("--hz", type=float, default=50.0, help="czestotliwosc probkowania")
    args = p.parse_args()
    if args.hz <= 0:
        p.error("--hz musi byc wieksze od 0")

    wzor = "*.csv"  # pliki .csv.bak nie pasuja do wzorca
    dane = {}
    for plik in sorted(Path(args.katalog).glob(wzor)):
        m = WZORZEC.match(plik.name)
        if not m:
            print(f"Pominieto (inna nazwa): {plik.name}", file=sys.stderr)
            continue
        dane.setdefault(m.group(1), []).append((plik.name, policz_probki(plik)))

    if not dane:
        sys.exit("Nie znaleziono plikow z danymi.")

    print(f"\nPliki {wzor}, {args.hz:g} Hz\n")
    for etykieta, pliki in dane.items():
        print(etykieta)
        for nazwa, n in pliki:
            print(f"    {nazwa:<45} {n:>7} probek {n / args.hz:>8.1f} s")

    wiersze = [(NAZWY.get(e, e.replace("_", " ")), len(v), sum(n for _, n in v))
               for e, v in dane.items()]
    suma_plikow = sum(w[1] for w in wiersze)
    suma = sum(w[2] for w in wiersze)

    print(f"\n{'Aktywnosc':<16}{'Nagrania':>9}{'Probki':>10}{'Czas [min]':>12}{'Udzial':>9}")
    for nazwa, ile, n in wiersze + [("Razem", suma_plikow, suma)]:
        udzial = 100 * n / suma if suma else 0
        print(f"{nazwa:<16}{ile:>9}{n:>10}{n / args.hz / 60:>12.2f}{udzial:>8.1f}%")

    def liczba(x, miejsca):
        return f"{x:.{miejsca}f}".replace(".", "{,}")

    def wiersz_tex(nazwa, ile, n):
        udzial = 100 * n / suma if suma else 0
        return (f"    {nazwa} & {ile} & {n} & ${liczba(n / args.hz / 60, 2)}$ & "
                f"${liczba(udzial, 1)}$ \\\\")

    tex = [r"\begin{table}[htbp]",
           r"  \centering",
           r"  \caption{Zestawienie zebranych danych.}",
           r"  \label{tab:dane}",
           r"  \begin{tabular}{lrrrr}",
           r"    \hline",
           r"    Aktywność & Nagrania & Próbki & Czas [min] & Udział [\%] \\",
           r"    \hline"]
    tex += [wiersz_tex(*w) for w in wiersze]
    tex += [r"    \hline",
            wiersz_tex("Razem", suma_plikow, suma),
            r"    \hline",
            r"  \end{tabular}",
            r"\end{table}"]
    Path("tabela_dane.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
    print("\nZapisano tabele LaTeX: tabela_dane.tex")


if __name__ == "__main__":
    main()
