# Plan prac i odbiór EIDOS

[Projekt](EIDOS_PROJECT.md) · [Architektura](EIDOS_ARCHITECTURE.md) · [Kontrakty](EIDOS_CONTRACTS.md)

**00C · MVP v2.2, s. 47–48.** Oznaczenia poniżej należą do EIDOS. Osiem etapów MVP, siedem faz strategicznych i pięć etapów adaptacji TARS-a zachowują własną numerację. Nie przypisujemy terminów kalendarzowych.

## Stan prac

| Etap | Stan | Wynik |
|---|---|---|
| 00 · Audyt | VERIFIED | Rozpoznano szablon i archiwum. Porównano sześć dostaw, odtworzono wynik Journey w pamięci. |
| 00A · Codex | VERIFIED w próbie | Potwierdzono lokalne metadane. Aktywna integracja i kompletność danych pozostają otwarte w 07. |
| 00B · THE AION | VERIFIED w próbie | Zmapowano TARS, BIOS, konto i usage. Próby na atrapach nie zamykają odbioru z bazą i przeglądarką. |
| 00C · Dokumentacja | VERIFIED | Cztery powiązane dokumenty i sprawdzona instalacja. |
| 01 · Core | VERIFIED | [Version i check](EIDOS_CORE.md), cztery wyniki Journey Hover w kopii izolowanej i brak zapisu. |
| 01A · Punkt odniesienia | VERIFIED | [Import SQLite](EIDOS_BASELINE.md), wznowienie niepełnej linii, ponowienie i odmowa przy rozbieżności wejścia. |
| 02 · Preview | VERIFIED | [Diff i walidacja](EIDOS_CORE.md) potwierdzone dla Journey Hover i pakietu wieloplikowego. |
| 03 · Safe Apply | VERIFIED | [Zapis i wycofanie](EIDOS_APPLY.md) sprawdzone przy sukcesie, awarii częściowej, restarcie i konkurencji procesów. |
| 03A · Delivery Metrics | VERIFIED | [Porównanie dostawy](EIDOS_DELIVERY_METRICS.md) zapisuje jeden pomiar na wykonanie i metodę. Awaria SQLite pozostawia zastosowaną zmianę oraz archiwum. |
| 04 · History & Recovery | VERIFIED | [Historia i przywracanie](EIDOS_RECOVERY.md), odmowa po późniejszej edycji i diagnostyka przerwań na kopii izolowanej. |
| 05 · Praca z AI | VERIFIED | [Specyfikacja pakietu](EIDOS_PACKAGE_FORMAT.md) i trzy przykłady zgodne bajtowo ze starszym skryptem. |
| 06 · Raporty | VERIFIED | [Raporty SQLite](EIDOS_REPORTS.md) według okresu, kategorii i modelu, sprawdzone na znanych sumach i historii wycofań. |
| 07 · Codex App Server | VERIFIED częściowo | [Odczyt i utrata połączenia](EIDOS_CODEX_APP_SERVER.md). Rzeczywista sesja i limity Plus, odczyt szacunku i reset na atrapach. Proxy Desktop i kompakcja pozostają UNVERIFIED. |
| 08 · TARS User AI Analytics | VERIFIED dla widoku miesięcznego | [Zakładka i izolacja kont](EIDOS_TARS_USER_ANALYTICS.md). Historia okresów, projekty i dodatkowy podział operacji pozostają do rozwoju. |
| 09 · Developer Authorization | VERIFIED na atrapach | [Konfiguracja i próby odmowy](EIDOS_DEVELOPER_ACCESS.md). |
| 10 · EIDOS ENGINE | VERIFIED na izolowanej kopii | [Panel silnika](EIDOS_ENGINE_PANEL.md), zgodność pakietów, historia i kopie. |
| 11 · EIDOS ANALYTICS | VERIFIED na izolowanych danych | [Panel analityki DEV](EIDOS_ANALYTICS_PANEL.md), pomiary dostaw, tokeny według modelu i zapisane obserwacje limitów. |
| 12 · TARS Monitoring | VERIFIED na atrapach w zakresie podstawowym | [Status aktualizacji i progi limitów](EIDOS_TARS_MONITORING.md). Rekomendacje i przekazanie sesji pozostają do rozwoju. |
| 13 · Stabilizacja | VERIFIED dla pilotażu | Porównanie dostaw i [próba długiej ścieżki Windows](EIDOS_APPLY.md#długie-ścieżki-windows). Migracja czeka na decyzję właściciela. |

**Pilotaż:** [Instrukcja dostawy i odbioru](EIDOS_PILOT.md).

## Etapy i warunki przejścia

| Etap | Dostawa | Próba odbiorowa |
|---|---|---|
| 01 · Core | version i check, ścisły pakiet v1, root, polityka celów, replace i create, plan w pamięci | Journey daje cztery wyniki z tabeli niżej. Sprawdzić również dodanie pliku, brak rodzica i konflikt ostatniego celu. Zero zapisów. |
| 01A · Punkt odniesienia | Osobne polecenie lub jawny import metadanych do SQLite, zanim zmieni się sposób pracy | Wczytać tę samą próbkę dwa razy, uciąć ostatnią linię i dokończyć ją. Sumy i liczba tur pozostają poprawne. Check nadal nie tworzy bazy. |
| 02 · Preview | Lista celów, diff i walidacja wyników | Ten sam plan co check. Porównać bajty dla LF, CRLF, BOM, Unicode, braku ostatniej nowej linii, wielu plików i niepoprawnego Pythona. |
| 03 · Zapis | Apply, blokada, manifest, backup, publikacja, kontrola końcowa, automatyczne wycofanie i archiwizacja | Wymusić błędy z macierzy awarii. Zweryfikować zawartość wszystkich celów i kopii. Brak podwójnego apply. |
| 03A · Porównanie | Miary dostawy po sukcesie, wersjonowany wzorzec skryptu | Jedna dostawa daje jeden wynik. Utrata SQLite nie cofa zapisu. Ponowna archiwizacja nie generuje drugiego pomiaru. |
| 04 · Historia | history, show, rollback według run_id, diagnostyka przerwań | Sprawdzić obcy klon, zmieniony plik, uszkodzoną kopię i brak manifestu. Przywracanie zapisuje własną kopię. |
| 05 · Praca z AI | Po potwierdzeniu parsera wydać EIDOS_PACKAGE_FORMAT.md oraz przykłady dla Instant i Codexa | Prosta korekta, nowe źródło i pakiet wieloplikowy dają identyczne bajty jak sprawdzony skrypt. Brak poprawnych skrótów blokuje dostawę strict. |
| 06 · Raporty | Agregacje okresów, kategorii, modeli i metod | Ręcznie sprawdzić próbkę, zmianę dnia UTC, brak wartości, zero, ujemną oszczędność i wycofanie. Rozróżnić sumę ważoną od średniej procentów. |
| 07 · Integracja | Odczyt App Server, sesje i limity, ewentualne hooki | Porównać ze stanem klienta. Sprawdzić nową i otwartą sesję, kompakcję, reset, inne aktywności, odłączenie i brak zgody. Zachować pracę offline. |
| 08 · AI Analytics | Wspólna treść konta i terminala, filtr autora, historia i podział operacji | Sprawdzić dwa konta, pusty okres, niepełny rekord, projekt niedostępny, obrazy, strefę czasu i żadnych wywołań modelu przy odczycie. |
| 09 · Dostęp | Weryfikacja wewnętrznego ID i lokalnej konfiguracji po stronie serwera | Gość, zwykłe konto, DEV lokalnie i na produkcji. Sprawdzić cofnięcie dostępu, zmianę konta, świeżą sesję i dwie otwarte karty. |
| 10 · Panel silnika | Lokalny podgląd wersji, pakietów, zgodności, historii, kopii i problemów | Panel działa tylko dla DEV, nie uruchamia zapisów ani poleceń. Brak repozytorium lub niedostępna kopia ma czytelny stan. |
| 11 · Panel analityki | Widoki dostaw, modeli, limitów, niezawodności i historii | Pokazać datę próbki i metodę. Brak źródła, nieaktualny odczyt i niewystarczająca próba są rozróżnialne. |
| 12 · Monitoring | Oddzielny kanał, priorytety, progi, rekomendacje i przekazanie sesji | Jeden komunikat mimo rerun i zmiany projektu. Bez ingerencji w szkic. Krytyczny błąd widoczny także przy braku reakcji i wyciszeniu. |
| 13 · Stabilizacja | Raport testów, ograniczeń i gotowości do migracji | Odtworzyć czysty i zmieniony projekt oraz awarie. Porównać stare i nowe dostawy na identycznych kopiach. Udokumentować wynik przed decyzją właściciela. |

## Pierwszy test regresji · Journey Hover

Aktywna droga: `main.py` → `render_journey` → `src/fable_realm/ui/journey_page.py` → `read_ui_asset("journey_page.html")`. Cel to `src/fable_realm/ui/assets/interface/journey_page.html`. Poprawka stabilizuje miejsce opisu kafelka podczas zmiany widoczności. Zawiera pięć zastąpień, w tym zdjęcie animacji wysokości i marginesu oraz ograniczeń wysokości w wariantach specjalnych.

| Stan | Bajty | SHA-256 surowego pliku |
|---|---:|---|
| Przed, CRLF | 78 515 | `55743eeb0bda07620bba80d96621fbdb0022bf8c2adfd91bc2176d1728a441f6` |
| Po, CRLF | 78 387 | `ff2f851610d265ce86879007296feaac5fc760b1378e0185feeece418fc1dad1` |

Przygotować odrębny katalog testowy z wymaganymi znacznikami repozytorium. Kopię przed zmianą zidentyfikować po skrócie pod `%LOCALAPPDATA%/FableRealm/update-backups/update_the_aion_journey_hover-*/` z zachowaniem ścieżki celu i rozszerzenia .bak. Odczytać pięć par z EDITS w archiwalnym `update_the_aion_journey_hover.py` w update-scripts jako dane statyczne, bez wykonywania lub importowania skryptu. Zweryfikować obie sumy. W razie braku materiału oznaczyć próbę UNVERIFIED. Syntetyczny przypadek nie potwierdza zgodności historycznej.

| Wejście do check | Oczekiwany wynik |
|---|---|
| Oryginalna kopia | READY, 1 zmieniany plik, 5 jednoznacznych dopasowań, zgodny skrót wyniku |
| Wynik referencyjny | ALREADY APPLIED, 0 zmian |
| Jeden zmieniony bajt poza operacjami | CONFLICT, brak automatycznego dopasowania |
| Błędna deklaracja wyniku przy poprawnej bazie, wadliwy JSON albo wielokrotny kontekst | ERROR z przyczyną i ścieżką, bez treści pliku |

Przed i po każdym check porównać nazwy i skróty plików, katalogi kopii, archiwa oraz SQLite w przekierowanym środowisku testowym. Sprawdzić brak __pycache__, plików tymczasowych i locków. Oddzielny odbiór efektu w przeglądarce obejmuje przejście kursora nad kafelkami, widok dotykowy i zmniejszony ruch. Zgodność bajtów nie dowodzi stabilności animacji.

## Macierz awarii i regresji

| Przypadek | Oczekiwane zachowanie |
|---|---|
| Duplikat klucza JSON, nieznana operacja, alias ścieżki, junction, ścieżka UNC, próba zmiany polityki, przekroczenie limitu | Odmowa przed zapisem. Brak odczytu treści wykluczonego celu. |
| Dwa cele gotowe, ostatni w konflikcie lub już zastosowany | Całość zatrzymana. Dla stanu mieszanego PARTIAL_STATE. Brak kopii. |
| Dwa procesy lub edycja między preview i apply | Jedna blokada na kopię roboczą, ponowna weryfikacja. Późniejszy tekst pozostaje zachowany. |
| Uszkodzenie kopii, brak miejsca, odmowa publikacji pierwszego, środkowego albo ostatniego pliku | Bez publikacji przed kompletem kopii. Po częściowym zapisie cofnąć własne zmiany w odwrotnej kolejności. |
| Przerwanie między publikacją i aktualizacją dziennika | Porównać bajty z manifestem. Stan niejednoznaczny blokuje automatyczne nadpisanie. |
| Zewnętrzna zmiana po zapisie, przed rollbackiem | Zachować cudzy plik. Raport RECOVERY_REQUIRED wskazuje cele do decyzji. |
| Awaria archiwizacji po sukcesie | APPLIED i oddzielny błąd archiwum. Zachować pakiet źródłowy. Ponowić wyłącznie archiwizację. |
| Zmiana licznika w dół, duplikat, przesunięcie resetu o sekundę, luka źródła | Bez wartości ujemnych z odejmowania, fałszywego resetu i podwójnego alertu. |
| Zmiana karty, projektu i ponowne renderowanie dialogu | Brak przeniesienia szkicu, zdublowania żądań lub ujawnienia danych DEV. |

## Odbiór interfejsu i migracji

Sprawdzić Concept, Blueprint, Studio, Creative Studio, Reading Room i osobny Studio Initialization. Użyć krótkiej i długiej treści, okna 1099/1100 oraz 1280/1281 px i pełnego ekranu. Porównać krawędzie, nagłówek, scroll, Tab, hover, naciśnięcie, disabled, ograniczenie ruchu, szybki dwuklik, dialog i anulowanie. Powtórzyć po Refresh i Back. W BIOS sprawdzić Help, podgląd, zapis, anulowanie, domyślne wartości, stary JSON i błąd zapisu. Generowanie zastąpić atrapą. Liczba wywołań modelu przy otwarciu statystyk musi wynosić zero.

Raport etapu zawiera bazę i lokalne wyjątki, zakres zmian, próbę pozytywną, błąd, najbliższą regresję, oczekiwany oraz rzeczywisty wynik. Użyć PASS, FAIL, N/A z uzasadnieniem lub UNVERIFIED z brakującym dowodem. Przy niedostępnej integracji wskazać ryzyko i sposób powtórzenia. Test kodu, test z atrapami i test integracyjny raportować osobno.

Po odbiorze i decyzji właściciela zsynchronizować AGENTS.md, AGENTS_INSTANT.md i Custom Instructions. Dopiero wtedy zmienić domyślną dostawę na pakiety. Zachować starsze skrypty i ich archiwum. Pełny mechanizm adaptacyjny TARS-a, globalny ML i automatyczne sterowanie działaniami pozostają poza tym planem.
