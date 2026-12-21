# THE AION 11 · EIDOS ANALYTICS

W TARS → DEV wybierz **EIDOS ANALYTICS**. Panel otwiera istniejącą lokalną bazę SQLite w trybie odczytu. Daty **From** i **Until** ograniczają pomiary dostaw i tokeny w UTC. Początek wchodzi do przedziału, koniec jest wyłączony. Puste pole pozostawia daną granicę otwartą.

| Widok | Źródło i interpretacja |
|---|---|
| Delivery measurements | Dostawy dla identyfikatora bieżącego katalogu roboczego. Rozmiary JSON i symulowanego skryptu są grupowane według kategorii i metody. Różnica może być ujemna. Procent to różnica sum podzielona przez sumę rozmiarów skryptu. Historia wycofań opisuje stan wykonania i zachowuje pierwotny pomiar rozmiaru. |
| Codex tokens by model | Sumy dostępnych liczników z importu JSONL. Liczba próbek, liczba próbek z sumą, luki, resety i data ostatniej próbki pokazują pokrycie danych. Zero jest pomiarem. N/A oznacza brak pomiaru lub modelu. Zużycie cache i reasoning widnieje osobno. |
| Observed Codex limits | Najnowsza zapisana obserwacja dla każdej pary limitu i slotu z całej historii importu. Wiersze mają datę próbki i datę resetu z tej próbki. Po upłynięciu odnotowanego resetu panel oznacza tę informację i zachowuje wartość historyczną. Brakująca wartość pozostaje N/A. |

Stary schemat SQLite v1 zawiera tokeny i limity. Panel nie migruje bazy. Sekcja dostaw jest wtedy niedostępna. Brak bazy, pusty okres i błędny format bazy mają osobne komunikaty. Panel korzysta z zakresu projektu istniejącego importera. Tokeny i limity wiąże z zapisaną nazwą katalogu projektu. Wspólna lokalna baza może więc grupować importy różnych katalogów o tej samej nazwie. Dostawy mają ścisły identyfikator ścieżki repozytorium.

Źródłem limitów w tym panelu są próbki zapisane przez `import-codex`. Odczyt App Server z `codex-status` jest osobnym torem obserwacji. Panel nie przelicza bajtów na tokeny, nie odświeża limitu konta i nie prognozuje czasu pracy.

## Próby izolowane

~~~powershell
python -B -m unittest discover -s tests -p test_eidos_analytics_panel.py -v
python -B -m unittest discover -s tests -p test_developer_access.py -v
~~~

Próby pokrywają sumy według modelu, kategorię i metodę dostawy, granice UTC, ostatnią obserwację limitu, wykluczenie obcych wpisów, zero, częściowy rekord, pustą i brakującą bazę oraz zgodność ze schematem v1. Odczyty porównują bajty i czasy modyfikacji plików.
