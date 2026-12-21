# Architektura EIDOS

[Projekt](EIDOS_PROJECT.md) · [Plan prac](EIDOS_ROADMAP.md) · [Kontrakty](EIDOS_CONTRACTS.md)

**00C · MVP v2.2, s. 14, 41–46.** Poniższe komponenty EIDOS mają status PLANNED. Sekcja „Mapa istniejącego kodu” opisuje stan zastany. Ścieżki planowane wyznaczają odpowiedzialności. Moduły powstają wraz z pierwszym rzeczywistym użyciem.

## Granice systemów

```text
Model AI -> pakiet JSON -> lokalny CLI -> plan w pamięci -> decyzja autora
                               |                               |
                               |                       transakcja plików
                               |                         |           |
                               |                    repozytorium   manifest + kopie
                               |                                       |
                               +---- porównanie dostawy <---------------+
                                                 |
Wybrane metadane Codexa -> normalizacja -> SQLite EIDOS -> odczyt DEV
                                                               |
Google OIDC -> wewnętrzne ID -> uprawnienia lokalne --------> TARS
                        |
                        +-> AIUsageService -> PostgreSQL -> widok autora
```

Dane autora, obserwacje dewelopera i dziennik transakcji mają różnych właścicieli. Odzyskiwanie zależy od manifestu i kopii. Utrata SQLite może pozbawić raportów, ale nie może uniemożliwić przywrócenia kodu. Awaria aplikacji, konta czy sieci nie blokuje CLI. Produkcja powinna uruchamiać się bez katalogu narzędzi lokalnych.

## Silnik lokalny

Python 3.11+, standardowa biblioteka, bez importów Streamlit, SDK AI, sterownika PostgreSQL i modułów THE AION. CLI ma własną wersję niezależną od wydania produktu i wersji schematu pakietu. Brak obowiązkowej instalacji pip, usługi sieciowej i procesu w tle.

| Proponowana ścieżka | Odpowiedzialność |
|---|---|
| `eidos.py` | Punkt wejścia z katalogu repozytorium. Przed importami lokalnymi wyłącza zapis bytecode dla trybów tylko do odczytu. |
| `tools/eidos/__init__.py` | Wersja silnika, bez inicjalizacji usług i systemu plików. |
| `tools/eidos/cli.py` | argparse, komunikaty, diff przez difflib, kody zakończenia. |
| `tools/eidos/package.py` | Ścisły JSON, zgodność formatu i wersji, typy i ograniczenia. |
| `tools/eidos/repository.py` | Weryfikacja korzenia, dopuszczalnych celów i aliasów, bezpieczne odczyty i kontrola przed publikacją. |
| `tools/eidos/planner.py` | Jedna funkcja planująca dla check, preview i apply. Zwraca wyniki per plik i decyzję zbiorczą. |
| `tools/eidos/validation.py` | Kodowanie, końce linii, zgodność stanu końcowego, składnia obsługiwanych formatów. |
| `tools/eidos/transaction.py` | Blokada, kopie, przygotowanie i publikacja plików, kompensacja po błędzie. |
| `tools/eidos/history.py` | Trwały dziennik, archiwum, odczyt historii oraz plan kontrolowanego przywracania. |
| `tests/eidos/` | unittest, katalogi tymczasowe i atrapy. Oddzielić testy parsera, plików, awarii i integracji CLI. |

Plan zmiany przechowuje ścieżkę, rodzaj operacji, pierwotne bajty albo brak, wynik, skróty i wykonane kontrole. Nie zapisuje źródeł w logach. Preview wyświetla różnice na żądanie. Apply zawsze wczytuje stan ponownie. Nie wolno automatycznie podstawić nowej bazy pod wcześniej zaakceptowaną zmianę.

## Trwałość i odtwarzanie

Zachować korzeń `%LOCALAPPDATA%/FableRealm/` poza repozytorium. Wszystkie poniższe ścieżki są względem niego.

| Ścieżka | Zawartość i właściciel |
|---|---|
| `update-backups/<legacy-run>/` | Istniejące kopie skryptów. Bez migracji i wnioskowania o ich kompletności z samej nazwy. |
| `update-scripts/` | Dotychczasowe archiwum udanych skryptów. |
| `update-backups/eidos-<run_id>/manifest.json` | Stan transakcji, lista celów, powiązanie archiwum z uruchomieniem. |
| `update-backups/eidos-<run_id>/<path>.bak` | Wierne bajty istniejącego pliku, zachowana ścieżka względna. Nowy plik ma w manifeście stan „brak”. |
| `update-packages/eidos-<run_id>/` | Zweryfikowany oryginał pakietu, także gdy katalog roboczy jest na innym woluminie. |
| `eidos/analytics.db` | Baza SQLite dewelopera. Dziennik techniczny pozostaje niezależny. |

Blokada dotyczy jednej kopii roboczej. Dwa klony tego samego projektu mają odrębne tożsamości. Publikacja pojedynczego pliku z katalogu tymczasowego na tym samym woluminie ogranicza ryzyko niepełnego zapisu. Nie ma gwarancji atomowości całego zestawu ani wyłączności wobec zewnętrznego edytora. Dlatego zapis i przywracanie wymagają ponownej kontroli oraz raportowania niepewnego stanu.

Dziennik aktualizować przed skutkiem i po jego weryfikacji. Po przerwaniu porównać stan każdego pliku z wejściem i wynikiem. Szczegóły zawierają [kontrakty](EIDOS_CONTRACTS.md). Nie usuwać nieznanych plików tymczasowych ani dawnych kopii. Zasady retencji i przenoszenia repozytorium wymagają decyzji przed automatyzacją sprzątania.

## Analityka dewelopera

W `tools/eidos/analytics/` przewidujemy `database.py` i `schema.sql` dla SQLite, `metrics.py` dla obliczeń, `baseline.py` dla porównania ze skryptem i `reports.py` dla agregacji. Opcjonalny `tokenizer.py` ładuje dostępne lokalnie kodowanie. Nie instaluje zależności ani nie pobiera słowników podczas check lub apply.

1. Etap 01A zbiera punkt odniesienia starego workflow przed migracją. Przy wyborze sesji przechowywać wyłącznie minimalne dane techniczne. Brak aktywnego źródła oznaczać jawnie.
2. Adapter `codex/session_reader.py` odczytuje przyrost wybranych JSONL. Przechowuje identyfikator źródła, pozycję ostatniej kompletnej linii, dane kontrolne pliku i ostatnie liczniki. Sam czas modyfikacji jest zawodny. Ucięcie, przeniesienie, zmiana schematu lub reset liczników wymagają ponownego ustalenia ciągłości.
3. `codex/usage_collector.py` normalizuje zdarzenia. W jednej transakcji SQLite utrwala próbkę i pozycję źródła. `codex/usage_windows.py` grupuje okresy. Te same pomiary z dwóch adapterów mają jedno źródło nadrzędne, bez sumowania kopii.
4. Etap 07 weryfikuje oficjalny App Server. Kandydaci to `account/rateLimits/read`, `account/rateLimits/updated`, `account/usage/read`, `thread/tokenUsage/updated`, `thread/status/changed`, `turn/started`, `turn/completed` i element `contextCompaction`. Metoda konta może raportować cały zakres aktywności. Nie przypisywać tych sum automatycznie projektowi.
5. Opcjonalne hooki SessionStart, UserPromptSubmit i Stop mogą pomóc skojarzyć turę. Nie przechowywać zawartości poleceń. Przy braku jednoznacznego ID pozostawić brak powiązania. Sam identyfikator wątku nie wskazuje tury. Osobny klient i proces w tle wymagają osobnego potwierdzenia potrzeby.

Punkty odniesienia do ponownego sprawdzenia podczas 07: [protokół App Server](https://developers.openai.com/codex/app-server/), [Hooks](https://developers.openai.com/codex/hooks/), [zasady limitów](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits). Integracja nie czyta poświadczeń, wewnętrznych baz klienta ani plików innych sesji bez wyboru zakresu.

## Mapa istniejącego kodu · IMPLEMENTED

Ścieżki w tej tabeli są względem `src/fable_realm/`, poza głównym `main.py`.

| Wejście | Przepływ i warunek zachowania |
|---|---|
| `main.py`, `bootstrap.py` | resolve_account → initialize_personality → get_services → render_global_account → render_current_page. Usługi cache_resource nie przechowują bieżącego użytkownika ani projektu. |
| `ui/account_session.py`, `infrastructure/user_account_repository.py` | Google issuer i sub → upsert → wewnętrzne ID. Zmiana tożsamości czyści sesję i URL. Gość ma Home oraz Journey. |
| `ui/global_account.py`, `ui/account_usage_view.py` | ACCOUNT → AI USAGE otwiera dialog na żądanie. Zawartość oddzielić od dekoratora st.dialog. |
| `application/ai_usage_service.py`, `infrastructure/ai_usage_repository.py`, `domain/ai_usage_record.py` | Odczyt miesięczny w UTC i zapis dostępnych liczników. Właściciel z jawnego ID lub projektu. COALESCE nie sprawdza zgodności dwóch podanych ID. |
| `ui/coauthor_panel.py`, `ui/coauthor_terminal.py`, `ui/coauthor_workspace.py`, `ui/coauthor_runtime.py` | Nagłówek, wejście autora, obsługa jednokrotnej komendy, most BIOS i animacje. Współdzielone przez Concept, Blueprint, Studio, Creative Studio i Reading Room. |
| `ui/coauthor_setup.py`, `ui/assets/interface/coauthor_runtime/setup.js` | Fragment i formularz BIOS, request_id i sequence, podgląd i zapis. Klasyfikacja przez `application/coauthor_settings_intent.py` może uruchomić AI. |
| `ui/blueprint_confirmation.py`, `ui/coauthor_studio_entry_frontend/` | Własny BIOS, local_only i token wejścia. Tylko launch może rozpocząć generację. |
| `ai/coauthor_personalities.py`, `infrastructure/coauthor_preferences.py` | ContextVar i lokalny JSON profilu według skrótu konta. Podmiana atomowa, brak kontroli wersji między kartami. |
| `ai/coauthor_shuffle_bag.py`, `ai/coauthor_calibration.py`, `ai/coauthor_concept_reactions.py` | Pule według profilu i kategorii, eligible, weight, avoid, odroczenie humoru. Brak dopuszczalnej wypowiedzi może zwrócić None. |
| `ui/my_stories_navigation.py`, `ui/navigation.py`, `ui/creative_studio_page.py` | Wybrane przejścia czyszczą klucze poza account_*. Nie zmieniać tej ochrony w celu zachowania alertów. |

## Integracja z aplikacją · PLANNED

- **Autor.** Wydzielić wspólną treść statystyk z dialogu konta. Widok `ui/coauthor_analytics.py` wykorzysta ten sam serwis, a nie odrębne sumowanie. Otwierać lokalnie przed klasyfikatorem i formularzem opowieści. Nie otwierać dwóch dialogów naraz. Stan otwartego widoku należy do sesji.
- **DEV.** `application/developer_access_service.py` przyjmuje zweryfikowane ID i konfigurację serwera. Dopiero po autoryzacji `infrastructure/eidos_reader.py` udostępnia ograniczony odczyt dla `ui/coauthor_eidos_engine.py`, osadzonego w dialogu `ui/coauthor_developer_tools.py`. Panel korzysta z walidacji pakietu i funkcji odczytu historii CLI. `infrastructure/eidos_analytics_reader.py` i `ui/coauthor_eidos_analytics.py` udostępniają agregaty dostaw i tokenów oraz ostatnie zaimportowane obserwacje limitów. Odczyt używa współdzielonego połączenia SQLite w trybie read-only i nie pobiera danych z App Server. Żadnego uruchamiania poleceń z przeglądarki. Brak źródła nie tworzy pustej bazy.
- **Powiadomienia.** `application/coauthor_monitoring.py` wybiera statusy z manifestów i progi z importowanych limitów. `ui/coauthor_notifications.py` pokazuje komunikaty i historię DEV. `infrastructure/eidos_monitoring_repository.py` zapisuje deduplikację w oddzielnej lokalnej SQLite. `ai/coauthor_monitoring_reactions.py` i dobór wypowiedzi pozostają planowane.
- **BIOS.** Stary JSON z humor i honesty pozostaje czytelny. Przed rozszerzeniem sprawdzić limit 160 znaków commit_settings, wersję danych i konflikt równoległych ustawień. Preferencje DEV są lokalne i nie przyznają uprawnień. Kontrolki monitorowania wprowadzać niezależnie od globalnego uczenia.
- **Interfejs.** Sprawdzić nagłówek z długą ścieżką, wąską kolumnę, stan .bios-toggle, osobny komponent Studio Initialization, style final_story.html i reading_path.html. Zachować istniejące zegary animacji, wejście z klawiatury, ograniczenie ruchu oraz wewnętrzny scroll. Układ DEV może grupować dwa panele w jednym menu.
