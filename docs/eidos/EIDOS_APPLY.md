# EIDOS 03 · Safe Apply

[Core i podgląd](EIDOS_CORE.md) · [Plan prac](EIDOS_ROADMAP.md) · [Kontrakty](EIDOS_CONTRACTS.md) · [Pomiar dostawy](EIDOS_DELIVERY_METRICS.md)

Najpierw obejrzyj diff. Zapis uruchamia oddzielne polecenie z katalogu głównego projektu.

```powershell
python eidos.py preview update_nazwa.eidos.json
python eidos.py apply update_nazwa.eidos.json
```

Dane pakietu są wczytywane raz. Apply uzyskuje nieblokującą blokadę systemową dla tej kopii repozytorium i ponawia kontrolę wszystkich celów. Zmiana od poprzedniego preview zatrzymuje cały pakiet. Pozostawiony plik .lock jest uchwytem do blokady. System zwalnia blokadę po zakończeniu procesu.

| Etap zapisu | Odpowiedzialność |
|---|---|
| PREPARED | Utworzenie manifestu w unikalnym katalogu. Zapis i sprawdzenie pełnego kompletu kopii .bak. Dla nowych plików manifest zapisuje stan braku. |
| APPLYING | Przygotowanie zweryfikowanych plików tymczasowych obok celów. Ponowny odczyt przed każdą publikacją. Osobny zapis stanu przed i po publikacji każdego celu. |
| APPLIED | Komplet końcowych bajtów sprawdzony. Następnie osobna archiwizacja zweryfikowanej kopii pakietu. |
| ROLLED_BACK | Błąd przerwał próbę. Silnik wycofał własne publikacje w odwrotnej kolejności albo zatrzymał się przed pierwszą zmianą. Zachowuje kopie i manifest. |
| RECOVERY_REQUIRED | Dziennik wskazuje przerwanie procesu lub cele, których aktualnego stanu silnik nie może bezpiecznie przywrócić. Następne apply zostaje zablokowane dla tej kopii. |

Pliki są publikowane pojedynczo. Blokada koordynuje procesy EIDOS z tym samym katalogiem danych. Zewnętrzny edytor może zmienić plik między ostatnim odczytem i podmianą. Po wymuszonym zakończeniu procesu porównaj stan celów z manifestem i kopiami. Do odczytu stanu plików i cofnięcia zakończonych wykonań służą [historia i przywracanie](EIDOS_RECOVERY.md).

- Kopie i manifest trafiają do `%LOCALAPPDATA%/FableRealm/update-backups/<run_id>/`. Manifest zawiera identyfikator i ścieżkę repozytorium, wersję, czasy, ścieżki względne, sumy SHA-256 i status każdego celu.
- Archiwum trafia do `%LOCALAPPDATA%/FableRealm/update-packages/<run_id>/package.eidos.json`. Dopiero po potwierdzeniu kopii można usunąć ten sam niezmieniony roboczy `update_*.eidos.json` z katalogu głównego. Pakiety z innych lokalizacji, w tym przykłady, pozostają na miejscu.
- Kod 0 oznacza zapis albo zgodny wynik. Kod 1 oznacza awarię operacji, w tym pełne wycofanie. Kod 2 oznacza błąd danych lub kontroli. Kod 3 oznacza konflikt, także zajętą blokadę. Kod 4 wymaga odzyskania. Kod 5 oznacza osobny problem archiwizacji po poprawnym zapisie.
- Po błędzie archiwum można uruchomić apply z tym samym pakietem i tą samą kopią repozytorium. Silnik rozpoznaje zgodny wynik, podejmuje próbę archiwizacji dla pasującego dziennika i pomija nowe zapisy, gdy wynik już istnieje.

## Długie ścieżki Windows

EIDOS używa rozszerzonych ścieżek lokalnych dysków Windows przy operacjach na zweryfikowanych celach, blokadach, plikach roboczych, kopiach i archiwach. Identyfikator repozytorium i zapis ścieżek w manifestach korzystają z dotychczasowej postaci. Próba odtwarza ścieżkę kopii o długości 269 znaków i obejmuje apply, history, show, pomiar dostawy oraz rollback.

~~~powershell
python -B -m unittest discover -s tests/eidos -p test_windows_paths.py -v
~~~

## Odczyt długiej ścieżki archiwum

Po zainstalowaniu poprawki `update_eidos_archive_path.py` przekaż do `check` pełną ścieżkę z pola **Archive** w wyniku `show`. Na lokalnym dysku Windows polecenie obsługuje podaną ścieżkę bez ręcznego prefiksu.

~~~powershell
$archive = Read-Host 'Archive path from EIDOS show'
python .\eidos.py check $archive
~~~

`ALREADY APPLIED` oznacza zgodność z wynikami pakietu. Jeśli rollback odtworzył dokładną bazę, `check` zwróci `READY`.

~~~powershell
python -B -m unittest discover -s tests -p test_eidos_long_archive.py -v
~~~

## Próby izolowane

```powershell
python -B -m unittest discover -s tests/eidos -v
```

Testy wykorzystują oddzielny katalog repozytorium i przekierowany LOCALAPPDATA. Sprawdzają zapis edycji CRLF z BOM i dwóch nowych plików, kopie, archiwum, ponowienie, modyfikację po preview, odmowę po błędzie kopii, awarię po dwóch publikacjach, zachowanie obcej edycji, blokadę między procesami, nagłe zakończenie procesu oraz ponowienie archiwizacji. Osobne testy obejmują Journey Hover, preview i import Codexa.
