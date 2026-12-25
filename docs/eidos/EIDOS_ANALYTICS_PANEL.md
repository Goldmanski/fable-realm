# THE AION 13G · EIDOS ANALYTICS

W TARS → DEV wybierz **EIDOS ANALYTICS**. Panel odczytuje bazę SQLite
w jednym spójnym odczycie. Zmiana filtra przechodzi przez istniejącą
autoryzację dialogu DEV.

Filtr obejmuje **Today**, **3 days**, **7 days**, **30 days** i **Custom**.
Pierwsze cztery warianty obejmują dzisiejszy dzień według strefy systemowej.
W zakresie własnym obie daty wchodzą do zakresu. Daty lokalne są zamieniane
na granice UTC przed odczytem bazy. EIDOS pokazuje faktyczne daty użyte
w danym odczycie.

| Widok | Źródło i znaczenie |
|---|---|
| Records and coverage | Łączna liczba wierszy bieżącego projektu i liczba jego wierszy w wybranym okresie. Rozwinięcie pokazuje rozbicie na tabele. Osobne liczniki pokazują próbki Codexa z sumą i dostawy z estymacją. |
| Estimated delivery savings | Porównanie już zapisanych estymacji 13E. Różnica wynika z sumy tokenów symulowanych skryptów i pakietów. Każda metoda oraz tokenizer mają osobny wiersz. |
| Codex tokens by model | Sumy dostępnych liczników z importu JSONL. Próbki, luki, resety i najnowsza próbka informują o pokryciu. Cache i rozumowanie pozostają widoczne osobno. |
| Reported EIDOS task usage | Dostępne liczniki raportowane dla wywołań rozpoczętych w danym okresie. Dla każdego wywołania panel bierze ostatni raport z tego okresu. Pokrycie pokazuje wywołania z zapisaną sumą. |
| Delivery byte measurements | Porównanie bajtów według kategorii i metody oraz stan historii wycofań. |
| Latest imported Codex limits | Najnowsza obserwacja każdej pary limitu i slotu z całej zaimportowanej historii. Sekcja podaje datę obserwacji i datę resetu z próbki. |

Raport Codexa i raport zużycia zadań mają osobne sumy, ponieważ mogą
opisywać te same operacje z różnych źródeł. Poziom pokrycia jest liczony
w ramach każdej kategorii. Zera pozostają zerami, a brakujące pomiary są
oznaczone jako brak danych. Starsze schematy pokazują dostępne sekcje
bez migracji bazy.

Tokeny i limity Codexa, dostawy, zadania i pomiary wywołań mają identyfikator
ścieżki repozytorium. Starsze sesje Codex bez potwierdzonej ścieżki pozostają
w bazie, ale nie są doliczane do raportów projektu. Ponowny import oryginalnego
JSONL weryfikuje powiązanie bez duplikacji liczników.

## Analytics 2.0 w oknie Windows

Zakładki Overview, Savings, Model usage i Validation korzystają z tego samego
odczytu. Savings pokazuje poszczególne dostawy, metodę, tokenizer, oba rozmiary
i różnicę. Brak porównania pozostaje N/A. Model usage rozdziela Codex,
ChatGPT i Claude, a pokrycie modeli porównuje dostępne raporty z liczbą
obserwowanych odpowiedzi. Validation pokazuje zdarzenia oraz osobno pokrycie
unikatowych zadań; brak wyniku nie oznacza odrzucenia. Sesje Codex bez zweryfikowanego workspace są wyłączone z sum projektu.
Raporty nie zmieniają schematu ani danych użytkownika.

## Próby izolowane

~~~powershell
python -B -m unittest discover -s tests -p test_eidos_analytics_panel.py -v
python -B -m unittest discover -s tests -p test_developer_access.py -v
~~~
