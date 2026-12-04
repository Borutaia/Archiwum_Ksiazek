"""Prosty program do archiwizacji książek.

Dane zapisywane są w pliku ksiazki.json obok programu.
Uruchomienie: python archiwum.py
"""
import json
from datetime import date
from pathlib import Path

PLIK = Path(__file__).with_name("ksiazki.json")


def wczytaj():
    if PLIK.exists():
        return json.loads(PLIK.read_text(encoding="utf-8"))
    return []


def zapisz(ksiazki):
    PLIK.write_text(json.dumps(ksiazki, ensure_ascii=False, indent=2), encoding="utf-8")


def pokaz(lista):
    if not lista:
        print("  (brak wyników)")
        return
    for k in lista:
        print(f"  [{k['id']}] {k['tytul']} — {k['autor']} ({k['rok']}) "
              f"| {k['gatunek']} | {k['status']}")


def dodaj(ksiazki):
    nowe_id = max((k["id"] for k in ksiazki), default=0) + 1
    ksiazki.append({
        "id": nowe_id,
        "data_dodania": date.today().isoformat(),
        "tytul": input("Tytuł: ").strip(),
        "autor": input("Autor: ").strip(),
        "rok": input("Rok wydania: ").strip(),
        "gatunek": input("Gatunek: ").strip(),
        "status": input("Status (przeczytana/do przeczytania/wypożyczona): ").strip() or "do przeczytania",
    })
    zapisz(ksiazki)
    print("Dodano.")


def szukaj(ksiazki):
    fraza = input("Szukaj (tytuł/autor/gatunek): ").strip().lower()
    pokaz([k for k in ksiazki
           if fraza in f"{k['tytul']} {k['autor']} {k['gatunek']}".lower()])


def usun(ksiazki):
    try:
        numer = int(input("ID książki do usunięcia: "))
    except ValueError:
        print("Nieprawidłowe ID.")
        return
    reszta = [k for k in ksiazki if k["id"] != numer]
    if len(reszta) == len(ksiazki):
        print("Nie znaleziono.")
        return
    ksiazki[:] = reszta
    zapisz(ksiazki)
    print("Usunięto.")


def zmien_status(ksiazki):
    try:
        numer = int(input("ID książki: "))
    except ValueError:
        print("Nieprawidłowe ID.")
        return
    for k in ksiazki:
        if k["id"] == numer:
            k["status"] = input("Nowy status: ").strip()
            zapisz(ksiazki)
            print("Zaktualizowano.")
            return
    print("Nie znaleziono.")


def main():
    ksiazki = wczytaj()
    menu = {
        "1": ("Pokaż wszystkie", lambda: pokaz(sorted(ksiazki, key=lambda k: k["tytul"].lower()))),
        "2": ("Dodaj książkę", lambda: dodaj(ksiazki)),
        "3": ("Szukaj", lambda: szukaj(ksiazki)),
        "4": ("Zmień status", lambda: zmien_status(ksiazki)),
        "5": ("Usuń książkę", lambda: usun(ksiazki)),
    }
    while True:
        print("\n=== Archiwum książek ===")
        for klucz, (opis, _) in menu.items():
            print(f"{klucz}. {opis}")
        print("0. Wyjście")
        wybor = input("Wybór: ").strip()
        if wybor == "0":
            break
        if wybor in menu:
            menu[wybor][1]()
        else:
            print("Nieznana opcja.")


if __name__ == "__main__":
    main()
