# Kontrakty EIDOS

[Projekt](EIDOS_PROJECT.md) · [Architektura](EIDOS_ARCHITECTURE.md) · [Odbiór](EIDOS_ROADMAP.md)

**00C · MVP v2.2, s. 42–48 · PLANNED.** Poniżej opisano wymagania i roboczy zapis v1. Nazwy pól JSON, identyfikatory zdarzeń i kody wyjścia to propozycja do sprawdzenia w implementacji. Zasady działającego parsera, przykładów i pracy z modelami opisuje [specyfikacja pakietu strict v1](EIDOS_PACKAGE_FORMAT.md).

## 1. Pakiet strict

Nazwa robocza `update_<opis>.eidos.json`. Jeden dokument JSON UTF-8. Przykład syntetyczny dla testu parsera. W izolowanej kopii istnieje katalog tests/eidos/fixtures. Plik sample.txt zawiera wyłącznie bajt ASCII a, bez końcowej nowej linii. Wynik zawiera wyłącznie b. Dopuszczenie katalogu testowego wynika z lokalnej polityki testu.

```json
{
  "format": 1,
  "min_engine": "1.0.0",
  "id": "sample-edit",
  "name": "Replace test value",
  "description": "Change one fixture and add its expected output.",
  "category": "testing",
  "files": [
    {
      "path": "tests/eidos/fixtures/sample.txt",
      "before": "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb",
      "after": "3e23e8160039594a33894f6564e1b1348bbd7a0088d42c4acb73eeaed59c009d",
      "replace": [{"old": "a", "new": "b"}]
    },
    {
      "path": "tests/eidos/fixtures/expected.txt",
      "create": "b"
    }
  ]
}
```

| Pole | Warunek |
|---|---|
| format, min_engine | Obsługiwany numer formatu jako liczba całkowita i minimalna wersja silnika major.minor.patch. Porównanie numeryczne składowych. Brak zgodności zatrzymuje plan. |
| id, name, description, category | Niepuste teksty. ID opisuje logiczną zmianę i nigdy nie wyznacza ścieżki. Kategoria służy wyłącznie analizie, np. ui_animation, ui_layout, bugfix, feature, documentation, testing, tooling. |
| files | Niepusta lista różnych celów. Każdy ma path i dokładnie jeden wariant edycji. |
| before, after, replace | Dla istniejącego pliku dwa różne SHA-256 po 64 cyfry szesnastkowe oraz niepusta lista par old/new wykonywanych w podanej kolejności na bieżącym wyniku w pamięci. Old to niepusty tekst o jednym dopasowaniu. New może być pusty. |
| create | Pełny tekst UTF-8 nowego pliku w istniejącym katalogu. Zgodność porównywana bajtowo. Nie zezwala na zastąpienie dowolnego istniejącego pliku. |

Przed przetworzeniem odrzucić duplikaty kluczy, błędne typy, nieznane pola, wartości niefinitywne, nieobsługiwane wersje i pakiety przekraczające limity. Ustalić w 01 jawne limity bajtów, liczby plików, liczby operacji i rozmiaru wyniku z uwzględnieniem dużej próbki Homepage. Dla każdej granicy sprawdzić wartość dopuszczalną i pierwszą odrzuconą.

Pierwsza wersja dopuszcza zastąpienie i utworzenie. Wstawienie przed lub po fragmencie zachowuje go w new. Wycięcie fragmentu używa pustego new. Brak operacji usunięcia całego pliku, zmiany nazw, poleceń, wyrażeń regularnych, importów i pobierania danych. Jeśli model nie może policzyć skrótów z właściwych bajtów, zatrzymać przygotowanie i pozyskać zgodną bazę. Nie przechodzić automatycznie do dopasowania kontekstowego.

## 2. Kontrola celów i plan

1. Rozpoznać właściwą kopię po katalogu, znacznikach main.py i src/fable_realm oraz lokalnej polityce. Zgodność HEAD nie wystarcza. Przed odczytem treści zweryfikować pełną listę celów, ich rodziców i kanoniczne aliasy. Ścieżki pakietu są względne, z separatorem /.
2. Zezwalać tylko na jawnie dopuszczone obszary. Wykluczyć .git, sekrety, środowiska, konfigurację dostępu, eidos.py i sam silnik. Blokować segmenty nadrzędne, ścieżki dyskowe, UNC, ADS, nazwy urządzeń, końcowe kropki lub spacje, aliasy wielkości liter, symlinki, junctions i wielokrotne dowiązania. Sprawdzić również lokalizację kopii i archiwum. Odmówić przy niepewności.
3. Liczyć SHA-256 na surowych bajtach. Dla replace rozpoznać UTF-8, BOM i jednolite LF lub CRLF. Dostosować nowe linie fragmentów do pliku. Zachować pozostałe bajty i końcową nową linię, o ile operacja jej jawnie nie zmienia. Odmówić niejednoznacznego mieszania formatów. Nie formatować całego pliku.
4. Najpierw porównać wynik i bazę. Dla zgodnej bazy zastosować operacje, sprawdzić jednoznaczność również przy nakładających się wystąpieniach i zweryfikować after. Dla zgodnego wyniku nie powtarzać zastąpień. Przed zapisem sprawdzić wszystkie wyniki w pamięci.
5. Python sprawdzić przez compile bez wykonania, JSON przez ścisły parser, TOML przez tomllib. Dla HTML, CSS, JS, Markdown i SQL podać zakres kontroli tekstowej. Nie deklarować sprawdzenia składni, którego nie wykonano. Raport kontroli używa PASS, FAIL, SKIPPED z powodem lub N/A.

| Stan | Warunek | Skutek |
|---|---|---|
| READY | Wszystkie cele wymagają zmiany i przeszły kontrole | Możliwy podgląd lub oddzielny apply. |
| ALREADY APPLIED | Każdy cel odpowiada wynikowi | Bez ponownej publikacji, kopii i oszczędności. |
| CONFLICT | Inna baza, brak oczekiwanego pliku lub create z odmienną zawartością | Wskazać cel. Bez częściowego zapisu. |
| CONFLICT / PARTIAL_STATE | Część celów gotowa, część już zgodna z wynikiem | Zbadać dziennik i pochodzenie zmian. |
| ERROR | Błąd pakietu, polityki, odczytu, dopasowania na zgodnej bazie, wyniku lub składni | Zatrzymać operację. Nie ujawniać treści chronionych plików. |

Błąd blokujący ma pierwszeństwo przed konfliktem, konflikt przed gotowością. Raport zawiera ID, wersję, tryb, ścieżki dopuszczonych celów, liczby plików i zastąpień, kontrole oraz stan całości. Osobno pokazać faktycznie zapisane pliki, archiwizację i odzyskiwanie.

## 3. CLI i transakcja

```powershell
python eidos.py version
python eidos.py check update_journey_hover.eidos.json
python eidos.py preview update_journey_hover.eidos.json
python eidos.py apply update_journey_hover.eidos.json
python eidos.py history
python eidos.py show <run_id>
python eidos.py rollback <run_id>
```

Zastąpić <run_id> wartością z historii. Version, check, preview, history i show są tylko do odczytu. Check jest dry-run. Preview dodaje diff. Odmowa lub brak zmian nie tworzą katalogu kopii. Proponowane kody: 0 sukces lub brak wymaganej zmiany, 1 awaria techniczna, 2 błędne argumenty lub pakiet, 3 konflikt, 4 wymagane odzyskanie, 5 zastosowano z błędem archiwizacji.

**Tożsamość.** update_id określa logiczną zmianę, package_sha256 konkretne bajty pakietu, run_id pojedyncze wykonanie. Manifest wiąże je z lokalnym repozytorium i wersją silnika, czasem UTC, stanem, ścieżkami względnymi, rodzajem celu, skrótami wejścia i wyniku, lokalizacją kopii, stanem publikacji poszczególnych celów i statusem archiwizacji. Przy odczycie walidować manifest i ścieżki ponownie.

**Przebieg.** Po blokadzie ponownie sprawdzić bazę i zakończyć cały plan. Dla rzeczywistej zmiany utworzyć unikalny katalog i manifest PREPARED. Zapisać i zweryfikować wszystkie kopie przed pierwszą publikacją. Przygotować pliki obok celów. Stan APPLYING oznacza możliwy częściowy zapis. Tuż przed publikacją sprawdzić ponownie cel. Tworzyć bez nadpisania i podmieniać pojedyncze pliki atomowo, gdzie system na to pozwala. Zweryfikować zestaw końcowy przed APPLIED.

**Kompensacja.** Przy błędzie cofać tylko własne opublikowane wyniki w odwrotnej kolejności po porównaniu ich bajtów. Przywracać istniejące pliki z potwierdzonych kopii, usuwać wyłącznie identyczne nowe cele utworzone w tej próbie. Pełne wycofanie daje ROLLED_BACK. Brak dowodu lub niepełne wycofanie daje RECOVERY_REQUIRED i listę rozbieżności. Po przerwaniu rozróżnić wejście, wynik i obcy stan. Nie podejmować automatycznie nieodwracalnej decyzji.

**Archiwizacja.** PENDING, COMPLETED i FAILED są niezależne od wyniku zapisu. Po APPLIED skopiować pierwotny pakiet do unikalnego archiwum, porównać bajty i dopiero wtedy usunąć niezmieniony egzemplarz roboczy z dozwolonej lokalizacji. Przy awarii zachować źródło. Ponowienie dotyczy tylko zidentyfikowanego wykonania i tego samego pakietu.

**Przywrócenie historyczne.** Wybrać wykonanie przez run_id. Zweryfikować lokalną kopię projektu, komplet kopii i wszystkie bieżące wyniki. Późniejsza edycja choćby jednego celu blokuje całą próbę. Przywracanie to osobna transakcja ze wskazaniem pierwotnego run_id i kopią stanu sprzed przywrócenia. Nie zmienia historycznych odczytów zużycia AI.

## 4. EIDOS ANALYTICS

Roboczy model logiczny SQLite. Pola czasu w UTC, wyświetlanie ze strefą. Dla okresów używać początku włącznie i końca wyłącznie. Nieobecny licznik to NULL, zmierzona wartość zero pozostaje zerem.

| Tabela | Minimalne dane i relacje |
|---|---|
| ai_sessions | Lokalny klucz źródła i sesji, projekt, wersja klienta, czas. |
| ai_turns | Sesja i identyfikator tury, początek, koniec, czas wykonania i do pierwszego tokenu, wynik, metoda legacy lub EIDOS. |
| token_samples | Tura, źródło, unikalny klucz obserwacji, czas, model, effort, service tier, input, cache read/write, output, reasoning, total, flaga wliczenia reasoning, okno kontekstu. |
| usage_windows | Lokalny klucz okresu, zakres konta i limitu, długość w minutach, zaobserwowany termin resetu. Nie używać samego znacznika resetu jako klucza. |
| usage_snapshots | Okres, czas obserwacji, plan, źródło, procent zużycia, raportowany reset i jakość. |
| updates | run_id, update_id, skrót pakietu, wersja, projekt, kategoria, data, liczby celów i operacji, czas silnika, status. |
| update_turns | Unikalna para wykonanie i tura. Powiązanie wiele do wielu z informacją o pewności. Nie liczyć pełnej wspólnej tury kilka razy w sumie. |
| delivery_metrics | Jeden wynik dla wykonania i wersji metody. Bajty oraz tokeny obu reprezentacji, wzorzec skryptu, sposób serializacji, tokenizer i kodowanie. |
| system_events | Unikalny event_id, klucz deduplikacji, źródło, typ, czas, ważność, odbiorca i techniczne dane wyniku. |
| recommendations | Powiązanie ze zdarzeniem, kategoria, pewność, reakcja użytkownika, oczekiwana korzyść i obserwowany wynik, o ile dostępny. |

**Miary i pochodzenie**

- MEASURED to odczyt z podaniem źródła i czasu. CALCULATED to wynik jawnej formuły. ESTIMATED wymaga zakresu porównania, liczby obserwacji i niepewności. UNAVAILABLE oznacza brak podstaw do obliczeń. Stara próbka ma widoczny czas, bez oznaczenia „live”.
- Różnica dostawy = rozmiar wzorca minus rozmiar pakietu. Redukcja zbiorcza = 100 × (1 − suma rozmiarów pakietów / suma rozmiarów wzorców). Zerowy mianownik oznacza brak wskaźnika. Dla tokenów porównywać obie strony tym samym kodowaniem. Oddzielić faktyczny skrypt historyczny od symulacji tworzonej w pamięci.
- Uncached input = input − cached input. Przy wejściu dodatnim udział cache = cached input / input. Nie dodawać ponownie cache ani reasoning zawartego w output. Nie wyprowadzać total przy niepełnych licznikach. Dla większej liczby wywołań sumować tylko unikalne przyrosty. Czas tury, czas silnika i aktywna praca człowieka to osobne wielkości.
- Ostatni input / model_context_window jest przybliżeniem, nie pomiarem zajętości całej sesji. Zmiana czatu zależy też od ciągłości pracy, cache, kompakcji i kosztu przekazania. Rekomendacja modelu uwzględnia skuteczność i liczbę poprawek dla podobnych zadań.
- Pozostały procent = 100 − użyty procent dla pojedynczego okna. Krótszy reset nie zeruje tygodnia. Dwa okna mogą mierzyć tę samą aktywność. Nie sumować ich procentów. Porównywać zadania zakończone na 10 punktów procentowych w porównywalnych okresach. Odróżniać inne użycie konta, model, tryb, klasę zadania i metodę dostawy. Przeliczenie na dodatkowe minuty jest prognozą produktywności. Nie przedłuża okna.
- Oszczędności rejestrować po udanym apply. Bez ponownego naliczania przy check, preview, powtórnym imporcie i naprawie archiwum. Osobno oznaczać wycofane wyniki i błędy. Raport dzienny, tygodniowy i historyczny podaje metodę, model, operację oraz liczebność próby.

## 5. Widoki, tożsamość i zdarzenia

**AI ANALYTICS autora.** Konto i terminal korzystają z jednego odczytu dla wewnętrznego user_id. Widok kompaktowy pokazuje dzień, miesiąc, łącznie, wejście i wyjście. Widok pełny obejmuje Overview, Projects, Models, Operations, History i lokalne Insights, okresy 7 i 30 dni oraz własne daty. Odczyt na żądanie, jawne odświeżenie po operacji. Dla projektu ponownie sprawdzić właściciela przed ujawnieniem nazwy. Pokazywać brakujące liczniki i ograniczenia prób. Rozdzielić generate_scene_illustration, coloring_outline_generate i coloring_outline_redraw. Ustawienia classify_settings_intent należą do konta. Brak wszystkich liczników lub awaria zapisu może pozostawić lukę. Statystyki nie są fakturą.

**DEV.** Dozwolone wyłącznie przy jednoczesnym potwierdzeniu konta Google rozwiązanego do wewnętrznego ID, obecności ID na serwerowej liście i jawnym lokalnym włączeniu. Brak lub błąd konfiguracji oznacza odmowę. Powtarzać decyzję przy wejściu i przy każdym odczycie lub działaniu, także w rerun fragmentu. Wylogowanie w jednej karcie nie jest dowodem zamknięcia pozostałych. Sprawdzać cofnięcie dostępu. Nie przesyłać danych DEV do przeglądarki bez uprawnień. Panel nie ma komend zapisu.

**Monitoring.** Przykładowe typy to update.started, update.applied, update.conflict, rollback.incomplete, usage.threshold_reached, usage.limit_reset i session.handover_recommended. Zanim zostanie dobrana wypowiedź, sprawdzić uprawnienia odbiorcy, świeżość, ważność, wcześniejszą obsługę i wyciszenie. Klucz alertu obejmuje odbiorcę, rodzaj limitu, okres i próg. Po skoku pokazać tylko najwyższy osiągnięty próg, oznaczyć niższe jako rozstrzygnięte. Ponownie uzbroić po potwierdzonym resecie danego okresu.

| Zużycie okna | Reakcja podstawowa |
|---|---|
| poniżej 50% | Obserwacja bez przerywania pracy. |
| 50% | INFO, krótki stan. |
| 70% | ADVISORY, możliwa optymalizacja. |
| 85% | WARNING, zachować zasoby na walidację. |
| 95% | CRITICAL, zaproponować zabezpieczenie kontekstu. |
| 100% | Potwierdzić wyczerpanie, podać znany czas odnowienia. |

Niepełny rollback zawsze otrzymuje widoczny komunikat CRITICAL z opisem wymaganej decyzji. Bez humoru. Nie polegać na wyniku losowania. W zwykłych zdarzeniach zachować odrębne pule, pamięć i przerwę po żarcie. Initiative reguluje inicjowanie pomocy. Verbosity jest aspektem Talkativeness. Honesty nigdy nie zmienia faktów. Żadne ustawienie nie omija uprawnień.

Użytkownik może odroczyć sugestię, kontynuować rozmowę albo poprosić o przekazanie kontekstu. Podsumowanie zawiera cel, etap, decyzje, ścieżki, stan lokalny, testy, luki i następne zadanie. Pomija sekrety oraz reguły dostępne już w AGENTS i Custom Instructions. TARS nie przełącza modelu, sesji ani plików samodzielnie.
