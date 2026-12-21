# EIDOS 01–02 · Core, Preflight i Preview

[Projekt](EIDOS_PROJECT.md) · [Plan prac](EIDOS_ROADMAP.md) · [Kontrakty](EIDOS_CONTRACTS.md) · [Bezpieczny zapis](EIDOS_APPLY.md)

EIDOS Engine 1.0.0 obsługuje format strict v1 oraz podgląd planu. Wymaga Pythona 3.11 lub nowszego i korzysta z biblioteki standardowej. Z katalogu głównego projektu uruchom:

```powershell
python eidos.py version
python eidos.py check docs/eidos/examples/journey_hover.eidos.json
python eidos.py preview docs/eidos/examples/journey_hover.eidos.json
```

Check porównuje surowe bajty wszystkich celów i liczy wynik w pamięci. Raportuje READY, ALREADY APPLIED, CONFLICT albo ERROR. Mieszany stan gotowych i zastosowanych celów daje CONFLICT / PARTIAL_STATE. Kody zakończenia to 0 przy zgodności, 3 przy konflikcie, 2 przy błędnej bazie strukturalnej, pakiecie lub wyniku oraz 1 przy awarii odczytu zgłoszonej przed planowaniem. Podsumowanie zawiera liczbę celów do edycji i dodania oraz liczbę sprawdzonych zastąpień. Oba polecenia wykonują ten sam plan bez zapisu.

Preview dodaje diff w formacie unified i oznacza pliki MODIFY oraz CREATE. Raport podaje kodowanie, BOM, końce linii, rozmiar i zakres sprawdzonej składni. Widok normalizuje CRLF do LF wyłącznie na potrzeby czytania. Znak braku końcowej nowej linii jest widoczny pod odpowiednią linią. Przy zmianie pustego pliku lub samych cech formatu raport może nie zawierać fragmentów tekstowych.

Diff wyświetla się dopiero po przejściu kontroli całego pakietu. Przy ALREADY APPLIED widoczny jest komunikat o braku zmian. Konflikt albo błąd pozostawia dostępny raport kontroli.

| Ograniczenie | Wartość |
|---|---:|
| Pakiet JSON UTF-8 | 2 MiB |
| Cele | 32 |
| Operacje łącznie, w tym create | 256 |
| Plik wejściowy i każdy wynik pośredni | 2 MiB |

Polityka dopuszcza wskazane pliki główne i pliki tekstowe z określonymi rozszerzeniami pod src/fable_realm, docs i tests. Dla tests/eidos dopuszcza tylko fixtures. Cele korzystają z prostych nazw ASCII i istniejącego katalogu nadrzędnego. Alias, dowiązanie, plik konfiguracji spoza listy i cel bez rodzica powodują odmowę. Reguła dotyczy lokalnej polityki EIDOS, którą można rozszerzyć podczas kolejnych etapów wraz z testem.

Przy jednolitym LF lub CRLF zastąpienia zachowują format wejścia, w tym BOM i końcówkę pliku. Pole create zawiera kompletną treść UTF-8. Check weryfikuje składnię Python, JSON i TOML. Dla pozostałych wspieranych formatów raportuje kontrolę tekstu. Wynik check potwierdza zgodność z pakietem i zakres raportowanych kontroli.

## Journey Hover

Pakiet zawiera pięć historycznych zastąpień, SHA-256 sprzed zmiany oraz SHA-256 końcowego pliku. Na obecnej wersji Journey, o ile bajty nadal odpowiadają wynikowi, check zwraca ALREADY APPLIED. Przed zmianą oczekiwany jest READY. Lokalna kopia o innych bajtach daje CONFLICT, także przy samym przepisaniu końców linii.

```powershell
python -B -m unittest discover -s tests/eidos -v
```

Test historyczny wymaga ścieżki do archiwalnego pliku .bak w zmiennej EIDOS_JOURNEY_BASELINE. Procedura jej ustalenia jest w planie prac. Test sprawdza pakiet w katalogu tymczasowym na kopii potwierdzonej sumą kontrolną. Bez zmiennej uruchamia się pozostała macierz testów. Test efektu animacji wymaga przeglądarki.
