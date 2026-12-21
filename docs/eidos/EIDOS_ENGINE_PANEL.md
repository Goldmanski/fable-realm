# THE AION 10 · EIDOS ENGINE

W lokalnej instalacji zaloguj się na konto skonfigurowane w etapie 09 i otwórz TARS → DEV i wybierz **EIDOS ENGINE**. Panel pokazuje wersję silnika oraz stan pakietów i wykonanych aktualizacji tego katalogu roboczego.

## Pakiety i zgodność

Selektor pokazuje pakiety `update_*.eidos.json` z katalogu głównego oraz przykłady `*.eidos.json` z `docs/eidos/examples/`. Wybór uruchamia w pamięci tę samą walidację, której używa `eidos.py check`. Status READY oznacza, że plan przeszedł kontrolę na obecnych plikach. ALREADY APPLIED oznacza zgodność plików z deklarowanym wynikiem. CONFLICT obejmuje rozbieżność lub stan częściowy. Niższa wersja silnika, nieobsługiwany format i błędne dane mają osobne komunikaty. Wynik może się zmienić między otwarciami.

## Historia i kopie

Historia jest ograniczona do bieżącego katalogu roboczego. Z tabeli wybierz identyfikator wykonania w polu **Run details and backups**. Wiersze pokazują porównanie plików z manifestem, kontrolę SHA-256 kopii oraz stan archiwum pakietu. N/A przy kopii oznacza operację bez pliku źródłowego do skopiowania. FAILED w archiwizacji odnotowuje wynik zapisu w momencie wykonania. **Archived package** w szczegółach podaje wynik bieżącej weryfikacji. Nieczytelne manifesty nie ukrywają historii poprawnych wykonań. Skopiowanie repozytorium do innej ścieżki daje oddzielną historię.

Panel ponownie sprawdza uprawnienie DEV przy każdym wykonaniu dialogu, również po wyborze pakietu lub uruchomienia. Odczytuje wyłącznie dozwolone źródła, pliki pakietów, własne manifesty i kopie. Nie tworzy katalogów, blokad, kopii, wpisów ani bazy SQLite. Apply oraz rollback pozostają dostępne z CLI.

## Próby izolowane

~~~powershell
python -B -m unittest discover -s tests -p test_eidos_engine_panel.py -v
python -B -m unittest discover -s tests -p test_developer_access.py -v
~~~

Testy porównują pakiet z CLI, uruchamiają apply i rollback wyłącznie w katalogu tymczasowym oraz porównują bajty, czasy modyfikacji i listę ścieżek przed i po odczytach. Obejmują też brak źródeł, uszkodzony manifest, obcy wpis, brak kopii oraz archiwum o zmienionej sumie.
