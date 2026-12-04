# 📚 Archiwum Książek

Prosty program dla Windows do katalogowania własnej biblioteki. Dodajesz książki, wyszukujesz je, filtrujesz po statusie i śledzisz, co przeczytane, co w trakcie, a co wypożyczone. Dane trzymane są w zwykłym pliku JSON.

Napisany w Pythonie, interfejs w `tkinter`. Bez zewnętrznych bibliotek.

## Instalacja (najprościej)

Pobierz `ArchiwumKsiazek-Instalator.exe` i uruchom. Instalator:

- nie wymaga uprawnień administratora (instaluje do `%LOCALAPPDATA%\Programs\ArchiwumKsiazek`),
- ma polski kreator, dodaje skrót w menu Start i opcjonalnie na pulpicie,
- zapisuje twoje książki w `%LOCALAPPDATA%\ArchiwumKsiazek\ksiazki.json`.

## Uruchomienie ze źródeł

Wymagany Python 3 z `tkinter` (jest w standardowej instalacji dla Windows).

```bash
python archiwum_gui.py     # wersja okienkowa
python archiwum.py         # prosta wersja konsolowa (menu tekstowe)
```

Na Windows możesz też kliknąć `uruchom.bat`, który startuje okno bez konsoli.

Po uruchomieniu ze źródeł książki zapisują się w `ksiazki.json` obok programu.

## Możliwości

- dodawanie, edycja i usuwanie książek (tytuł, autor, rok, gatunek, status),
- statusy: *do przeczytania*, *czytam*, *przeczytana*, *wypożyczona*,
- data dodania zapisywana automatycznie,
- wyszukiwanie po tytule, autorze i gatunku oraz filtr statusu,
- sortowanie po kliknięciu nagłówka kolumny,
- zaznaczanie wielu książek i zbiorcza zmiana statusu lub usuwanie,
- bezpieczny zapis: plik tymczasowy i blokada chronią dane przed uszkodzeniem, także gdy uruchomisz program dwa razy.

### Skróty klawiszowe

| Skrót | Akcja |
|---|---|
| `Ctrl` + `N` | nowy, pusty formularz |
| `Ctrl` + `F` | przejście do wyszukiwania |
| `Ctrl` + `A` | zaznacz wszystkie widoczne wyniki |
| `Delete` | usuń zaznaczone (z potwierdzeniem) |
| `Ctrl` / `Shift` + klik | zaznaczanie wielu książek |

## Pliki

```
archiwum_gui.py                 program z interfejsem graficznym
archiwum.py                     wersja konsolowa
instalator.iss                  skrypt instalatora (Inno Setup)
ArchiwumKsiazek-Instalator.exe  gotowy instalator
archiwum.ico, logo.png          ikona i logo
uruchom.bat                     szybki start na Windows
ksiazki.json                    dane (lista książek)
```

## Budowanie instalatora

Skrypt `instalator.iss` pakuje zawartość folderu `dist\ArchiwumKsiazek` (zbudowaną z `archiwum_gui.py`, np. PyInstallerem) do instalatora za pomocą [Inno Setup](https://jrsoftware.org/isinfo.php).
