"""Archiwum Książek — interfejs graficzny korzystający z pliku ksiazki.json."""

import ctypes
import json
import os
import sys
import tkinter as tk
from ctypes import wintypes
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from tkinter import font, messagebox, ttk

def folder_danych():
    if getattr(sys, "frozen", False):
        appdata = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
        return Path(appdata) / "ArchiwumKsiazek"
    return Path(__file__).parent


PLIK = folder_danych() / "ksiazki.json"
LOGO = Path(__file__).with_name("logo.png")
IKONA = Path(__file__).with_name("archiwum.ico")
STATUSY = ("do przeczytania", "czytam", "przeczytana", "wypożyczona")
POLA = {"tytul": "Tytuł (wymagany)", "autor": "Autor", "rok": "Rok wydania", "gatunek": "Gatunek"}
NAGLOWKI = {
    "tytul": "Tytuł", "autor": "Autor", "rok": "Rok", "gatunek": "Gatunek",
    "status": "Status", "data_dodania": "Data dodania",
}
WSZYSTKIE_STATUSY = "Wszystkie statusy"

FOREST = "#19372d"
CAPTION_BG = "#142f26"
CAPTION_TEXT = "#f8f0df"
GOLD = "#b28a58"
ACCENT = "#23634d"
BG = "#f1eee7"
CARD = "#fffdf9"
TEXT = "#202d28"
MUTED = "#53645b"
LINE = "#dddcd2"
STATUS_KOLOR = {
    "przeczytana": "#e9f2e8",
    "czytam": "#faf0d9",
    "wypożyczona": "#f8ebe7",
}


INSTRUKCJA = (
    ("Dodawanie i edycja",
     "Wpisz tytuł i kliknij „Dodaj książkę”. Pozostałe pola są opcjonalne. "
     "Jeśli znasz rok wydania, wpisz go cyframi. Data dodania zapisuje się automatycznie. "
     "Kreska oznacza brak daty. Aby edytować książkę, wybierz ją z listy i użyj „Zapisz zmiany”. "
     "Ctrl + N otwiera pusty formularz."),
    ("Wyszukiwanie i sortowanie",
     "W polu „Szukaj” (Ctrl + F) wpisz fragment tytułu, autora lub gatunku. "
     "Możesz też filtrować po statusie. „Resetuj” czyści oba filtry. "
     "Kliknij nagłówek kolumny, żeby posortować listę. Kolejne kliknięcie odwraca kierunek."),
    ("Zaznaczanie i zmiana statusu",
     "Ctrl + klik dodaje lub odznacza książkę, a Shift + klik zaznacza zakres. "
     "Ctrl + A zaznacza widoczne wyniki, gdy lista jest aktywna. "
     "Aby zmienić status kilku książek, wybierz nowy status i kliknij „Zmień status zaznaczonych”."),
    ("Usuwanie",
     "Zaznacz książki i kliknij „Usuń” lub naciśnij Delete, gdy lista jest aktywna. "
     "Program poprosi o potwierdzenie."),
)


def wczytaj():
    try:
        zawartosc = PLIK.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return []
    ksiazki = json.loads(zawartosc)
    if not isinstance(ksiazki, list):
        raise ValueError("Oczekiwano listy książek.")
    identyfikatory = set()
    for k in ksiazki:
        if not isinstance(k, dict) or type(k.get("id")) is not int or k["id"] in identyfikatory:
            raise ValueError("Nieprawidłowy lub powtórzony identyfikator książki.")
        if not all(isinstance(k.get(pole), str) for pole in ("tytul", "autor", "gatunek", "status")):
            raise ValueError("Nieprawidłowe dane książki.")
        if not isinstance(k.get("rok"), str) and type(k.get("rok")) is not int:
            raise ValueError("Nieprawidłowe pole roku wydania.")
        identyfikatory.add(k["id"])
    return ksiazki


def zapisz(ksiazki, poprzednie):
    PLIK.parent.mkdir(parents=True, exist_ok=True)
    # Wyłączny dostęp podczas sprawdzania i zastępowania pliku w drugiej instancji GUI.
    # Windows automatycznie usuwa blokadę również po awaryjnym zamknięciu programu.
    blokada = PLIK.with_suffix(".json.lock")
    automatyczne_usuwanie = getattr(os, "O_TEMPORARY", 0)
    uchwyt = os.open(blokada, os.O_CREAT | os.O_EXCL | os.O_RDWR | automatyczne_usuwanie)
    tymczasowy = None
    try:
        if wczytaj() != poprzednie:
            raise ValueError("Plik książek zmienił się od uruchomienia programu.")
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=PLIK.parent, prefix=f".{PLIK.name}.",
            suffix=".tmp", delete=False,
        ) as plik:
            tymczasowy = Path(plik.name)
            json.dump(ksiazki, plik, ensure_ascii=False, indent=2)
        tymczasowy.replace(PLIK)
    finally:
        os.close(uchwyt)
        if not automatyczne_usuwanie:
            blokada.unlink(missing_ok=True)
        if tymczasowy is not None:
            tymczasowy.unlink(missing_ok=True)


def liczba_roku(rok):
    tekst = str(rok).strip()
    if 1 <= len(tekst) <= 4 and tekst.isascii() and tekst.isdecimal() and int(tekst) > 0:
        return int(tekst)
    return None


def data_ksiazki(ksiazka):
    tekst = ksiazka.get("data_dodania")
    if isinstance(tekst, str):
        try:
            return date.fromisoformat(tekst)
        except ValueError:
            pass
    return None


def styl_paska_systemowego(zdarzenie):
    okno = zdarzenie.widget
    if not isinstance(okno, (tk.Tk, tk.Toplevel)):
        return

    try:
        ustaw_atrybut = ctypes.WinDLL("dwmapi").DwmSetWindowAttribute
    except (OSError, AttributeError):
        return
    ustaw_atrybut.argtypes = (wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)
    ustaw_atrybut.restype = ctypes.c_long
    uchwyt = int(okno.wm_frame(), 0)

    def ustaw(numer, wartosc):
        dane = ctypes.c_uint32(wartosc)
        return ustaw_atrybut(uchwyt, numer, ctypes.byref(dane), ctypes.sizeof(dane))

    if ustaw(20, 1) != 0:  # DWMWA_USE_IMMERSIVE_DARK_MODE
        ustaw(19, 1)  # Numer tego atrybutu we wcześniejszych wydaniach Windows 10.
    for numer, kolor in (
        (34, "#496553"),  # DWMWA_BORDER_COLOR
        (35, CAPTION_BG),  # DWMWA_CAPTION_COLOR
        (36, CAPTION_TEXT),  # DWMWA_TEXT_COLOR
    ):
        r, g, b = bytes.fromhex(kolor[1:])
        ustaw(numer, r | (g << 8) | (b << 16))


def obszary_monitora(okno):
    """Zwraca granice monitora oraz obszar dostępny po odjęciu paska zadań."""
    domyslny = wintypes.RECT(0, 0, okno.winfo_screenwidth(), okno.winfo_screenheight())
    if sys.platform != "win32":
        return domyslny, domyslny

    class DaneMonitora(ctypes.Structure):
        _fields_ = (
            ("rozmiar", wintypes.DWORD), ("ekran", wintypes.RECT),
            ("obszar", wintypes.RECT), ("flagi", wintypes.DWORD),
        )

    windows = ctypes.WinDLL("user32")
    pobierz_monitor = windows.MonitorFromWindow
    pobierz_monitor.argtypes = (wintypes.HWND, wintypes.DWORD)
    pobierz_monitor.restype = wintypes.HANDLE
    dane_monitora = windows.GetMonitorInfoW
    dane_monitora.argtypes = (wintypes.HANDLE, ctypes.POINTER(DaneMonitora))
    dane_monitora.restype = wintypes.BOOL
    monitor = pobierz_monitor(int(okno.wm_frame(), 0), 2)  # MONITOR_DEFAULTTONEAREST
    dane = DaneMonitora(rozmiar=ctypes.sizeof(DaneMonitora))
    if monitor and dane_monitora(monitor, ctypes.byref(dane)):
        return dane.ekran, dane.obszar
    return domyslny, domyslny


def pokaz_na_srodku(okno, ekran, obszar):
    def pozycja(szerokosc, wysokosc):
        x = (ekran.left + ekran.right - szerokosc) // 2
        y = (ekran.top + ekran.bottom - wysokosc) // 2
        return (max(obszar.left, min(x, obszar.right - szerokosc)),
                max(obszar.top, min(y, obszar.bottom - wysokosc)))

    okno.update_idletasks()
    x, y = pozycja(okno.winfo_reqwidth(), okno.winfo_reqheight())
    okno.geometry(f"+{x}+{y}")
    okno.deiconify()
    if sys.platform != "win32":
        return

    # Uwzględnij obramowanie i pasek tytułu po utworzeniu systemowego okna.
    okno.update_idletasks()
    windows = ctypes.WinDLL("user32")
    uchwyt = int(okno.wm_frame(), 0)
    pobierz_rame = windows.GetWindowRect
    pobierz_rame.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.RECT))
    pobierz_rame.restype = wintypes.BOOL
    rama = wintypes.RECT()
    if pobierz_rame(uchwyt, ctypes.byref(rama)):
        x, y = pozycja(rama.right - rama.left, rama.bottom - rama.top)
        ustaw_pozycje = windows.SetWindowPos
        ustaw_pozycje.argtypes = (wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                 ctypes.c_int, ctypes.c_int, wintypes.UINT)
        ustaw_pozycje.restype = wintypes.BOOL
        ustaw_pozycje(uchwyt, None, x, y, 0, 0, 0x15)  # NOSIZE | NOZORDER | NOACTIVATE


class Aplikacja(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Archiwum Książek")
        self.geometry("1180x720")
        self.minsize(900, 560)
        self.configure(bg=BG)
        self.wybor = None
        self.okno_instrukcji = None
        self.sortuj_po, self.malejaco = "tytul", False
        self.blad_odczytu = False
        try:
            self.ksiazki = wczytaj()
        except (OSError, ValueError):
            self.ksiazki = []
            self.blad_odczytu = True

        self._styl()
        self._ustaw_ikone()
        self._naglowek()
        self._korpus()
        self.odswiez()
        self.bind("<Control-f>", self._skup_wyszukiwanie)
        self.bind("<Control-n>", self._nowa_ze_skrotu)
        if self.blad_odczytu:
            messagebox.showerror(
                "Nie można odczytać biblioteki",
                f"Nie udało się odczytać pliku {PLIK.name}. Zapis jest zablokowany. "
                "Sprawdź, czy plik jest dostępny i poprawny, a następnie uruchom program ponownie.",
                parent=self,
            )

    def _styl(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=("Segoe UI", 10), background=BG, foreground=TEXT)
        s.configure("Card.TFrame", background=CARD)
        s.configure("Panel.TFrame", background=CARD, bordercolor=LINE, borderwidth=1, relief="solid")
        s.configure("Card.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 9))
        s.configure("Field.TLabel", background=CARD, foreground=TEXT, font=("Segoe UI", 9, "bold"))
        s.configure("H.TLabel", background=CARD, foreground=FOREST, font=("Georgia", 16))
        s.configure("Count.TLabel", background=CARD, foreground=ACCENT, font=("Georgia", 19))
        for styl in ("TEntry", "TCombobox"):
            s.configure(styl, padding=(7, 5), fieldbackground="#ffffff", bordercolor=LINE,
                        lightcolor=LINE, darkcolor=LINE)
            s.map(styl, bordercolor=[("focus", ACCENT)], fieldbackground=[("readonly", "#ffffff")])
        tekst_wiersza = font.Font(root=self, family="Segoe UI", size=10)
        wysokosc_wiersza = max(37, tekst_wiersza.metrics("linespace") + 16)
        s.configure("Treeview", rowheight=wysokosc_wiersza, background=CARD, fieldbackground=CARD,
                    borderwidth=0, font=("Segoe UI", 10))
        s.configure("Treeview.Heading", background="#e9eee7", foreground=FOREST,
                    font=("Segoe UI", 9, "bold"), padding=(7, 8), relief="flat")
        s.map("Treeview.Heading", background=[("active", "#dce8df")])
        s.map("Treeview", background=[("selected", "#cde5d7")], foreground=[("selected", FOREST)])
        s.configure("TScrollbar", background="#e1e4dc", troughcolor=CARD, bordercolor=CARD,
                    lightcolor=CARD, darkcolor=CARD, arrowsize=11)
        s.map("TScrollbar", background=[("active", "#bdc9bf")])

        for nazwa, tlo, tekst, aktywne in (
            ("Primary", ACCENT, "#ffffff", "#194d3b"),
            ("Header", "#294d3f", CAPTION_TEXT, "#365e4e"),
            ("Secondary", "#eceee7", TEXT, "#e0e6dc"),
            ("Danger", "#f7e9e5", "#8c322a", "#f2dbd5"),
        ):
            styl = f"{nazwa}.TButton"
            s.configure(styl, background=tlo, foreground=tekst, padding=(10, 7), borderwidth=1,
                        bordercolor=tlo, lightcolor=tlo, darkcolor=tlo, focuscolor=tekst)
            s.map(styl, background=[("disabled", "#f1f0eb"), ("pressed", aktywne), ("active", aktywne)],
                  bordercolor=[("disabled", "#f1f0eb"), ("focus", tekst)],
                  foreground=[("disabled", "#646960")])
        s.configure("Header.TButton", padding=(13, 8), font=("Segoe UI", 10, "bold"),
                    bordercolor="#527364", lightcolor="#527364", darkcolor="#527364")

    def _ustaw_ikone(self):
        try:
            self.logo = tk.PhotoImage(master=self, file=str(LOGO))
        except tk.TclError:
            self.logo = None
        if self.tk.call("tk", "windowingsystem") == "win32":
            self.bind("<Map>", styl_paska_systemowego)
            try:
                self.iconbitmap(str(IKONA))
                self.iconbitmap(default=str(IKONA))
                return
            except tk.TclError:
                pass
        if self.logo is not None:
            self.iconphoto(True, self.logo)

    def _naglowek(self):
        bar = tk.Frame(self, bg=FOREST)
        bar.pack(fill="x")
        podpis = tk.Frame(bar, bg=FOREST)
        podpis.pack(side="left", padx=20, pady=12)
        if self.logo is not None:
            tk.Label(podpis, image=self.logo, bg=FOREST, borderwidth=0).pack(side="left", padx=(0, 13))
        tk.Label(podpis, text="Archiwum Książek", bg=FOREST, fg=CAPTION_TEXT, borderwidth=0,
                 font=("Georgia", 24)).pack(side="left")
        ttk.Button(bar, text="ⓘ  Instrukcja", style="Header.TButton",
                   command=self.pokaz_instrukcje).pack(side="right", padx=20)
        tk.Frame(self, bg=GOLD, height=2).pack(fill="x")
        self.bind("<F1>", self.pokaz_instrukcje)

    def pokaz_instrukcje(self, _=None):
        if self.okno_instrukcji is not None and self.okno_instrukcji.winfo_exists():
            self.okno_instrukcji.lift()
            self.okno_instrukcji.focus_set()
            return

        ekran, obszar = obszary_monitora(self)
        okno = self.okno_instrukcji = tk.Toplevel(self, bg=BG)
        okno.withdraw()
        okno.title("Instrukcja obsługi")
        okno.transient(self)
        okno.resizable(False, False)
        if sys.platform == "win32":
            okno.bind("<Map>", styl_paska_systemowego)
        okno.bind("<Escape>", lambda _: okno.destroy())

        szerokosc = min(880, obszar.right - obszar.left - 44)
        szerokosc_tekstu = (szerokosc - 44) // 2 - 30
        skalowanie = float(self.tk.call("tk", "scaling"))
        rozmiar = max(11, min(round(10 * skalowanie), szerokosc_tekstu // 20,
                              (obszar.bottom - obszar.top) // 29))
        ttk.Label(okno, text="Instrukcja obsługi", foreground=FOREST,
                  font=("Georgia", -max(24, int(rozmiar * 1.6)))).pack(anchor="w", padx=16, pady=(16, 12))

        tresc = ttk.Frame(okno)
        tresc.pack(fill="both", expand=True, padx=16)
        tresc.columnconfigure((0, 1), weight=1, uniform="sekcje")
        for indeks, (temat, opis) in enumerate(INSTRUKCJA):
            wiersz, kolumna = divmod(indeks, 2)
            karta = ttk.Frame(tresc, style="Panel.TFrame", padding=(14, 12))
            karta.grid(row=wiersz, column=kolumna, sticky="nsew",
                       padx=(0, 6) if kolumna == 0 else (6, 0), pady=(0, 12))
            ttk.Label(karta, text=temat, style="Field.TLabel", wraplength=szerokosc_tekstu,
                      font=("Segoe UI", -rozmiar, "bold")).pack(anchor="w", pady=(0, 5))
            ttk.Label(karta, text=opis, style="Card.TLabel", foreground=TEXT,
                      font=("Segoe UI", -rozmiar), wraplength=szerokosc_tekstu,
                      justify="left").pack(anchor="w")

        zamknij = ttk.Button(okno, text="Zamknij", style="Primary.TButton", command=okno.destroy)
        zamknij.pack(anchor="e", padx=16, pady=(0, 14))
        pokaz_na_srodku(okno, ekran, obszar)
        zamknij.focus_set()

    def _korpus(self):
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=20, pady=16)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        podsumowanie = ttk.Frame(body)
        podsumowanie.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        self.liczniki = {}
        for indeks, (klucz, etykieta) in enumerate((
            ("razem", "W kolekcji"), ("do przeczytania", "Do przeczytania"),
            ("czytam", "W trakcie"), ("przeczytana", "Przeczytane"),
        )):
            podsumowanie.columnconfigure(indeks, weight=1, uniform="karty")
            karta = ttk.Frame(podsumowanie, style="Panel.TFrame", padding=(13, 6))
            karta.grid(row=0, column=indeks, sticky="ew", padx=(0, 10 if indeks < 3 else 0))
            licznik = ttk.Label(karta, style="Count.TLabel")
            licznik.pack(side="left", padx=(0, 10))
            ttk.Label(karta, text=etykieta, style="Card.TLabel").pack(side="left")
            self.liczniki[klucz] = licznik

        lewa = ttk.Frame(body, style="Panel.TFrame")
        lewa.grid(row=1, column=0, sticky="nsew", padx=(0, 14))
        self._lista(lewa)

        prawa = ttk.Frame(body, style="Panel.TFrame")
        prawa.grid(row=1, column=1, sticky="nsew")
        self._formularz(prawa)

    def _lista(self, karta):
        naglowek = ttk.Frame(karta, style="Card.TFrame")
        naglowek.pack(fill="x", padx=16, pady=(13, 8))
        ttk.Label(naglowek, text="Kolekcja", style="H.TLabel").pack(side="left")
        self.liczba_wynikow = ttk.Label(naglowek, style="Card.TLabel")
        self.liczba_wynikow.pack(side="right")

        pasek = ttk.Frame(karta, style="Card.TFrame")
        pasek.pack(fill="x", padx=16, pady=(0, 12))
        ttk.Label(pasek, text="Szukaj", style="Field.TLabel").pack(side="left", padx=(0, 7))
        self.szukaj = tk.StringVar()
        self.pole_szukaj = ttk.Entry(pasek, textvariable=self.szukaj, width=8)
        self.pole_szukaj.pack(side="left", fill="x", expand=True)
        self.filtr = ttk.Combobox(pasek, values=(WSZYSTKIE_STATUSY, *STATUSY), state="readonly", width=16)
        self.filtr.set(WSZYSTKIE_STATUSY)
        self.filtr.pack(side="left", padx=8)
        self.przycisk_resetuj = ttk.Button(pasek, text="Resetuj", style="Secondary.TButton",
                                          command=self._resetuj_filtry)
        self.przycisk_resetuj.pack(side="left")
        self.filtr.bind("<<ComboboxSelected>>", lambda _: self.odswiez())
        self.szukaj.trace_add("write", lambda *_: self.odswiez())

        ttk.Label(karta, text="Ctrl + klik  ·  wybór kilku książek      Ctrl + A  ·  wybór wyników",
                  style="Card.TLabel").pack(side="bottom", anchor="w", padx=16, pady=(8, 11))
        ramka = ttk.Frame(karta, style="Card.TFrame")
        ramka.pack(fill="both", expand=True, padx=16)
        ramka.columnconfigure(0, weight=1)
        ramka.rowconfigure(0, weight=1)
        self.drzewo = ttk.Treeview(ramka, columns=tuple(NAGLOWKI), show="headings", selectmode="extended")
        kolumny = {
            "tytul": (180, 90), "autor": (120, 63), "rok": (49, 42), "gatunek": (80, 57),
            "status": (117, 102), "data_dodania": (113, 104),
        }
        for klucz, (szerokosc, minimum) in kolumny.items():
            self.drzewo.heading(klucz, command=lambda c=klucz: self.sortuj(c),
                                anchor="center" if klucz in ("rok", "data_dodania") else "w")
            self.drzewo.column(klucz, width=szerokosc, minwidth=minimum,
                               anchor="center" if klucz in ("rok", "data_dodania") else "w")
        for status, kolor in STATUS_KOLOR.items():
            self.drzewo.tag_configure(status, background=kolor)
        self.drzewo.tag_configure("co_drugi", background="#f7f7f0")
        pion = ttk.Scrollbar(ramka, orient="vertical", command=self.drzewo.yview)
        poziom = ttk.Scrollbar(ramka, orient="horizontal", command=self.drzewo.xview)
        self.drzewo.grid(row=0, column=0, sticky="nsew")
        pion.grid(row=0, column=1, sticky="ns")
        poziom.grid(row=1, column=0, sticky="ew")
        ramka.columnconfigure(1, minsize=pion.winfo_reqwidth())
        self.drzewo.configure(
            yscrollcommand=lambda od, do: self._ustaw_pasek(pion, od, do),
            xscrollcommand=lambda od, do: self._ustaw_pasek(poziom, od, do),
        )
        self.drzewo.bind("<<TreeviewSelect>>", self.wybierz)
        self.drzewo.bind("<Control-a>", self.zaznacz_wszystko)
        self.drzewo.bind("<Delete>", lambda _: self.usun())

        self.pusty_stan = ttk.Frame(ramka, style="Card.TFrame")
        self.pusty_tytul = ttk.Label(self.pusty_stan, style="H.TLabel")
        self.pusty_tytul.pack(pady=(0, 6))
        self.pusty_opis = ttk.Label(self.pusty_stan, style="Card.TLabel", wraplength=290, justify="center")
        self.pusty_opis.pack()

    def _formularz(self, karta):
        self.tytul_formularza = ttk.Label(karta, style="H.TLabel")
        self.tytul_formularza.pack(anchor="w", padx=16, pady=(13, 8))
        self.etykieta_daty = ttk.Label(karta, style="Card.TLabel")

        akcje = ttk.Frame(karta, style="Card.TFrame")
        akcje.pack(side="bottom", fill="x", padx=16, pady=(8, 12))
        akcje.columnconfigure((0, 1), weight=1, uniform="akcje")
        self.komunikat = ttk.Label(akcje, style="Card.TLabel", wraplength=250)
        self.komunikat.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))
        self.akcja_glowna = ttk.Button(akcje, style="Primary.TButton")
        self.akcja_glowna.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        self.przycisk_nowa = ttk.Button(akcje, style="Secondary.TButton", command=self.wyczysc)
        self.przycisk_nowa.grid(row=2, column=0, sticky="ew", padx=(0, 4))
        self.przycisk_usun = ttk.Button(akcje, text="Usuń", style="Danger.TButton", command=self.usun)
        self.przycisk_usun.grid(row=2, column=1, sticky="ew", padx=(4, 0))

        obszar = self.ramka_pol = ttk.Frame(karta, style="Card.TFrame")
        obszar.pack(fill="both", expand=True, padx=(16, 8))
        obszar.columnconfigure(0, weight=1)
        obszar.rowconfigure(0, weight=1)
        przewijanie = ttk.Scrollbar(obszar, orient="vertical")
        self.obszar_pol = tk.Canvas(obszar, width=264, height=1, bg=CARD, highlightthickness=0,
                                    yscrollcommand=lambda od, do: self._ustaw_pasek(przewijanie, od, do))
        przewijanie.configure(command=self.obszar_pol.yview)
        przewijanie.grid(row=0, column=1, sticky="ns")
        obszar.columnconfigure(1, minsize=przewijanie.winfo_reqwidth())
        self.obszar_pol.grid(row=0, column=0, sticky="nsew")

        self.formularz = ttk.Frame(self.obszar_pol, style="Card.TFrame")
        okno_pol = self.obszar_pol.create_window(0, 0, window=self.formularz, anchor="nw")
        self.obszar_pol.bind("<Configure>", lambda e: self.obszar_pol.itemconfigure(okno_pol, width=e.width))
        self.formularz.bind("<Configure>", lambda _: self.obszar_pol.configure(scrollregion=self.obszar_pol.bbox("all")))

        self.pola = {}
        self.dane_ksiazki = ttk.Frame(self.formularz, style="Card.TFrame")
        self.dane_ksiazki.pack(fill="x")
        self.dane_ksiazki.columnconfigure(0, weight=1)
        self.dane_ksiazki.columnconfigure(1, weight=2)
        for klucz, (wiersz, kolumna, rozpietosc) in zip(POLA, ((0, 0, 2), (2, 0, 2), (4, 0, 1), (4, 1, 1))):
            odstep = (0, 8) if klucz == "rok" else 0
            ttk.Label(self.dane_ksiazki, text=POLA[klucz], style="Field.TLabel").grid(
                row=wiersz, column=kolumna, columnspan=rozpietosc, sticky="w", padx=odstep, pady=(0, 3))
            pole = ttk.Entry(self.dane_ksiazki, width=8)
            pole.grid(row=wiersz + 1, column=kolumna, columnspan=rozpietosc, sticky="ew",
                      padx=odstep, pady=(0, 8))
            self.pola[klucz] = pole
        self.etykieta_statusu = ttk.Label(self.formularz, style="Field.TLabel")
        self.etykieta_statusu.pack(anchor="w", pady=(0, 3))
        self.status = ttk.Combobox(self.formularz, values=STATUSY, state="readonly")
        self.status.pack(fill="x")
        self.status.bind("<<ComboboxSelected>>", self._stan_akcji)
        for element in (self.obszar_pol, self.formularz, *self.formularz.winfo_children(),
                        *self.dane_ksiazki.winfo_children()):
            element.bind("<MouseWheel>", self._przewin_pola)
        for pole in (*self.pola.values(), self.status):
            pole.bind("<FocusIn>", self._pokaz_pole)

    def _skup_wyszukiwanie(self, _=None):
        self.pole_szukaj.focus_set()
        self.pole_szukaj.select_range(0, "end")
        return "break"

    def _nowa_ze_skrotu(self, _=None):
        self.wyczysc()
        return "break"

    def _resetuj_filtry(self):
        self.filtr.set(WSZYSTKIE_STATUSY)
        self.szukaj.set("")
        self._skup_wyszukiwanie()

    @staticmethod
    def _ustaw_pasek(pasek, od, do):
        if float(od) <= 0 and float(do) >= 1:
            pasek.grid_remove()
        else:
            pasek.grid()
        pasek.set(od, do)

    def _pokaz_komunikat(self, tekst=""):
        self.komunikat.config(text=tekst)
        if tekst:
            self.komunikat.grid()
        else:
            self.komunikat.grid_remove()

    def _przewin_pola(self, zdarzenie):
        self.obszar_pol.yview_scroll(-1 if zdarzenie.delta > 0 else 1, "units")
        return "break"

    def _pokaz_pole(self, zdarzenie):
        pole = zdarzenie.widget
        obszar = self.obszar_pol
        _, _, _, wysokosc = obszar.bbox("all")
        gora = pole.winfo_rooty() - obszar.winfo_rooty()
        dol = gora + pole.winfo_height()
        if gora < 0:
            obszar.yview_moveto((obszar.canvasy(0) + gora) / wysokosc)
        elif dol > obszar.winfo_height():
            obszar.yview_moveto((obszar.canvasy(0) + dol - obszar.winfo_height()) / wysokosc)

    def odswiez(self):
        fraza = self.szukaj.get().strip().casefold()
        filtr = self.filtr.get()
        filtrowanie = bool(fraza) or filtr != WSZYSTKIE_STATUSY
        zaznaczone = self.drzewo.selection()
        fokus = self.drzewo.focus()
        self.drzewo.delete(*self.drzewo.get_children())
        wynik = [k for k in self.ksiazki
                 if fraza in f"{k['tytul']} {k['autor']} {k['gatunek']}".casefold()
                 and (filtr == WSZYSTKIE_STATUSY or k["status"] == filtr)]
        if self.sortuj_po in ("rok", "data_dodania"):
            kierunek = -1 if self.malejaco else 1

            def klucz_liczbowy(ksiazka):
                if self.sortuj_po == "rok":
                    wartosc = liczba_roku(ksiazka["rok"])
                else:
                    dodano = data_ksiazki(ksiazka)
                    wartosc = dodano.toordinal() if dodano else None
                return float("inf") if wartosc is None else wartosc * kierunek

            wynik.sort(key=klucz_liczbowy)
        else:
            wynik.sort(key=lambda k: k[self.sortuj_po].casefold(), reverse=self.malejaco)
        for klucz, etykieta in NAGLOWKI.items():
            if klucz == self.sortuj_po:
                etykieta += " ↓" if self.malejaco else " ↑"
            self.drzewo.heading(klucz, text=etykieta)
        for indeks, k in enumerate(wynik):
            dodano = data_ksiazki(k)
            tag = k["status"] if k["status"] in STATUS_KOLOR else ("co_drugi" if indeks % 2 else "")
            self.drzewo.insert(
                "", "end", iid=str(k["id"]), tags=(tag,) if tag else (),
                values=(k["tytul"], k["autor"], k["rok"], k["gatunek"], k["status"],
                        f"{dodano:%d.%m.%Y}" if dodano else "—"),
            )
        przywroc = [i for i in zaznaczone if self.drzewo.exists(i)]
        if przywroc:
            self.drzewo.selection_set(przywroc)
            self.drzewo.focus(fokus if fokus in przywroc else przywroc[0])
        self.wybierz()

        for klucz, licznik in self.liczniki.items():
            liczba = len(self.ksiazki) if klucz == "razem" else sum(k["status"] == klucz for k in self.ksiazki)
            licznik.config(text="—" if self.blad_odczytu else liczba)
        self.liczba_wynikow.config(text=f"Pokazano {len(wynik)} z {len(self.ksiazki)}" if filtrowanie else "")
        self.przycisk_resetuj.state(["!disabled" if self.szukaj.get() or filtrowanie else "disabled"])
        self._pokaz_pusty_stan(wynik)

    def _pokaz_pusty_stan(self, wynik):
        if wynik:
            self.pusty_stan.place_forget()
            return
        if self.blad_odczytu:
            tytul = "Nie udało się odczytać kolekcji"
            opis = "Zapis jest zablokowany. Sprawdź plik danych i uruchom program ponownie."
        elif self.ksiazki:
            tytul = "Brak wyników"
            opis = "Zmień wyszukiwanie lub zresetuj filtry."
        else:
            tytul = "Kolekcja jest pusta"
            opis = "Dodaj pierwszą książkę w formularzu obok."
        self.pusty_tytul.config(text=tytul)
        self.pusty_opis.config(text=opis)
        self.pusty_stan.place(relx=0.5, rely=0.48, anchor="center")

    def sortuj(self, kolumna):
        self.malejaco = self.sortuj_po == kolumna and not self.malejaco
        self.sortuj_po = kolumna
        self.odswiez()

    def wybierz(self, _=None):
        wybor = self.drzewo.selection()
        if wybor == self.wybor:
            return
        self.wybor = wybor
        self._pokaz_komunikat()
        self.etykieta_daty.pack_forget()
        self.obszar_pol.yview_moveto(0)

        if len(wybor) > 1:
            self.tytul_formularza.config(text=f"Zaznaczone książki ({len(wybor)})")
            self.dane_ksiazki.pack_forget()
            self.etykieta_statusu.config(text="Wybierz nowy status")
            self.status.set("")
            self.akcja_glowna.config(text="Zmień status zaznaczonych", command=self.zmien_status_zaznaczonych)
        else:
            k = next((k for k in self.ksiazki if str(k["id"]) in wybor), {})
            self.dane_ksiazki.pack(fill="x", before=self.etykieta_statusu)
            self.tytul_formularza.config(text="Edycja książki" if k else "Nowa książka")
            self.etykieta_statusu.config(text="Status")
            for klucz, pole in self.pola.items():
                pole.delete(0, "end")
                pole.insert(0, k.get(klucz, ""))
            self.status.set(k.get("status", STATUSY[0]))
            if k:
                dodano = data_ksiazki(k)
                self.etykieta_daty.config(text=f"Dodano {dodano:%d.%m.%Y}" if dodano else "Data dodania nieznana")
                self.etykieta_daty.pack(anchor="w", padx=16, pady=(0, 8), before=self.ramka_pol)
                self.akcja_glowna.config(text="Zapisz zmiany", command=self.zapisz_zmiany)
            else:
                self.akcja_glowna.config(text="Dodaj książkę", command=self.dodaj)
        self.przycisk_nowa.config(text="Nowa książka" if wybor else "Wyczyść")
        self._stan_akcji()

    def _stan_akcji(self, _=None):
        gotowy_status = len(self.wybor) < 2 or self.status.get() in STATUSY
        self.akcja_glowna.state(["!disabled" if gotowy_status and not self.blad_odczytu else "disabled"])
        self.przycisk_usun.state(["!disabled" if self.wybor and not self.blad_odczytu else "disabled"])

    def zaznacz_wszystko(self, _=None):
        self.drzewo.selection_set(self.drzewo.get_children())
        return "break"

    def wyczysc(self):
        self.drzewo.selection_remove(self.drzewo.selection())
        self.wybor = None
        self.wybierz()
        self.pola["tytul"].focus_set()

    def _dane(self, poprzedni_rok=""):
        dane = {k: pole.get().strip() for k, pole in self.pola.items()}
        if not dane["tytul"]:
            messagebox.showwarning("Brak tytułu", "Podaj tytuł książki.", parent=self)
            self.pola["tytul"].focus_set()
            return None
        rok = dane["rok"]
        if rok and rok != str(poprzedni_rok).strip() and liczba_roku(rok) is None:
            messagebox.showwarning("Nieprawidłowy rok", "Wpisz rok od 1 do 9999 lub zostaw pole puste.", parent=self)
            self.pola["rok"].focus_set()
            return None
        dane["status"] = self.status.get()
        return dane

    def _utrwal(self, ksiazki):
        if self.blad_odczytu:
            return False
        try:
            zapisz(ksiazki, self.ksiazki)
        except FileExistsError:
            messagebox.showerror("Nie zapisano zmian", "Inne okno zapisuje bibliotekę. Spróbuj ponownie.", parent=self)
            return False
        except ValueError:
            messagebox.showerror("Nie zapisano zmian",
                                 "Plik książek zmienił się lub jest uszkodzony. Uruchom program ponownie.",
                                 parent=self)
            return False
        except OSError:
            messagebox.showerror("Nie zapisano zmian",
                                 f"Nie można zapisać pliku {PLIK.name}. Sprawdź dostęp do folderu.",
                                 parent=self)
            return False
        self.ksiazki = ksiazki
        return True

    def dodaj(self):
        if self.drzewo.selection() or self.wybor != ():
            return
        dane = self._dane()
        if dane is not None:
            dane["id"] = max((k["id"] for k in self.ksiazki), default=0) + 1
            dane["data_dodania"] = date.today().isoformat()
            if self._utrwal([*self.ksiazki, dane]):
                self.wyczysc()
                self.odswiez()
                komunikat = "Dodano książkę."
                if not self.drzewo.exists(str(dane["id"])):
                    komunikat += " Aktualne filtry ją ukrywają."
                self._pokaz_komunikat(komunikat)

    def zapisz_zmiany(self):
        wybor = self.drzewo.selection()
        if len(wybor) != 1 or wybor != self.wybor:
            return
        identyfikator = int(wybor[0])
        ksiazka = next(k for k in self.ksiazki if k["id"] == identyfikator)
        dane = self._dane(ksiazka["rok"])
        if dane is not None and self._utrwal([
            {**k, **dane} if k["id"] == identyfikator else k for k in self.ksiazki
        ]):
            self.odswiez()
            self._pokaz_komunikat("Zapisano zmiany.")

    def zmien_status_zaznaczonych(self):
        wybor = self.drzewo.selection()
        status = self.status.get()
        if len(wybor) < 2 or wybor != self.wybor or status not in STATUSY:
            return
        zaznaczone = set(map(int, wybor))
        if self._utrwal([{**k, "status": status} if k["id"] in zaznaczone else k for k in self.ksiazki]):
            self.wybor = None
            self.odswiez()
            self._pokaz_komunikat("Zmieniono status zaznaczonych książek.")

    def usun(self):
        zaznaczone = set(map(int, self.drzewo.selection()))
        if not zaznaczone or self.blad_odczytu:
            return
        if len(zaznaczone) == 1:
            tytul = next(k["tytul"] for k in self.ksiazki if k["id"] in zaznaczone)
            pytanie = f"Czy usunąć książkę „{tytul}”?"
        else:
            pytanie = f"Czy usunąć zaznaczone książki ({len(zaznaczone)})?"
        if messagebox.askyesno("Usuń książki", pytanie, parent=self) and self._utrwal([
            k for k in self.ksiazki if k["id"] not in zaznaczone
        ]):
            self.odswiez()
            self._pokaz_komunikat("Usunięto zaznaczone pozycje.")


if __name__ == "__main__":
    Aplikacja().mainloop()
