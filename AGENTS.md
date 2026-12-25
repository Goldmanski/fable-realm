# Fable Realm — instrukcja pracy agenta

**Wersja 1.68 · aktualizacja 2026-12-24 · audyt 2026-12-19 · Goldmanski/fable-realm · main**

Baza `378a440d8144b12d408eecc2f14ba5df78d3a722` zgodna z `origin/main` i zdalnym `refs/heads/main` podczas audytu. Źródłem jest lokalny working tree. Przed audytem zmieniono `src/fable_realm/ui/workspace_layout.py`, `src/fable_realm/ui/assets/interface/workspace/layout.html` i `src/fable_realm/ui/assets/interface/app/fullscreen.html`. Poza indeksem były też kopie i skrypty aktualizacji Studio 02a–02c2. Chroń je.

Cel dokumentu to bezpieczne, małe aktualizacje interaktywnego narzędzia do tworzenia i prezentacji historii z AI, również przy ograniczonym kontekście.

## 1. Środowisko & Stack Technologiczny

### Szybki start przed każdą zmianą

**Sprawdź kompletność kontekstu.** Ostatnia linia pełnego pliku to komentarz HTML ze znacznikiem `KONIEC FR-1.68`. Gdy widzisz tylko początek, doczytaj wybraną regułę i §6–7 z pliku lub poproś o odpowiednie fragmenty. Dla Codexa obowiązuje tryb dostawy opisany w §6. Bez wyraźnego polecenia nie wykonuj commitów ani pushów.

**Przed edycją.** Sprawdź, czy rozwiązanie już istnieje, także we wspólnym komponencie. Jeśli tak, ustal, kiedy zawodzi, zanim dodasz drugi mechanizm. Sprawdź, czy pracujesz na tej samej wersji źródeł co autor. Nawet przy zgodnym HEAD kopia w chmurze może nie zawierać lokalnych zmian. Dla uchwytu i układu sprawdź obecność `DRAWER_HANDLE_VARIANTS`, `.fable-drawer-gold` oraz `installDrawerHandle` w trzech plikach wskazanych na początku. Jeśli któregoś elementu brakuje, ustal zakres różnic przed użyciem UI-04. Zmiany w plikach, których nie dotyczy zadanie, pozostaw w spokoju.

**Skrót dla małego kontekstu.** Odszukaj w §2 wiersz zadania i definicję wskazanej reguły. Jeśli zmiana obejmuje więcej warstw, połącz odpowiednie kontrole. Zawsze chroń własność projektu, akceptację autora i rozliczenie AI. Nie uruchamiaj płatnej generacji ani operacji na rzeczywistych danych podczas testów. Przed dostawą odczytaj dobór testów i zasady dostawy i DOC-01 w §6 oraz checklistę z §7.

1. Zapisz oczekiwany wynik w jednym zdaniu. Wymień zachowania, które mają pozostać bez zmian. Ustal dostęp do kodu według tabeli poniżej.
2. Znajdź zadanie w §2. Otwórz wskazane źródło, jego wywołania i testy. Sprawdź kontrakty §3, dla widoku także §5. Zakres lektury może być szerszy niż zakres zmiany.
3. Ustal, czy odpowiedzialność jest lokalna, współdzielona czy globalna. Przy zmianie kontraktu wylicz wszystkich konsumentów. Jeżeli wystarcza wariant lub istniejący parametr, użyj go.
4. Wykonaj najmniejszy spójny etap. Sprawdź przypadek poprawny, odmowę lub błąd i najbliższy scenariusz regresji. Dostarcz wynik według §6.

**ITER-01 · Samodzielna dekompozycja i blokady.** Jeśli zadanie przekracza możliwości jednej iteracji, samodzielnie podziel je na niezależnie sprawdzalne i odwracalne etapy. Dostarcz pierwszy bezpieczny, działający etap zamiast kończyć na planie. Przy regresji lub blokadzie ustal przyczynę, zweryfikuj hipotezę najmniejszym testem, przygotuj minimalną poprawkę i ponów właściwe kontrole. Gdy potrzebujesz lokalnej obserwacji, podaj jedno konkretne polecenie lub test, oczekiwany wynik i dalsze kroki. Nie zgaduj, nie obchodź zabezpieczeń i nie rozszerzaj zakresu bez decyzji autora. Po usunięciu blokady kontynuuj pierwotne zadanie; jeśli nie da się bezpiecznie wykonać żadnej części, wskaż dokładny brak i sposób jego rozstrzygnięcia.

| Dostęp | Jak pracować |
|---|---|
| FULL | Porównaj HEAD, status i diff z metadanymi. Czytaj aktualne pliki, przygotuj i sprawdź zmianę na tej samej bazie. |
| PARTIAL | Korzystaj z dostarczonych wersji. Poproś tylko o brakujący plik z §2, jego konkretny wywołujący lub test. Oznacz granice weryfikacji. |
| DOCUMENTATION ONLY | Podaj plan, zagrożenia i minimalne ścieżki. Nie odtwarzaj kodu ani kontekstu diff z pamięci. |

**Kolejność decyzji** — P0 dostęp, sekrety i integralność danych → P1 kontrakty funkcjonalne, akceptacje i pomiar AI → P2 granice modułów → P3 spójność UI → P4 prostota kodu. Przy konflikcie zachowaj wyższy priorytet. Jeżeli zadanie wymaga zmiany chronionej reguły, wyjaśnij konsekwencje i uzyskaj decyzję właściciela przed tą częścią pracy.

Opis zachowania oznacza **IMPLEMENTED** w badanym kodzie. Nakazy i zakazy to **MANDATORY STANDARD** dla zmian. **LEGACY** oznacza rozwiązanie zachowane historycznie, którego nie należy kopiować. **PLANNED** wyznacza granicę przyszłej funkcji. **UNVERIFIED** wymaga dowodu. Standard może wyprzedzać wdrożenie. W razie rozbieżności pokaż oba stany. Nie rozszerzaj zadania o naprawę znalezionych różnic.

### Środowisko

`requirements.txt` wskazuje Python 3.11.9 w komentarzu. Brak wymuszonego zakresu interpretera i lockfile. Audyt lokalnego środowiska Conda `fable_realm` wykazał Python 3.11.16. Instalacja korzysta z pip. Komendy w §6.

| Zastosowanie | Deklaracja i stan lokalny |
|---|---|
| Interfejs i formatowanie | `streamlit==1.57.0`, `markdown-it-py==4.3.0` |
| AI i walidacja | `openai==2.54.0`, `instructor==1.15.4`, `pydantic==2.12.5` |
| PostgreSQL i Spaces | `psycopg2-binary==2.9.12`, `boto3==1.36.93` |
| Dane i grafika | `numpy==1.26.4`, `pandas==1.5.3`, `pyarrow==17.0.0`. Aktywny import `PIL` zapewnia lokalny Pillow 11.3.0 bez bezpośredniego przypięcia. |
| Konto | `Authlib>=1.3.2,<2` lokalnie 1.9.11. `st-paywall==0.1.8` występuje w historycznym `app.py`. |

Wersje z `==` potwierdzono w środowisku projektu. `pip check` zgłosił pozostałości dystrybucji `~treamlit`, CLI podaje 1.57.0. Sprawdzaj interpreter. Nie aktualizuj pakietów przy okazji. Nie znaleziono aktywnej konfiguracji Ruff, Black, mypy, Pyright, pytest, Docker ani repozytoryjnego CI. Stosuj komendy §6 i nie wymyślaj konfiguracji testów.

`.streamlit/secrets.toml` jest lokalny i ignorowany. Operuj wyłącznie nazwami. `src/fable_realm/runtime_settings.py` i `src/fable_realm/infrastructure/database_connection.py` pobierają z `[database]` pola `database`, `username`, `password`, `host`, `port`, `sslmode`. `src/fable_realm/bootstrap.py` potrzebuje `[openai].api_key` oraz `[spaces]` z `access_key`, `secret_key`, `region`, `bucket_name`. Google OIDC wymaga `[auth]` (`redirect_uri`, `cookie_secret`) i `[auth.google]` (`client_id`, `client_secret`, `server_metadata_url`). Nie otwieraj sekretów, nie proś o wartości, nie drukuj konfiguracji.

## 2. Mapa Architektury i Przepływ Danych

### Adresy i odpowiedzialność

W tekście rozwijaj prefiksy względem katalogu repozytorium. `R/` = `src/fable_realm/`, `D/` = `R/domain/`, `A/` = `R/application/`, `AI/` = `R/ai/`, `I/` = `R/infrastructure/`, `U/` = `R/ui/`, `F/` = `U/assets/interface/`. Komendy i raporty zmian używają pełnych ścieżek względem korzenia.

```text
main.py                           start, style, konto, routing
app.py                            LEGACY, przykład edukacyjny
ARCHITECTURE.md, MANUAL_TESTS.md   opis decyzji i scenariusze
src/fable_realm/
  bootstrap.py, runtime_settings.py   składanie usług, konfiguracja
  domain/          StoryProject, Concept, StoryBlueprint, Story i relacje
  application/     przypadki użycia, koordynacja, walidacja, szkice
  ai/              kontrakty providerów, OpenAI, Pydantic, zachowanie TARS-a
    dialogue/      biblioteki JSON wg profilu, etapu i języka
  infrastructure/  repozytoria, SQL, Spaces, preferencje lokalne
  notebooks/       database_setup.ipynb z bazowym DDL i ćwiczeniami
  ui/              ekrany, stan, komponenty Streamlit, katalogi *_frontend
    assets/        obrazy, hero.mp4, interface/ z HTML, CSS, JS i fontem
```

`main.main` ustawia wide, globalne style i kontrolki → `U/account_session.py::resolve_account` → dla konta `U/coauthor_setup.py::initialize_personality` i `get_services()` → `U/global_account.py::render_global_account` → `render_current_page(services, user_id)`. Gość ma dostęp do `home` i `journey`. `U/home_page.py` obsługuje `home_subpage` przez `U/settings_page.py` i `U/about_page.py`. `U/journey_page.py` renderuje Journey. `intro` w `U/navigation.py` prowadzi do mapy Concept. Podsumowania `concept_summary` i `blueprint_summary` obsługuje `U/story_origin_summary.py`.

`R/bootstrap.py::create_services()` tworzy repozytoria, `StoryService`, `StoryInitializationService`, `AIUsageService`, fabrykę tekstu, usługi domenowe, klienta ilustracji i magazyn. Zwraca słownik. `main.get_services` stosuje `st.cache_resource`. Współdzielone instancje muszą pozostać wolne od bieżącego użytkownika, projektu i szkicu. Przekazuj je w argumentach. Kod usług i psycopg2 jest synchroniczny. JS oraz lokalny serwer audio mają własny cykl życia. Nie dodawaj `async` do pojedynczego ogniwa bez zmiany wywołujących.

Kierunek zależności to UI → application → domain, ai i infrastructure. Bootstrap spina konkretne implementacje. Domena nie może importować UI, providerów ani repozytoriów. Nie wprowadzaj SQL do widoków ani zależności od Streamlit w domenie. Istnieją wyjątki od pełnej izolacji. `A/project_creation_service.py` otwiera transakcje, `U/book_preview.py` używa repozytoriów, `I/coloring_book_repository.py` importuje reduktor aplikacji. Nie dodawaj odwrotnego importu tworzącego cykl.

### Mapa decyzji i skutków zmian

Pierwsza kolumna wskazuje zasięg. GLOBAL dotyczy aplikacji, SHARED kilku przepływów, LOCAL jednego widoku. CRITICAL dodatkowo wymaga kontroli P0. W trybie PARTIAL zacznij od plików w danym wierszu. Dobierz brakujące źródła z reguły wskazanej w ostatniej kolumnie.

| Zadanie | Zacznij tutaj | Sprawdź zależność i oczekiwany wynik |
|---|---|---|
| GLOBAL nowy ekran | `main.py::render_current_page`, `U/navigation.py` | Dodaj punkt wejścia i Back, sprawdź gościa i powrót po odświeżeniu. STATE-01 |
| GLOBAL przycisk | `U/buttons.py`, rejestracja selektora w widoku | `F/buttons/button_styles.css`, `F/buttons/button_runtime.js`. Zmień wariant tylko wskazanej akcji. UI-01 |
| GLOBAL obwódka | `F/app/fullscreen.html`, `U/coauthor_theme.py` | Sprawdź TARS, aktywny przycisk, blokadę i ponowny montaż. UI-03 |
| SHARED TARS i szuflada | `U/creative_studio_page.py`, `U/workspace_layout.py` | `F/workspace/layout.html`, `F/coauthor/layout.html`. Zachowaj kotwicę i ciągłość ruchu. UI-02, UI-04 |
| LOCAL szerokość Studio | `U/studio_page.py`, `U/studio_layout.py` | Zmierz trzy kolumny i `U/studio_scene.py`. Podgląd sceny ma zachować układ. UI-02 |
| LOCAL komunikat TARS-a | `AI/coauthor_concept_reactions.py`, `AI/dialogue/tars/concept/en/arrival.json` dla wejścia | Dobierz plik zdarzenia, sprawdź `AI/coauthor_shuffle_bag.py`. TARS-01 |
| SHARED korekta Concept | `U/concept_workspace.py`, `A/concept_service.py` | `I/concept_repository.py`, `A/coauthor_concept_review_state.py`. Sprawdź odrzucenie i wpływ na plan. FLOW-01 |
| SHARED akceptacja planu | `U/blueprint_editor.py`, `A/blueprint_service.py` | `I/blueprint_repository.py`, `A/studio_service.py`. Stara rewizja ma zostać odrzucona. FLOW-02 |
| CRITICAL pole projektu | `D/story_project.py`, `I/story_project_repository.py` | Sprawdź DDL, insert, upsert, odczyty, listę, preview i `A/my_stories_service.py`. DB-01 |
| CRITICAL usuwanie | `U/creative_studio_page.py::delete_project_dialog`, `A/my_stories_service.py` | `I/story_project_repository.py::delete_project`. Sprawdź cudzy projekt, anulowanie i skutki dla Spaces. DB-03 |
| CRITICAL edycja sceny | `D/scene.py`, `U/studio_editing.py` | `D/story.py`, `I/story_repository.py`. Sprawdź zależności i konflikt dwóch kart. DB-02 |
| SHARED nowa operacja AI | `A/story_ai_service.py`, `A/ai_service.py` | `AI/provider.py`, `A/ai_usage_service.py`, `I/ai_usage_repository.py`. Sprawdź schemat, awarię i przypisanie. AI-01 |
| CRITICAL ilustracja | `A/project_creation_service.py`, `AI/openai_image_provider.py` | `I/digital_ocean_image_storage.py`. Zasymuluj błąd po pierwszym uploadzie. AI-02 |
| LOCAL czytnik i wydania | `U/final_story_page.py`, `U/book_preview.py` | `A/story_reader_service.py`, `I/book_edition_repository.py`. Nawigacja zachowuje dane źródłowe. READ-01 |
| CRITICAL kolorowanka | `U/coloring_book_page.py`, `U/coloring_book_frontend/workspace.js` | `A/coloring_book_state.py`, `I/coloring_book_repository.py`, `A/coloring_queue_runner.py`. Ponowienie zapisu nie może ponowić płatnej generacji. READ-02 |

## 3. Niezmienniki i Kontrakty (Invariants)

### Konto, projekt i transakcje

**DB-01 · P0 · właściciel.** `resolve_account` sprawdza zalogowanie, wystawcę Google i `sub`. `I/user_account_repository.py::UserAccountRepository.sign_in` rozwiązuje `google_subject` (UNIQUE) do wewnętrznego `user_accounts.id` typu TEXT przez upsert. E-mail profilu nie identyfikuje właściciela. Przekazuj `account_id` jako `user_id`. Zmiana `account_subject` i wylogowanie czyszczą sesję i query params. Sprawdź też inną otwartą kartę po przeładowaniu.

Dla projektu stosuj `StoryProjectRepository.get_by_id_for_user(project_id, user_id, *, connection=None)`. `StudioService.project` odrzuca brak dostępu przed ładowaniem historii. Samo `StoryRepository.get_by_id` nie sprawdza właściciela. Nie ufaj identyfikatorowi z URL, klucza widgetu ani odpowiedzi AI. W SQL wiąż wartości przez `%s`. Zachowaj `WHERE story_projects.user_id = EXCLUDED.user_id` w `ON CONFLICT (id)` i sprawdzenia wyniku zapisu. `I/creative_library_repository.py` po `DO NOTHING` sprawdza właściciela przed zapisem zasobów biblioteki.

`D/story_project.py` dopuszcza `Draft`, `In Progress`, `Completed`. Dostęp do Studio wynika z planu lub `story_id`. `MyStoriesService.rename` obcina białe znaki i wymaga 1–120 znaków. Zmiana tytułu ukończonego projektu i zapis edycji Studio cofają `Completed` do `Draft`. `mark_completed` wymaga historii. Przy nowym polu projektu sprawdź także `A/story_service.py`, `ProjectCreationService`, obie ścieżki zapisu i odtworzenie wcześniejszych rekordów. Nie zakładaj migracji istniejących danych.

**DB-02 · P0 · zapis współbieżny.** `I/database_connection.py::get_connection(database=None)` otwiera psycopg2 z `connect_timeout=8`. Właściciel połączenia stosuje `with connection` dla commit/rollback, kontekst kursora i `finally` z `close()`. Przekazuj wspólne połączenie do operacji składowych. Nie zatwierdzaj go wewnątrz repozytorium wywołanego przez usługę. Nie wprowadzaj ORM bez decyzji właściciela.

`StoryRepository.get_by_id(story_id, with_revision=False)` wywołane z `with_revision=True` czyta agregat i `stories.xmin::text` w jednej migawce REPEATABLE READ. `StudioService.save(story, project_id, user_id, revision)` → `save_studio_edit(story, project_id, user_id, expected_revision)` blokuje najpierw historię, potem projekt z pasującymi id, właścicielem i story_id. Porównuje rewizję i przekazuje to samo połączenie do `save`. `xmin` jest krótkotrwałym znacznikiem współbieżności. Po konflikcie otwórz aktualne dane przed ponowną decyzją.

**DB-03 · P0 · relacje i usuwanie.** Schemat odtworzono z DDL i zapytań. Stan wdrożonej bazy jest UNVERIFIED. Identyfikatory historii i elementów to TEXT. `I/database_ids.py::restore_id` zamienia kanoniczne cyfry dziesiętne na int, zachowując np. `"007"`. `optional_id` zachowuje `None`. Nie wymuszaj UUID dla starszych danych.

| Relacja | Reguła i konsekwencja |
|---|---|
| `story_projects.story_id` → `stories.id` | UNIQUE, SET NULL. Usunięcie samego projektu nie kasuje historii przez ten FK. |
| `concepts`, `story_blueprints`, `story_origins`, `coloring_book_drafts` | Jeden rekord danego typu na projekt, CASCADE. `concept_messages` zależą od Conceptu. |
| `project_activity` | PK użytkownik + projekt. Oba FK mają CASCADE. `last_page` dopuszcza `concept`, `blueprint`, `studio`, `final_story`. |
| `worlds`, `characters`, `locations`, `artifacts`, `relationships`, `illustrations`, `chapters` | CASCADE od historii. Jeden świat na historię. Unikatowe numer i pozycja rozdziału w historii. |
| `scenes` | CASCADE od rozdziału, unikatowa pozycja w rozdziale. `location_id` SET NULL, `illustration_id` RESTRICT. |
| `dialogue_lines`, `scene_characters`, `scene_artifacts`, `scene_relationships` | CASCADE od sceny. Zachowaj kolejność wypowiedzi, unikatowe pary powiązań i poprawnego mówcę. |

`StoryRepository._save_story` odbudowuje zależności. Najpierw usuwa rozdziały z podległymi scenami, następnie relacje, ilustracje i elementy świata. Przy zapisie zachowaj kolejność `_save_elements` → `_save_structure` → `_save_scenes`. Sprawdź pełny odczyt po zapisie, także puste szkice. Mówca i uczestnicy jawnej relacji muszą występować w scenie. Przed odłączeniem postaci użyj `Scene.character_detach_blockers`.

Usunięcie projektu wymaga potwierdzenia. `MyStoriesService.delete_project(user_id, project_id)` przekazuje argumenty w odwrotnej kolejności do repozytorium. W jednej transakcji następuje `FOR UPDATE` z właścicielem, DELETE projektu, następnie jego rozdziałów i historii, jeśli istnieje. **Brak kasowania obiektów Spaces w tej ścieżce.** Usunięcie pojedynczej sceny też nie jest poleceniem usunięcia zasobu. Nie dodawaj czyszczenia bez zbadania pozostałych referencji i skutków awarii.

**DEV · P0 · lokalna autoryzacja.** `U/coauthor_developer_tools.py::can_access_developer_tools` sprawdza aktualne konto i przekazuje zweryfikowane ID do `A/developer_access_service.py`. Dostęp wymaga jednocześnie `FABLE_REALM_ENV=local`, wskazanego ID w `FABLE_REALM_DEV_ACCOUNT_ID` i nasłuchu na `127.0.0.1` albo `::1`. Sprawdzaj warunki przed pokazaniem kontrolki, ponownie przy wejściu i przed każdym odczytem lub działaniem DEV. Gość, zwykłe konto i produkcja mają odmowę. Na Windows `start_the_aion_local_dev.py --setup` zapisuje jedno przypisanie poza repozytorium i tworzy skrót **THE AION — Local DEV**. Ponowne uruchomienie konfiguracji odtwarza skrót. Zmiana właściciela wymaga jawnego `--replace-owner`. Skrót przekazuje ID do procesu lokalnego. Launcher przekazuje jednorazowy kod przez stdin do `A/developer_authorization_code.py`. Kod wygasa po 5 minutach, blokuje się po 3 błędnych próbach i jest powiązany z właścicielem. Walidator działa w pamięci serwera. Klawisz N w terminalu launchera przesyła nowy kod tym samym potokiem i unieważnia poprzedni kod oraz zgodę DEV. Zamknięcie potoku powoduje cofnięcie zgody. W lokalnym oknie LOG IN zakładka DEV prowadzi do autoryzacji po zalogowaniu przez Google. Po logowaniu rozpoczętym w DEV formularz otwiera się automatycznie. `sessionStorage` karty przenosi jednorazową intencję otwarcia formularza z ważnością 10 minut. ACCOUNT → UNLOCK DEV pozostaje ręcznym wejściem. Kontrola dostępu wymaga również zgody zapisanej w sesji Streamlit dla bieżącego ID i Google `sub`. ACCOUNT → LOCK DEV usuwa zgodę z bieżącej sesji. Zgoda wygasa po 30 minutach od ostatniej interakcji. Fragment monitoringu w tle nie przedłuża dostępu. Zmiana konta czyści zgodę bieżącej sesji. Wylogowanie właściciela unieważnia kod i zgodę DEV we wszystkich jego kartach w lokalnym procesie przed przekierowaniem Google. Każda kontrola DEV sprawdza aktualność zgody w pamięci serwera. ACCOUNT opisuje wynik kontroli bez ujawniania przypisanego ID innemu kontu. Konfiguracja i testy dostępu są w `docs/eidos/EIDOS_DEVELOPER_ACCESS.md`. Dialog DEV udostępnia `U/coauthor_eidos_engine.py` i `U/coauthor_eidos_analytics.py`. `I/eidos_reader.py` korzysta z odczytów i walidacji CLI EIDOS. Test izolowany i zakres panelu są w `docs/eidos/EIDOS_ENGINE_PANEL.md`. Zapis, archiwizacja i rollback należą do CLI. `I/eidos_analytics_reader.py` otwiera SQLite tylko do odczytu. `I/eidos_history_dashboard.py` agreguje bieżący projekt według lokalnych dni i pokazuje pokrycie danych. Zachowuj oddzielne sumy estymacji dostawy, liczników Codexa i zużycia raportowanego dla zadań. Limity pochodzą z importu JSONL. Zakres i próby opisuje `docs/eidos/EIDOS_ANALYTICS_PANEL.md`. Natywne okno **EIDOS ENGINE** na Windows uruchamia `python -m src.fable_realm.ui.eidos_desktop`; `--setup` tworzy skrót na pulpicie. Po osobnej aktualizacji launchera okno otwiera też klawisz E w jego terminalu lub `start_the_aion_local_dev.py --eidos`. Okno działa z uprawnieniami konta Windows. Instalacja i cofnięcie wymagają pełnego podglądu READY i osobnego potwierdzenia w oknie. Wykonuje je lokalny proces silnika EIDOS. Web DEV i Chrome nie udostępniają zapisu. EIDOS PROJECTS wybiera katalog Git i wstępnie wskazuje ostatnio otwarty projekt. Eksport `python -m src.fable_realm.infrastructure.eidos_distribution eidos-engine-standalone.zip` tworzy samodzielny pakiet źródłowy, uruchamiany przez `python -m eidos_engine`. Katalog instalacji i wybrany projekt są oddzielne; runner importuje wyłącznie kod instalacji. Dane pozostają w obecnych lokalizacjach do osobnej migracji. EIDOS ENGINE utrzymuje aktywny katalog, Context pokazuje jawnie wybrane istniejące pliki i rozmiar źródeł; pakiet jest związany z katalogiem, a zapis i rollback używają silnika EIDOS. ChatGPT i Claude przekazują szkic ręcznie przez ZIP oraz schowek. Suggest files proponuje pasujące nazwy śledzonych źródeł Git, lokalne importy Pythona, testy i instrukcje; autor wybiera pliki przed eksportem. Serwer Chrome i dotychczasowe pakiety Fable Realm zachowują ograniczenia. Packages i Update history używają tabel, a zmiana zaznaczenia unieważnia podgląd. Settings pokazuje aktywny katalog i położenie danych bez migracji. Nowe etykiety okna desktopowego korzystają z eidos_text.tr; język angielski pozostaje aktywny do pełnej lokalizacji. Zakładka Model advice doradza Instant lub Thinking na podstawie zakresu wybranego przez autora i 30-dniowej historii jednoznacznie oznaczonych zadań Chrome. Walidacja pakietu nie oznacza poprawności funkcjonalnej; brak wystarczającej historii uruchamia regułę domyślną. Nie przełącza modelu. Podgląd pakietu i instalacja w oknie Windows sprawdzają statycznie wynikowe Python i JSON oraz blokują nowe nierozwiązane lokalne importy i pokazują sugestie testów. Nie uruchamiają kodu ani testów pakietu. **Start server** uruchamia narzędzia EIDOS na loopback z odzyskiwaniem sesji. **Pair Chrome** rejestruje Chrome Native Messaging dla podanego ID i przekazuje aktywne połączenie za pomocą lokalnego uwierzytelnionego potoku. Opis jest w `docs/eidos/EIDOS_DESKTOP.md`. Monitor DEV wymaga aktywnej zgody przy montowaniu, odświeżeniu, odczytach źródeł, zapisie deduplikacji i emisji. AI OUTPUT w TARS-ie pokazuje ostatnią zmianę stanu DEV jako osobny wiersz nad odpowiedzią. `I/eidos_monitoring_repository.py` atomowo rejestruje zdarzenie dla konta i katalogu roboczego przed emisją. Źródła, progi i próby są w `docs/eidos/EIDOS_TARS_MONITORING.md`.

### Od Concept do Studio

**FLOW-01 · P1 · Concept.** `U/concept_page.py` przełącza intro i workspace. `U/concept_state.py` utrzymuje `concept_workspace_active` i `concept_project_id`. `ProjectCreationService.create_concept_project(project_id, project_title, user_id)` wstawia projekt i pierwszy Concept w jednej transakcji. `ConceptService.load_workspace(project_id, user_id)` pobiera projekt, Concept i wiadomości w REPEATABLE READ z ograniczonym ponowieniem przejściowego błędu odczytu.

`D/story_origin.py::CONCEPT_FIELDS` zawiera `story_idea`, `genre`, `world`, `main_characters`, `atmosphere`, `main_conflict`, `story_direction`. `D/concept.py::Concept.update_status` ustawia `Ready` tylko przy wartości i `accepted` dla każdej sekcji, inaczej `In Progress`. Zachowaj aktualizację kontekstu rozmowy i `focused_sections` w `I/concept_message_repository.py`.

1. `ConceptService.process_message(project_id, user_message, model, user_id, visible_revision=None, review_context=None, recover=False)` prowadzi wymianę. `A/coauthor_concept_service.py::ConceptAIService` wykorzystuje `AI/coauthor_concept_schema.py::ConceptResponseSchema`. Po odpowiedzi `_save_exchange` zapisuje zmiany i wiadomości razem. Tryb `conversation_only` pomija zapis sekcji.
2. `confirm_collected_sections` sprawdza wskazaną rewizję i sekcje. Przy rewizji treści `pending_changes` może zawierać `_adjustments`, `_impact` i zależności `depends_on`. Klucz `concept_review_{project_id}` izoluje przegląd. `U/coauthor_concept_review.py` pokazuje decyzje z `A/coauthor_concept_review_state.py`. Ostrzeżenie `Impact only` nie zwiększa licznika decyzji. Nie dopisuj krawędzi brakujących w starych danych.
3. Rozróżniaj decyzję w kolejce od `CONFIRM` → `resolve_pending_changes(project_id, user_id, revision, confirmed, user_message=None, model=None)`. Sprawdź rewizję przed zapisem. `ConceptRepository._sync_blueprint` mapuje `story_idea` na `synopsis`, pomija niezmienione źródła i bez propozycji może zastąpić odpowiadającą wartość. Przy zmianach resetuje wszystkie akceptacje planu. Aktualizacja źródła `plot_outline` zachowuje konspekt, chyba że osobno zatwierdzono jego zmianę.

**FLOW-02 · P1 · Blueprint.** Generowanie wymaga `Ready` w `StoryAIService.generate_story_blueprint`. `BLUEPRINT_FIELDS` to `title`, `synopsis`, `genre`, `world`, `main_characters`, `atmosphere`, `main_conflict`, `plot_outline`, `story_direction`. `D/blueprint_section.py::validate_section_value` wymaga niepustej listy niepustych tekstów dla `main_characters` i `plot_outline`, a dla pozostałych niepustego tekstu.

`U/blueprint_page.py` łączy `U/blueprint_overview.py`, `U/blueprint_editor.py`, `U/blueprint_layout.py` i `U/coauthor_blueprint.py`. `U/blueprint_state.py::parse_value` przetwarza wejście. `BlueprintService.update_section(project_id, section_name, value, user_id, expected_revision=None)` zapisuje szkic i przez `update_value` cofa akceptację sekcji. Do `generate_section_update`, `accept_section` i `accept_all` przekazuj rewizję widoczną podczas edycji. Zachowaj `blueprint_editor_revision` i klucz edytora ze skrótem zapisanego tekstu. Pola z niezapisanymi zmianami wymagają `SAVE DRAFT`. W `render_editor` warunek `bool(section.value) and not has_changes and not section.accepted` chroni callback. Zachowaj stabilny typ widżetu i marker CSS `blueprint-accept-state-marker--locked`. Sugestia TARS-a z `A/coauthor_blueprint_service.py` wymaga decyzji autora.

Oba repozytoria planu blokują najpierw projekt z właścicielem i `story_id IS NULL`, porównują `xmin` i zwracają nową rewizję. `BlueprintRepository.save` przy `source_revision` sprawdza również wersję Conceptu. Po zmianie w drugiej karcie przerwij zapis. Nie podstawiaj automatycznie nowszej rewizji pod starszy tekst.

**FLOW-03 · P1 · pierwsze otwarcie.** `StudioService.stages` udostępnia Blueprint po `Ready`, Studio po akceptacji wszystkich dziewięciu sekcji. Z istniejącym `story_id` Studio i Final Story są dostępne, a plan pozostaje tylko do odczytu. `A/story_origin_service.py::read` dla starszego projektu może zwrócić sam Concept. Nie uzupełniaj braków generatorem.

1. `U/studio_page.py::render_studio` pobiera projekt właściciela. Bez historii czeka na `U/blueprint_confirmation.py::confirm_studio`. `U/coauthor_studio_entry_frontend/entry.js` przekazuje akcję i token. Tylko `launch` z aktualnym tokenem zwraca wymagania i token. BIOS, odświeżenie i Back nie uruchamiają generowania.
2. `D/story_settings.py::OpeningRequirements` dotyczy tej próby i jej ponowień. UI proponuje 2 rozdziały, po 3 sceny i 6 linii dialogu. Zakresy kolejno 1–5, 1–6 i 0–12. Nie przenoś tych limitów na dalszą edycję.
3. `StudioService.initialize` → `ProjectCreationService.complete_project_from_blueprint(project, blueprint, story_id, world_id, model, user_id, requirements=None)` ponownie sprawdza projekt, plan i akceptacje. `I/story_origin_repository.py::prepare` pobiera rewizje Blueprintu i Conceptu. `StoryOriginService.capture` kopiuje wartości. Po generacji `save` sprawdza obie rewizje pod blokadą.
4. `StoryAIService.generate_initial_story` → `AI/initial_story_schema.py` → `A/story_initialization_service.py::initialize_story(story, initial_story, requirements=None)`. Wymagany pusty agregat i `InitialStorySchema`. Normalizacja kopii, walidacja nazw, scen, relacji i mapowanie identyfikatorów wyprzedzają mutację. Tylko `GeneratedStoryValidationError` z inicjalizacji uruchamia kolejną próbę z `validation_feedback`, maksymalnie trzy próby łącznie. Relacje scen zachowują kierunek i dokładne nazwy postaci. Po braku ścisłego dopasowania normalizacja może dopasować jednoznaczny typ różniący się wielkością liter lub skrajnymi spacjami. Może też dodać globalną definicję ze sceny, gdy obie znane postacie są obecne, brak globalnej relacji tej pary i wszystkie definicje scen tej pary są zgodne. Poza scaleniem identycznych odwołań kod nie usuwa oznaczeń relacji. Przy nieznanej postaci, nieznanej relacji sceny lub nieobecnym uczestniku relacji ponowienie przekazuje poprzednie otwarcie do korekty. Przy niedoborze dialogu walidacja przekazuje w jednej informacji zwrotnej numery wszystkich scen z niedoborem, ich liczbę kwestii i liczbę brakujących wpisów. Ponowienie otrzymuje poprzednie otwarcie i polecenie uzupełnienia dialogów przy zachowaniu istniejących poprawnych kwestii. Nierozwiązana niespójność blokuje zapis.
5. Po poprawnej walidacji wykonaj AI-02. `_save_completed_project` zapisuje na jednym połączeniu `story_origins`, historię, przypisanie projektu i usuwa roboczy Blueprint. Brak usunięcia powoduje błąd. `studio_launch_pending_{project_id}` utrzymuje osłonę do rerun. Istniejące `story_id` kieruje do `load`, bez ponownej generacji. Domyślny model Studio pochodzi z `A/coauthor_conversation_service.py::DEFAULT_MODEL` (`gpt-4o`).

### AI, ilustracje i TARS

**AI-01 · P1 · odpowiedź i użycie.** `AI/provider_factory.py::AIProviderFactory` tworzy `OpenAIProvider`. `AIService.generate(model, messages, temperature=1.0, max_tokens=None, response_model=None, timeout=None)` pakuje `AIRequest` z `AI/provider.py`. `AI/openai_provider.py` wywołuje `client.chat.completions.create` dla tekstu, a dla Pydantic używa Instructor `create_with_completion`. Przy jawnym timeout wyłącza ponowienia klienta i odpowiednio Instructor. `AIResponse(content, model, usage=None)` zachowuje tekst lub obiekt, model odpowiedzi i słownik statystyk.

Dodając operację tekstową, wybierz serwis domeny, zbuduj komunikaty systemowe i użytkownika, ogranicz kontekst do danego projektu. Dla planu porównaj `AI/story_blueprint_schema.py`. Dla dialogu użyj `AI/coauthor_conversation_schema.py`. W `StoryAIService.generate_text(user_message, model, system_message=None, temperature=1.0, max_tokens=None, response_model=None, operation=None, project_id=None)` ustaw `operation` i `project_id`. Bez `operation` pomiar jest pomijany. Waliduj wynik przed zmianą domeny. Nie twórz drugiego klienta w UI.

`AIUsageService.record_usage(response, operation, user_id=None, project_id=None)` pomija usage bez żadnego licznika. Gdy przynajmniej jeden licznik jest dostępny, tworzy `D/ai_usage_record.py::AIUsageRecord`. Zachowaj `input_tokens`, `output_tokens`, `total_tokens` i rozbicie tekst/obraz, w tym brak danych jako `None`. `AIUsageRepository.save` zapisuje `ai_usage_records` z jawnym użytkownikiem lub przez `COALESCE` z właścicielem projektu. Dopasuj nazwę do miejsca pomiaru, np. `generate_story_blueprint`, `generate_initial_story` lub `studio_dialogue_impact_assessment`. `current_month` liczy przedział UTC od początku miesiąca do początku następnego. `U/account_usage_view.py` pokazuje agregaty operacji i modeli. Nie interpretuj ich jako faktury lub limitu. ACCOUNT → AI USAGE i TARS → ANALYTICS otwierają ten sam miesięczny dialog. Przed zapytaniem zweryfikuj zgodność bieżącego Google sub i wewnętrznego ID konta. Zachowaj osobny fragment otwierania z TARS-a oraz szkic i token launch w Studio Initialization.

**AI-02 · P0/P1 · pliki.** `AI/image_provider.py::ImageRequest` domyślnie wybiera 1024×1024, medium, png. Kod inicjalizacji przekazuje `gpt-image-2.5-flare`. Dostępność zdalnego modelu jest UNVERIFIED. `OpenAIImageProvider.generate` wywołuje `images.generate`, dekoduje Base64 i zwraca `ImageResponse` z bajtami, typem, modelem i usage. `_generate_scene_illustration` rejestruje `generate_scene_illustration` przed `DigitalOceanImageStorage.save`. Klucz `stories/{story.id}/scenes/{scene.id}/illustration.png` trafia do `Illustration.storage_key`. Scena wskazuje id ilustracji.

Po błędzie serii cofnij utworzone powiązania i usuń tylko zapisane w tej próbie klucze. Po wyjątku zapisu końcowego najpierw sprawdź wynik `get_edit_revision(story_id)` dla `story.id`. Tylko potwierdzony brak rekordu pozwala wykonać kompensację. Niepewny wynik commit wymaga diagnostyki. Rollback PostgreSQL nie cofa uploadu, wykonanej generacji ani oddzielnego zapisu usage.

**TARS-01 · P1 · reakcje i ustawienia.** `U/coauthor_panel.py` udostępnia wspólne elementy. `U/coauthor_workspace.py` obsługuje wejście i wyjście, `U/coauthor_runtime.py` efekty terminala. `AI/coauthor_personalities.py` rejestruje profil `tars` z domyślnym humorem 75 i szczerością 90. `activate_tars` przyjmuje całkowite 0–100 i ustawia ContextVar. `U/coauthor_setup.py` wiąże `bios_owner`, `bios_values` i `bios_reply` z kontem. `commit_settings` po błędzie zapisu przywraca profil. `I/coauthor_preferences.py` atomowo podmienia JSON w katalogu preferencji pod `Path.home()`, oddzielonym skrótem identyfikatora konta. `I/coauthor_concept_preferences.py` rozdziela też pamięć projektu.

Dodaj tekst do właściwej biblioteki `AI/dialogue/tars/` pod `concept/en/`, `setup/en/` lub `interjections/en/`. Zachowaj unikatowe klucze zdarzeń, placeholdery i oznaczenie humoru `*` w reakcjach. `AI/coauthor_dialogue.py::load_dialogue(profile, stage, language, library)` czyta JSON. `AI/coauthor_concept_reactions.py::speak` dobiera wariant. `draw_reaction` tasuje kopię puli dla pary profil–kategoria, obsługuje `eligible`, `weight`, `avoid`. Zachowaj pamięć sygnatur i dwie odpowiedzi przerwy po żarcie. Sprawdź wyczerpanie puli i zmianę projektu. Pytania mają własną logikę w `AI/coauthor_concept_questions.py`.

**TARS-02 · P1 · dialog.** `U/coauthor_studio.py` → `A/coauthor_conversation_service.py::respond` → `StoryAIService`. Aktualna historia ma pierwszeństwo przed pierwotnym planem. `A/coauthor_changes.py::DialogueDraft` zachowuje wymiany i wersje. Porównaj `base_revision`, oryginalny tekst i mówcę. `A/coauthor_editing.py::prepare_dialogue_change` buduje podgląd na kopii. `D/story_impact.py` ustala lokalny kontekst. `A/coauthor_impact_assessment.py::build_assessment` weryfikuje cytat w propozycji i dowód w elemencie. Błędne wskazanie unieważnia raport. Poziom I to obserwacja, II możliwy konflikt. `U/coauthor_impact_dialog.py` ma wyłączone `Approve`. `Cancel edit` usuwa podgląd i dany szkic, pozostawia dialog.

**PLANNED.** Poziom III analizy dialogu w Studio, Solve i zapis zatwierdzonej propozycji dialogu wymagają oddzielnej decyzji wdrożeniowej. Rozszerzone profile, Rogue AI, embeddings, ML, rozbudowana symulacja świadomości i sterowanie akcjami przez TARS-a pozostają kierunkiem rozwoju. Concept już rozpoznaje ostrzeżenie III jako `critical` w `WARNING_EVENTS`. Nie przenoś tej skali do raportu dialogu. Istnieją już BIOS, dobór kontekstowy i klasyfikacja ustawień. Nie projektuj teraz dodatkowego silnika, lokalnego LLM ani mechanizmu automatycznej akceptacji. `CreativeLibraryService` istnieje, ale kategorie Creative Library w Creative Studio są podglądem. `render_creative_tars` zapisuje tylko `creative_tars_preview`. Nie wykonuje poleceń zarządzania projektami.

### Sesja i Reading Room

**STATE-01 · P1.** Fresh sessions open `aion` via `U/aion_page.py::render_aion`; selecting FABLE opens `home` or consumes `aion_return_page` to resume Journey or Creative Studio without clearing session state. Creative Studio retains its selection, active workspace, drawer and Back destination. Existing authenticated workspace restoration takes precedence. `U/my_stories_navigation.py::remember_workspace` zapisuje w URL `workspace` wyłącznie dla Blueprint i Studio. `restore_workspace` sprawdza projekt i opcjonalną sekcję. `open_saved_project` celowo usuwa klucze poza `account_*`, żeby nie wysłać starego formularza do nowego projektu. Nie stosuj takiego resetu podczas edycji. `record_project_visit` przez `I/project_activity_repository.py` aktualizuje ostatni etap i pozycję. `MyStoriesService.list_projects` porządkuje wizyty, potem pozostałe projekty wg id. Continue uwzględnia zapisany etap oraz istnienie historii.

W Creative Studio `creative_active_workspace` i `creative_selection` określają widok. Fragment wyboru może ponownie wykorzystać `_creative_project_selection_snapshot` danego konta. Po zmianie metadanych odśwież dane, nie tylko zaznaczenie.

Przed dodaniem klucza znajdź inicjalizację, wszystkich czytelników, zapis i reset. Użyj `blueprint_active_section` i liczników scroll z `U/blueprint_state.py`. W Studio chroń `studio_edit_revision`, `studio_chapter_id`, `studio_scene_id` i `studio_structure_pending_action`. `U/studio_selection.py` odtwarza pozycję, `U/story_navigation.py` komunikuje się z `U/story_navigation_frontend/index.html`. Po usunięciu sceny sprawdź wybór dostępnej sceny. Konsumuj akcję raz, przed `st.rerun()`. Rozróżniaj rerun fragmentu, dialogu i całej strony. Nie naprawiaj kolejności opóźnieniami.

**READ-01 · P1.** `load_story_for_reading` sprawdza projekt i pobiera bieżącą historię. `reading_order` zachowuje kolejność, `reading_position` wraca do indeksu zero przy braku pozycji. `reader_location`, `rr_book_scope` i `rr_coloring_scope` rozdzielają czytanie, książkę i kolorowankę. `F/reading_path.html` przechowuje preferencje i zakładki w localStorage. Obsługuje speechSynthesis oraz Web Audio z lokalnym WAV. `U/reading_local_audio.py` uruchamia lokalną ścieżkę SAPI przez PowerShell na Windows. Sprawdź też brak głosu i brak serwera WAV.

`F/book_preview.html`, `F/book_designer.html`, `F/cover_designer.html` i `F/book_publishing.html` składają widok książki. `U/book_edition_frontend/index.html` przekazuje jawne akcje. `U/book_preview.py` waliduje schemat 1 i rozmiar wejściowego snapshotu do 512 000 bajtów. Freeze dołącza `frozenBook`. `book_editions(project_id, user_id, action=None)` blokuje projekt właściciela. `book_edition_revisions` przechowuje migawki JSONB z PK `(project_id, event_id)` i `ON CONFLICT DO NOTHING`. Usunięcie projektu kasuje wersje przez CASCADE.

**READ-02 · P0/P1.** `coloring_book_drafts(project_id, user_id, action=None, scene_titles=None)` sprawdza właściciela pod blokadą, zwraca rewizję i stan. Przy zmianie wymaga równości `action["revision"]`, stosuje `apply_coloring_action` i zapisuje JSONB z rewizją zwiększoną o jeden. `queue_step` sprawdza aktualność strony i źródła, zapisuje `queue_begin`, wykonuje lokalną obróbkę albo generację i scala wynik przez `queue_finish`. Kopia klienta AI ma `max_retries=0`. Limit trzech podejść dotyczy zapisu wyniku. Po przerwaniu sprawdź stan zadania i rozliczenie przed ponownym wywołaniem.

## 4. Hierarchia Błędów i Observability

| Zdarzenie | Miejsce i reakcja |
|---|---|
| `OpenAIError` lub `InstructorError` | `AI/openai_provider.py` loguje typ, przyczynę i finish reason, przekazuje `AIProviderError` z łańcuchem błędu. Concept po wykryciu obcięcia może raz podwoić limit do 10 000. |
| `ImageProviderError` | Definicja w `AI/image_provider.py`. Obsłuż niepełną serię według AI-02. Dekodowanie i storage mogą zgłosić inne wyjątki. |
| `GeneratedStoryValidationError(ValueError)` | FLOW-03. Nie zaliczaj błędu sieci, uprawnień ani zapisu do błędów treści. `studio_opening_failure_{project_id}` umożliwia powrót do konfiguracji. Log próby zawiera kod reguły walidacji, bez treści błędu. |
| `StoryEditConflict` z `D/story.py` lub `PermissionError` | `U/studio_editing.py::_persist_structure_story` ustawia `studio_structure_feedback`, usuwa oczekującą akcję i odświeża widok. Pierwszy przypadek wymaga ponownego otwarcia formularza, drugi odmowy edycji. |
| Błąd statystyk | `AIUsageService.record_usage` loguje typ i SQLSTATE błędu zapisu, zachowuje odpowiedź oraz nie ponawia zapisu ani żądania AI. Wynik commitu może być nieznany. |
| Błąd oceny dialogu | Pokaż brak oceny. Nie przedstawiaj awarii jako zerowego ryzyka. Zachowaj możliwość anulowania. |

Stosowane są `logging.getLogger(__name__)` i wywołania modułu `logging`. Przy nowej diagnostyce podaj operację, etap, numer próby, typ błędu i konieczny identyfikator techniczny. Nie loguj treści historii, promptów, tokenów dostępu ani profilu. Sprawdź osobno log i komunikat UI. `U/studio_page.py` nie pokazuje treści wyjątków inicjalizacji.

`A/coloring_outline.py::ai_outline` rejestruje usage obu metod AI kolorowanki. `A/coauthor_settings_intent.py::classify_settings_intent` rejestruje usage przy koncie. Brak wszystkich liczników jest logowany. Częściowe rekordy zachowują `NULL` w brakujących licznikach. Przed uruchomieniem zmienionej aplikacji administrator stosuje `src/fable_realm/infrastructure/ai_usage_nullable_counts.sql`. Podsumowanie sumuje dostępne wartości, pokazuje brak sumy, jeśli nie ma żadnej wartości, i liczy zapisane rekordy z brakami w licznikach wejścia, wyjścia lub całości. Nie wyprowadzaj pełnego kosztu konta z obecnych statystyk.

## 5. Konwencje Kodu i Statyczna Analiza

### Kod edukacyjny

Kod, komentarze i interfejs pisz po angielsku. Wybieraj opisowe nazwy, klasyczne pętle, dodatnie warunki i jawne granice zakresu. Cel 90/10 jest orientacyjny. W większości miejsc preferuj jawny przepływ. Zostaw wartościowe przykłady comprehension, generatora, wyrażenia warunkowego i `continue` z komentarzem o kolejności i celu. Nie komplikuj kodu dla statystyki. Grupuj funkcje tematycznie. Nazwy modułów Python mają być unikatowe w pakiecie poza `__init__.py`. Ekrany kończ `_page.py`, moduły TARS-a zaczynaj `coauthor_` z nazwą obszaru i roli.

Jedna odpowiedzialność na komponent. Preferuj kompozycję i wstrzykiwanie przez istniejący bootstrap. Bez nowej klasy bazowej, fabryki, dekoratora, `@property` lub wrappera bez konkretnego uzasadnienia. Typowanie jest mieszane. Zachowaj styl sąsiednich konstruktorów, dataclasses i pól Pydantic. Przy zmianie nazwy przeszukaj importy `src.fable_realm` i względne, cele `patch`, klucze, zasoby oraz dokumentację. Nie normalizuj sąsiednich plików.

### Globalny Design System

**UI-01 · przyciski.** `U/buttons.py::BUTTON_TOKENS` i `BUTTON_CLASSES` ustalają standard. Dla przykładu `U/studio_page.py` rejestruje `.st-key-studio_read_story button` jako `BUTTON_GOLD_MOVING` z `compact=True`. Zarejestruj stabilny `key` widżetu i odpowiadający `.st-key-… button` w `render_button_system(targets, helper_key)`. Dobierz `variant`, `compact` i `moving_light` według analogicznego celu. `main.py::build_blueprint_tile_targets` pokazuje `selected_when`. Nie duplikuj CSS w ekranie. Przy migotaniu sprawdź w `U/buttons.py` selektory generowane przez `_build_scoped_button_styles`. Ustal, czy w pierwszej błędnej klatce reguła jest obecna, pasuje i wygrywa w kaskadzie. Sam brak klasy JS nie dowodzi braku stylu. `!important` zmienia ważność deklaracji, a specyficzność selektora pozostaje taka sama. `render_gold_button_border` to starsza ścieżka.

| Parametr | Źródło i kontrakt |
|---|---|
| Typografia CTA | Source Sans Pro, 14 px, 600, odstęp 1 px, promień 7 px i minimum 52 px. Warianty kompaktowe, kafle i ikony mają własne reguły. Font `F/buttons/source-sans-pro-semibold.woff2`. |
| Kolor | Tło aplikacji `#080b11`. `BUTTON_GOLD` ma tekst `#D6B77E`, hover `#F0D39A`. `BUTTON_BLUEPRINT_RED` ma tekst `#D85A5E` i tło `#0D1118`. Zachowaj czerwone zatwierdzenie Blueprintu jako wyjątek od skojarzenia czerwieni z usuwaniem. |
| Interakcja | Typowa akcja unosi się o 2 px, naciśnięcie wraca do 0. `BUTTON_ICON_INFO` i `BUTTON_ICON_DELETE` mają osobne stany. Blokada wymaga także warunku wykonania. `BUTTON_INACTIVE` i `BUTTON_BLUEPRINT_RED_INACTIVE` zachowują szary wariant bez fali. |
| Etykiety i terminal | `U/typography.py` ustala etykiety 700 9 px Arial, odstęp 1,5 px. `U/coauthor_theme.py` definiuje `COAUTHOR_FONT` od Fixedsys, zieleń `#59B96D`, tekst autora `#A6ADB7` i powierzchnię BIOS `#252630`. |

**UI-02 · geometria.** `F/app/global_styles.html` definiuje `--fable-stage-side-gap` jako `clamp(16px, 2.93vw, 45px)`, limit szerokości 1840 px, dolny odstęp 21 px i `--fable-stage-content-top` 230 px. To różne punkty odniesienia. `U/workflow_progress.py::WORKFLOW_PROGRESS_POSITION` ustawia `--fable-progress-top` na 113 px, od 1281 px na 117 px. Górną krawędź współdzielonych paneli porównuj z linią postępu tam, gdzie ekran wiąże się z tym standardem. Nie maskuj źródła rozjazdu lokalnym offsetem.

Wzorzec Creative Studio wyznaczają `F/creative_studio/styles.html` i `F/workspace/layout.html`. Nagłówek 126 px, odstęp 16 px, bazowa szuflada 336 px. Szerokość TARS-a to minimum z 42% i dostępnej wysokości podzielonej przez 1,15. W oknie dostępna wysokość wynika z `clamp(360px, calc(100dvh - 260px), 510px)`. Fullscreen od 1100×650 korzysta z wysokości workbench po odjęciu początku i dolnego odstępu. Do 1099 px siatka przechodzi w jedną kolumnę. `F/coauthor/layout.html` ustala nagłówek 62 px, odstęp kanałów 12 px, proporcję wyjście/wejście 2:1 i minimum wejścia 70 px.

`U/workspace_layout.py::render_workspace_layout` jest podłączony do Creative Studio. Czytnik korzysta z osobnego adaptera. Concept ma `F/concept_layout/workspace_layout.html`, inicjalizacja własny komponent. Studio używa proporcji `[0.88, 2.34, 1.16]` oraz `F/studio_layout/render_studio_styles.html` i `F/studio_layout/panel_styles.css`. W tym samym katalogu sprawdź `sync_studio_side_panel_heights.html`, `sync_studio_coauthor_workspace_layout.html`, `sync_studio_structure_panel_to_scene.html` i `sync_studio_viewport_workbench_height.html`. Drugi ustawia ramkę TARS-a na 570 px do 1280 px szerokości, wyżej mierzy scenę. Ostatni działa od 1281 px przy fullscreen lub wysokości co najmniej 740 px i ogranicza wyliczenie wysokości panelu do 521 px. To rozbieżność z referencją Creative. Sprawdź końcowy pomiar po obu obserwatorach. Nie rozciągaj TARS-a do zawartości sąsiada. Przy zmianie zewnętrznego układu zachowaj wnętrze sceny i jej scroll.

**UI-03 · światło.** `F/app/fullscreen.html` zawiera `__fableTarsPulseClock` i `__fableSmoothEnergyWave`. Zachowaj wspólną oś czasu, `PULSE=2850` ms, `WAVE=5700` ms, `STEP=3`, `STAMP_SIZE=64`, `LEVELS=48` i funkcję głębokości `(8+13*wave*depthEnergy)*compact`. Niebieski puls obejmuje m.in. `tars-focus`. Dla widocznej refleksji SVG złota paleta dotyczy `.fable-button--gold-moving` i `.fable-button--tile`, czerwona `.fable-button--blueprint-red`. `data-fable-wave-palette` ukrywa zastępowane SVG. Jego własne 5600 ms w `F/buttons/button_runtime.js` to osobny mechanizm. Nie synchronizuj przez zmianę tej liczby. Zachowaj wykluczenia disabled, locked, reduced motion, odpinanie obserwatorów i brak dodatkowej fali na wcześniej statycznych akcjach.

**UI-04 · uchwyt Workspace.** Lokalny `U/workspace_layout.py::render_drawer_toggle(prefix, variant='workspace')` przełącza `{prefix}_drawer_closed`, domyślnie zamknięty. Wywołanie `render_sidebar_toggle` z argumentem `"creative_sidebar"` wybiera poziomy niebieski wariant. `DRAWER_HANDLE_VARIANTS` zawiera też pionowy złoty `workflow`. Sam wpis nie podłącza go do Studio. `.fable-drawer-gold` jest opcjonalną paletą. Creative stosuje uchwyt 17×76 px, luz 19 px, skalę nacisku 0,97 i brak przesuwania przy hover. `installDrawerHandle` wiąże Creative z `__fableCreativeFluidHandle`. Zachowaj pojedynczy `.fable-fluid-chevron`, okres impulsu 1900 ms, ROTATE 165, SLIDE 522, PRESS_SETTLE 64 i PHASE_GAP 88 ms. Nie zrywaj przekazania uchwytu między starym i nowym DOM.

**UI-05 · nawigacja.** `main.py::render_global_controls` montuje Refresh i Full Screen. `U/navigation.py::render_navigation` odpowiada za Home, Map, Stories i Back zależnie od ekranu. `U/global_account.py` otwiera konto i użycie AI. Language wyświetla zapowiedź. `U/loading_screen.py::fullscreen_loading_screen` jest menedżerem kontekstu, zachowaj też dedykowane osłony wejścia. `render_workflow_progress` dzieli postęp na 0–33, 33–66 i 66–100%. Liczy zaakceptowane niepuste sekcje Concept, zaakceptowane pola Blueprint i rozdziały Studio z celem sześciu. Nadmiar nie blokuje dodawania. Osiągnięty checkpoint pulsuje tylko na swoim etapie. Procent nie udziela dostępu.

`U/_assets.py::read_ui_asset` korzysta z czasu modyfikacji i LRU. `st.html` umieszcza style i znaczniki, `components.html` osadza skrypty, `components.declare_component` łączy interaktywne frontendowe katalogi z Pythonem. Zachowaj placeholdery, escaping, klucze Streamlit i identyfikatory zdarzeń. Stałe zbudowane przy imporcie mogą wymagać restartu. `opening_thumbnail` w Creative Studio buforuje miniatury wg użytkownika i klucza przez 300 s, maksymalnie 256 wpisów.

## 6. Testy i Komendy Operacyjne

### PowerShell z katalogu głównego

Sprawdź bazę przed pracą. Porównanie z serwerem wymaga sieci. Nie wykonuj automatycznie pull, reset, checkout, clean, commit ani push.

```powershell
git status --short --branch
git rev-parse HEAD
git ls-remote origin refs/heads/main
git diff --stat
git diff --cached --stat
```

W lokalnej powłoce z Conda aktywuj `conda activate fable_realm`. Alternatywnie dla nowego środowiska, wyłącznie gdy instalacja wchodzi w zakres zadania, użyj poniższych poleceń z Pythonem 3.11. Procedura instalacji wynika z manifestu. Nie wykonywano jej podczas audytu.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sprawdź `python --version`, `python -m pip check` i `python -m streamlit version`. Uruchom aplikację poleceniem `python -m streamlit run main.py`. Do prób używaj odrębnego środowiska testowego. Wejście w generowanie może uruchomić płatne operacje.

**Baza.** Brak jednej potwierdzonej komendy utworzenia całej bazy. `R/notebooks/database_setup.ipynb` miesza DDL, zmiany tabel i ćwiczenia. Nie wykonuj Run All. Najpierw sprawdź bazowe tabele historii, projektów, planu i usage według DB-03 oraz pól używanych przez repozytoria. Po utworzeniu `story_projects` administrator może wykonać poniższe skrypty w przygotowanej izolowanej bazie z klientem psql. Ustaw wcześniej `PGDATABASE`, host i rolę. Sprawdź cel i zatrzymaj się, jeśli nazwa testowej bazy nie jest jawna. Po każdym błędzie przerwij serię. Są to polecenia modyfikujące schemat, sprawdzone względem plików, niewykonane w audycie.

```powershell
psql -X -v ON_ERROR_STOP=1 -d "$env:PGDATABASE" -f src/fable_realm/infrastructure/account_schema.sql
psql -X -v ON_ERROR_STOP=1 -d "$env:PGDATABASE" -f src/fable_realm/infrastructure/story_origins.sql
psql -X -v ON_ERROR_STOP=1 -d "$env:PGDATABASE" -f src/fable_realm/infrastructure/coloring_book_drafts.sql
```

Pierwszy skrypt odświeża CHECK dla `final_story`. Kod może tworzyć `story_origins` przy przygotowaniu inicjalizacji, `coloring_book_drafts` i `book_edition_revisions` przy zapisie oraz dodawać `concepts.pending_changes` przy propozycji. Bez CREATE/ALTER przygotuj te elementy administracyjnie. `I/legacy_project_transfer.py` służy do osobnego transferu własności, nie uruchamiaj go w zwykłym teście.

### Kontrola lokalna bez zewnętrznych usług

Dobierz próbę z tabeli. Nazwy modułów w środkowej kolumnie wskazują dokładne komendy w bloku poniżej. Ostatnia kolumna zawiera osobne kontrole potrzebne przy zmianie danego zachowania.

| Dotknięta reguła | Test lokalny i jego zakres | Co sprawdzić dodatkowo |
|---|---|---|
| DB-01, STATE-01 | `account_session`, `main.py --manual-tests` sprawdzają logikę sesji i routing z atrapami | Zmień konto testowe i projekt. Formularz poprzedniego użytkownika nie może pozostać aktywny. |
| FLOW-01 | `concept_service`, `coauthor_concept_review_state`, `coauthor_concept_review` sprawdzają wymianę i przegląd | Porównaj stan po decyzji w sesji i po CONFIRM. Sprawdź zmianę źródła planu. |
| FLOW-02 | `blueprint_section` i `blueprint_service` obejmują walidację i konflikt rewizji | Zmień treść bez zapisu. Akceptacja ma pozostać zablokowana. |
| FLOW-03, AI-02 | `story_ai_service` oraz `project_creation_service` sprawdzają feedback, limit trzech prób i pojedynczy zapis po udanej poprawce | Zasymuluj osobno błąd sieci, przerwany upload i niepewny commit. Nie korzystaj z rzeczywistego providera. |
| DB-02 | `story_repository` sprawdza rewizję, obcy projekt i przekazanie zablokowanego połączenia | Dla współbieżności i FK potrzebna jest oddzielna próba na izolowanej bazie. |
| TARS-01, TARS-02 | `coauthor_shuffle_bag`, `coauthor_impact_assessment`, `coauthor_impact_dialog` obejmują dobór, ocenę i anulowanie | Sprawdź zmianę mówcy podczas edycji oraz stan oryginału po Cancel edit. |
| UI-02–04 | `workspace_layout` sprawdza tylko deklaracje orientacji i palety | W przeglądarce porównaj krawędzie paneli, położenie uchwytu, ruch po kliknięciu i zachowanie po rerun. |
| READ-01, READ-02 | Poniższa lista nie potwierdza pełnego przepływu publikacji i kolorowania | Na danych testowych odtwórz wydanie, wyślij nieaktualną rewizję i sprawdź brak podwójnego wywołania atrapy AI. |

Wybierz właściwy podzbiór. Poniższe komendy przeszły w izolowanej kopii kodu. Zachowaj opcje. `--integration-tests` może zapisywać lub usuwać dane i generować koszty. Nie wykonuj go na rzeczywistych danych.

```powershell
python main.py --manual-tests
python -m src.fable_realm.bootstrap
python -m src.fable_realm.ui.account_session
python -m src.fable_realm.ui.workspace_layout
python -m src.fable_realm.domain.blueprint_section
python -m src.fable_realm.infrastructure.database_ids
python -m src.fable_realm.infrastructure.concept_repository --local-tests
python -m src.fable_realm.application.concept_service --local-tests
python -m src.fable_realm.application.coauthor_concept_service --local-tests
python -m src.fable_realm.application.coauthor_concept_review_state
python -m src.fable_realm.ui.coauthor_concept_review --local-tests
python -m src.fable_realm.ui.concept_workspace --local-tests
python -m src.fable_realm.application.blueprint_service --local-tests
python -m src.fable_realm.application.project_creation_service --local-tests
python -m src.fable_realm.application.story_ai_service --local-tests
python -m src.fable_realm.application.story_initialization_service
python -m src.fable_realm.application.studio_service
python -m src.fable_realm.application.story_origin_service
python -m src.fable_realm.infrastructure.story_origin_repository
python -m src.fable_realm.infrastructure.story_repository --local-tests
python -m src.fable_realm.ai.coauthor_shuffle_bag
python -m src.fable_realm.application.coauthor_conversation_service
python -m src.fable_realm.application.coauthor_changes
python -m src.fable_realm.application.coauthor_editing
python -m src.fable_realm.application.coauthor_impact_assessment
python -m src.fable_realm.ui.coauthor_studio
python -m src.fable_realm.ui.coauthor_impact_dialog
```

Sprawdź wykonane asercje oraz komunikaty o pominięciu. `U/coauthor_setup.py` nie ma wykonywalnego bloku testów mimo pozycji w `MANUAL_TESTS.md`. `A/ai_usage_service.py` i `I/story_project_repository.py` przy `--local-tests` pomijają integrację. Kod wyjścia 0 sam nie potwierdza pokrycia.

Utrzymuj jedną sekcję MANUAL TESTS na dole modułu. Rozwijaj istniejącą kolejność. Wykonaj operację raz, pokaż wynik przez `print` i sprawdź `assert`. Nie usuwaj edukacyjnych wydruków. `R/bootstrap.py` podstawia testowe `st.secrets` i klientów przez `unittest.mock.patch`. `A/blueprint_service.py` używa `MagicMock` do konfliktu wersji. W `I/story_repository.py` test modułowy podmienia `__main__.get_connection` i odpowiedzi kursora przez `side_effect`. W nowych próbach wymuś także awarię providera i zapisu, sprawdź liczbę wywołań, przekazane połączenie oraz listę sprzątanych kluczy.

**Próba UI po zmianie.** Porównaj ten sam projekt przed i po, przy 1099/1100 i 1280/1281 px oraz w pełnym ekranie. Zmierz krawędzie i wewnętrzne przewijanie przy krótkiej i długiej zawartości. Sprawdź Tab, hover, naciśnięcie, disabled, reduced motion, szybki dwuklik uchwytu, popup i anulowanie. Zmień okno i projekt, wykonaj Refresh i Back. Oczekuj pojedynczej akcji, ciągłej animacji i braku przeniesienia szkicu. Dla BIOS-u użyj Help, zmień humor, anuluj, zapisz i przywróć domyślne. Dla generacji podstaw atrapę. Dla czytnika sprawdź nawigację bez generacji, odtworzenie wydania i konflikt dwóch kart kolorowanki.

### Dostarczenie etapu

**EIDOS-01 · Domyślna dostawa (Instant i Codex).** Dostarczaj natywny pakiet `update_<opis>.eidos.json` zgodny z aktualnym kontraktem EIDOS. Odczytaj `tools/eidos/package.py`, `tools/eidos/planner.py` i w razie potrzeby `tools/eidos/repository.py` z tej samej bazy. EIDOS jest lokalnym Update Engine, niezależnym od Streamlit. Nie odtwarzaj jego walidacji, kopii, transakcji, archiwizacji ani rollbacku w skrypcie. Bez wyraźnej zgody nie edytuj docelowego repozytorium i nie wykonuj apply, rollback, commit ani push za autora.

Pakiet strict v1 zawiera `format`, `min_engine`, `id`, `name`, `description`, `category`, `files`. Dla istniejącego pliku użyj `path`, `before`, `after` (SHA-256 dokładnych bajtów) i `replace` (lista `old` / `new`, jednoznaczne kotwice, LF w fragmentach). Dla nowego pliku użyj `path` i `create`. Zachowaj istniejące kodowanie oraz zakończenia linii. Nie obliczaj hashy z tekstu przekształconego przez transport; sprawdź oryginalne bajty. Jeśli brakuje bajtów lub występuje konflikt, podaj konkretną diagnostykę i bezpieczne rozwiązanie (ITER-01). Nie zmieniaj kontraktu ani nie omijaj ograniczeń silnika. Gdy cel jest poza dozwolonym zakresem EIDOS, uzgodnij oddzielny tryb dostawy.

Podaj rzeczywistą nazwę pakietu i polecenia z katalogu głównego:

```powershell
python eidos.py check update_<opis>.eidos.json
python eidos.py preview update_<opis>.eidos.json
python eidos.py apply update_<opis>.eidos.json
```

Autor wykonuje apply dopiero po READY i akceptacji diff. Przy ALREADY APPLIED nie stosuj ponownie; przy ERROR, CONFLICT albo stanie częściowym zatrzymaj zapis, wyjaśnij wynik i ustal właściwą bazę. EIDOS odpowiada za weryfikację, zapis, backup, archiwum i historię. W razie potrzeby `python eidos.py history`, `python eidos.py show <run_id>` i po zatwierdzeniu przez autora `python eidos.py rollback <run_id>`. Testuj pakiet na izolowanej kopii, jeśli dostępna (check, preview, apply, ponowna próba oraz konflikt i rollback odpowiednio do ryzyka); oddziel wynik silnika od testów funkcjonalnych. Nie deklaruj niewykonanych testów ani zapisu na komputerze autora. Różnica bajtów dostawy nie jest zmierzonym zużyciem tokenów.

Skrypty `update_*.py` i `src/fable_update_template.py` są historycznym workflow, nie domyślną alternatywą. Format .patch lub inny tryb dostawy wyłącznie na wyraźną prośbę. Przy bezpośrednio zaakceptowanej edycji nie dostarczaj ponownego zastosowania.

Dla zmian dostarczanych jako `.patch` zachowaj stan wejściowy każdego modyfikowanego pliku, w tym niezatwierdzone zmiany autora. Twórz patch wyłącznie z różnicy między tym stanem a wynikiem zadania, uwzględniając nowe pliki. Samo `git diff HEAD` w zmienionym drzewie może dołączyć cudzą pracę. Sprawdź patch na osobnej kopii stanu wejściowego i porównaj otrzymane pliki z wynikiem. Jeśli właściciel zlecił bezpośredni zapis, wyraźnie zaznacz, że zmiana już jest na dysku. Właściciel stosuje patch z katalogu głównego po pozytywnym sprawdzeniu. Jeśli `git apply --check` zwróci błąd, pomiń `git apply`. Zastąp `update.patch` faktyczną nazwą dostarczonego pliku.

```powershell
git apply --stat .\update.patch
git apply --check .\update.patch
if ($LASTEXITCODE -eq 0) { git apply .\update.patch }
git diff --check
git diff --stat
git status --short
```

Nie nakładaj patcha drugi raz na już zmienione pliki. Przy błędzie kontroli zatrzymaj zastosowanie i sprawdź bazę oraz końce linii. Podaj pełne ścieżki, cel, testy wykonane i pominięte, ryzyko oraz sposób odtworzenia.

### DOC-01 · Instrukcje i publikacja w GitHubie

W ChatGPT Instant na początku zadania projektowego odczytaj przez GitHub oba pliki z katalogu głównego Goldmanski/fable-realm. Ustal SHA wskazanej gałęzi (domyślnie main). Z tego samego commita pobierz AGENTS_INSTANT.md, następnie AGENTS.md i potrzebne źródła. W pełnym dokumencie skup się na regułach zadania i DOC-01. Przy kolejnej iteracji sprawdź SHA. Przy niezmienionym SHA wykorzystaj treść już dostępną w kontekście. Po zmianie SHA odśwież obie instrukcje i potrzebny kod. Nowsze pliki lokalne wskazane przez autora mają pierwszeństwo dla ich ścieżek. Wymień wyjątki i sprawdź zgodność z resztą kodu. Podaj gałąź i faktycznie odczytany SHA. Jeśli nie możesz potwierdzić wersji, oznacz to jako UNVERIFIED. Nie używaj SHA audytu ani starych kopii z czatu jako dowodu aktualności. Przy braku dostępu poproś jednorazowo tylko o brakujące aktualne pliki. Nie twórz aktualizacji na niepewnej bazie. W lokalnym Codexie pracuj na bieżącym drzewie roboczym i chroń zmiany spoza HEAD.

Po każdym zadaniu oceń osobno oba pliki w katalogu głównym repozytorium. Otwórz odpowiednie fragmenty `AGENTS_INSTANT.md` i porównaj je z `AGENTS.md` oraz wynikiem zadania. Sprawdź kontrakty, nazwy i ścieżki, schematy, status funkcji, standardy UI, zależności, komendy oraz przykłady. Przy zmianie etykiety sprawdź też mapę ekranów. Gdy opis pozostaje poprawny, pozostaw plik i jego wersję bez zmian.

Przy wdrożeniu popraw tylko nieaktualne fragmenty. Zachowaj zgodność obu opisów, usuń sprzeczności, bez dopisywania historii zadań. W zmienionym dokumencie podnieś wersję, ustaw datę aktualizacji i popraw znacznik końcowy oraz odwołania do niego. Odwołanie w skrócie wskazuje ostatnią porównaną wersję pełnego dokumentu. Sama zmiana numeru pełnej wersji nie wymaga nowego skrótu. Zachowaj datę i bazę historycznego audytu do ponownego audytu.

Zaktualizowane instrukcje włącz do tego samego pakietu EIDOS jako cele; nie duplikuj całych dokumentów w odpowiedzi. Przy pracy bezpośredniej zapisz je w repozytorium. Gdy brakuje aktualnej treści, wskaż brak i poproś o ten plik zamiast odtwarzać go z fragmentów. Przy samej analizie nie edytuj dokumentów. Oddziel przewidywany wpływ od dokonanych zmian.

W podsumowaniu podaj trzy statusy dla zadania.

```text
AGENTS.md impact: YES/NO
AGENTS_INSTANT.md impact: YES/NO
GitHub push required: YES/NO
```

Przy YES wskaż pliki, powód i stan wykonania. Push jest potrzebny, gdy wynik zadania ma trafić na GitHub i pozostaje lokalny lub czeka na zastosowanie. Dla pakietu zaznacz, że dotyczy to stanu po zastosowaniu. Przy samej analizie bez zmian lub po potwierdzeniu publikacji wybierz NO. Nie oceniaj niezwiązanych zmian. Jeśli nie można ustalić stanu publikacji wyniku, użyj UNVERIFIED i wskaż brakujący dowód. Status nie upoważnia do commita ani pushu. Nie wymagaj podmiany obu instrukcji w Źródłach ChatGPT.

## 7. Pułapki Projektowe (Gotchas & Anti-patterns)

| Przyczyna | Konsekwencja | Zabezpieczenie |
|---|---|---|
| Wyszukanie symbolu w całym drzewie z kopiami i `update_*.py` | Edycja nieaktywnego kodu | Zacznij od importów `main.py`, wyklucz backupy i `.bak`. |
| Import widoku z usługi lub odwrotny import reduktora | Cykl i częściowa inicjalizacja | Wstrzyknij zależność w `create_services`, sprawdź start oraz test bootstrapu. |
| Stan użytkownika w cache usług | Dane innej sesji | STATE-01, osobne konto i projekt, test przełączenia. |
| Rerun po wysłaniu bez zużycia akcji | Powtórzenie zapisu lub kosztu | Sprawdź token, id zdarzenia i rewizję przed skutkiem ubocznym. |
| Przywrócenie szkicu pod nową rewizją | Nadpisanie równoległej edycji | DB-02, test dwóch kart i odrzuconego zapisu. |
| Odczyt historii bez projektu albo usuwanie ilustracji przed scenami | Naruszenie dostępu lub RESTRICT | DB-01 i DB-03, kontrola właściciela oraz kolejności. |
| Przyjęcie, że wyjątek oznacza brak commit | Usunięcie używanej ilustracji | AI-02, potwierdź stan rekordu przed kompensacją. |
| Utrata `operation` lub rozpakowanie samego `content` | Brak pomiaru | AI-01, test pełnej odpowiedzi i pustego usage. |
| Procent postępu zamiast walidacji | Przedwczesne wejście | FLOW-01–03, sprawdź brak jednej akceptacji oraz zapisany projekt. |
| Nowy selektor globalny lub drugi zegar | Zmiana fontu, utrata synchronizacji, podwójna obwódka | UI-01–04, porównaj inny ekran i stan po rerun. |
| Wymuszenie wysokości na całej kolumnie | Rozciągnięcie TARS-a lub podwójny scroll | Porównaj adaptery UI-02 i pomiary ResizeObserver. |
| Potraktowanie podglądu lub planu jako gotowej funkcji | Nieautoryzowany zapis albo dublowanie TARS-a | Potwierdź wywołujący, warunek i zapis, zachowaj TARS-02. |

### Protokół następnego agenta

Przed implementacją ustal cel, tryb dostępu, ścieżki, reguły P0/P1, obszary poza zakresem i test odróżniający sukces od regresji. Jeśli brakuje źródła i nie możesz go odczytać, poproś o jego aktualną wersję. Dla każdej kontroli końcowej użyj PASS, FAIL, N/A z powodem lub UNVERIFIED z brakującym dowodem.

- [ ] Zakres diff odpowiada zadaniu. Sprawdzono konsumentów, ponowne użycie komponentów i brak pobocznej refaktoryzacji.
- [ ] Zweryfikowano właściciela, rewizje, zależności, kompensację i pomiar AI.
- [ ] Zachowano akceptację, stan innych ekranów, geometrię i animacje.
- [ ] Wskazano testy pominięte, wynik kontroli aktualizacji oraz trzy wyniki DOC-01.

### EIDOS 1.0 — Storage and setup
Stage 11: shared storage resolver in tools/eidos/storage.py. Legacy data remains active until explicit verified copy using python -m tools.eidos.storage_migration plan/apply. Never silently merge, move or delete user data. Close all old and new EIDOS instances before copying. Existing Chrome native-host configuration stays in place. New installations use the EIDOS Chrome directory; never overwrite another registration automatically. Setup wizard and installer must automate diagnostics and pairing without manual ZIP extraction. Chrome Web Store release is planned, not published.

### EIDOS Setup Wizard
Stage 12: standalone first launch reviews environment, storage, port and Chrome registration before choosing a project. Settings reopens the same wizard; storage copy only before opening a project, after explicit consent. Diagnostics do not prove a live browser connection. Recognized previous EIDOS registrations can be switched with explicit confirmation; unrecognized ones are protected. Never stop an unrelated process or overwrite user data. --wizard reopens setup; --setup still creates the shortcut. Chrome Web Store release remains planned.

### EIDOS Help & Guide
Stage 13: read-only, offline Help & Guide in the existing desktop navigation. Content is kept in eidos_guide_content.py, rendered through eidos_guide.py and translated using eidos_text.tr. Search and related-screen navigation must not write workspace files, run commands, or expose private data. Keep guidance aligned with actual package validation, setup and analytics. Delivery estimates are never presented as total AI session savings; missing measurement is not zero. Include the guide modules in the standalone export.

### EIDOS language preference
Stage 14: desktop English/Polski is selected in Settings and saved only by an explicit action to the per-user EIDOS/language.json preference. Restart applies the language. Keep stable workspace IDs, package states, source paths, model names, underlying filter keys and diagnostic diffs unchanged. Do not mix localization with migration or analytics calculations. Include the Polish catalog in standalone exports.

Chrome 0.2.23 adds a shared browser language preference in Connection, stored locally by Chrome. Reopen the popup after saving. Desktop and browser preferences are independent. Raw backend diagnostics and AI prompts remain unchanged. Upgrade the existing unpacked extension in its current directory and reload its existing entry; do not remove it. Chrome 0.2.24 displays the running version and opens the Chrome extensions page from both providers and outside conversations. Save or finish active tasks before manual reload; Chrome 0.2.25 reports its running version and identifies a managed-version mismatch through the native pairing channel. Only outside conversations, after explicit confirmation, may the extension reload itself. Finish active tasks first; session state may be lost.

### EIDOS Windows installer
Stage 15 developer installer: per-user %LOCALAPPDATA%/Programs/EIDOS ENGINE, bundled allowlisted Python runtime, stable managed launcher and unpacked extension folder. Source build in docs/eidos/eidos_build_windows.py and EIDOS_*.cs.txt; verify manifest and isolated runtime before publishing. Upgrade only a recognized unmodified managed installation; retain prior program files outside active installation. Uninstall removes managed shortcuts/registration, retires program directory, preserves projects, local storage, Chrome profile and saved pairing files. Existing standalone sources are not changed. Git remains an external prerequisite. No silent Chrome installation/reload: existing extension can be paired via Setup Wizard, new development extension requires Chrome Load unpacked; Chrome Web Store release is not published. Never change Chrome policies or profile files. Signed installer, official runtime redistribution review and clean-machine tests remain release gates.

The Windows installer displays a responsive progress window after explicit confirmation. Extraction reports observed file counts; integrity checks, runtime validation and publication use indeterminate progress. The installation runs in a separate STA worker; closing is disabled while writing. Failure remains explicit and no completed state is shown on a failed operation. Use --self-test-progress for the isolated UI integration test.

Setup Wizard before project selection offers Choose project and start server only when diagnostics are ready and the port is free. This is a one-shot request after successful setup review; cancellation of the project chooser starts nothing. The persistent automatic startup checkbox remains independent and visible in the fixed footer. From an open workspace, Start server operates on that workspace only. Managed installations expose Uninstall EIDOS in Settings: explicitly close the application, gracefully stop its server, return exit code 32 to the managed launcher, release its mutex, then reuse the existing Windows uninstall confirmation. Source editions do not offer this action. User data and unrelated Chrome registrations remain untouched.

### EIDOS User / DEV editions

Stage 15A: distributions default to User; the Windows builder accepts an explicit --edition dev switch and embeds the edition in the installation manifest. Source mode defaults to User. Project paths cannot target the managed product directory, private EIDOS/FableRealm storage, or recognized standalone installations even through an ancestor Git project. The common repository qualification check applies to plan, publication and restoration. DEV access is a local capability, not a Windows privilege boundary: DEV edition may enroll a separate salted passphrase stored in EIDOS/dev-auth-v1.json; unlock expires after 30 minutes, can be locked, and throttles repeated wrong entries. By default it is process-local; optional remembered DEV stores only a DPAPI-protected ticket under EIDOS/dev-session-v1.bin, bound to the current credential and original wall/monotonic deadline. Product operations must call DeveloperAccess.require(), revalidating the credential record, and require separate preview and confirmation. The future central THE AION identity, entitlements and signed distribution are planned, not implemented. User packages remain strict EIDOS v1. Build DEV and User for the same stable managed installation path, never silently change profiles or user data. Stage 15B will integrate reviewed product updates through a separate managed publication transaction.

### EIDOS DEV product updates (15B)

Product packages use strict v1 with category engine-update or extension-update. Only existing allowlisted text files in the managed DEV engine or active unpacked eidos-chrome directory may be replaced. No project, runtime, native launcher, edition marker, Chrome profile or new file targets. Manifest permission/configuration changes require a full installer. The local desktop must revalidate DeveloperAccess.require() at preview and staging; ordinary projects and browser/HTTP tools cannot publish these packages. The preview binds the package bytes and complete installed manifest. Stage a verified copy beside the installation, update its manifests, archive the original and a verified inverse strict-v1 package in EIDOS/product-updates, then close the server and desktop with exit 33. Native maintenance independently verifies the current and staged inventories, DEV edition, matching ticket and allowed changed paths, smoke-tests the staged runtime, and uses the existing managed publication transaction. Prior installation remains available. A failed stage or publication is retained for diagnosis, never silently overwritten. DEV Packages > Recover product update verifies active managed installation, reviews pending copy/ticket and after confirmation moves only those fixed paths into a unique sibling recovery directory, never publishes or deletes them. A stale preview or invalid active installation blocks recovery. The next native installer and uninstaller block pending product paths before changing the installation; existing older installer binaries do not gain this guard from a Python product package. Open the archived rollback.eidos.json in Packages after successful publication to reverse the replacement. Active unpacked Chrome files may need a manual reload; the original bundled ZIP is not rewritten. Product updates are separate from project history and analytics. Full installer still required for new files, native changes and release signatures. Chrome automation is stage 15C; centralized account/license/distribution and signing are stage 16.5.

### EIDOS package inbox

Packages scans dedicated per-project folders in %LOCALAPPDATA%/EIDOS/packages/projects/<name>-<repository_key>, and a separate packages/product inbox after DEV unlock. The buttons open the corresponding directory; Refresh re-reads it. Legacy root packages remain supported. Desktop Packages excludes docs/eidos/examples; the Examples button opens the read-only Help & Guide topic with illustrative project, engine, extension, Python and context ZIP formats. The original fixtures remain available for documentation and legacy read-only checks. Product update categories are restricted to the DEV inbox; preview and publication still require DEV authorization. No automatic import, execution, or migration of existing files. Successful project installation still archives the original package and records delivery statistics through the existing transaction. Files outside the legacy project root remain in their delivery directory, even after archival; do not delete them automatically. Product updates retain their independent original/inverse archive. Source-only distributions and the managed Windows installer share this behavior.

### EIDOS Chrome managed extension identity (15C)

The setup wizard verifies the managed unpacked manifest against the installation manifest and derives its expected Chromium ID from the absolute Windows folder path for keyless extensions. It displays the current file version and expected ID, not a claim that Chrome has loaded it. Managed Settings pairing opens the same wizard. Registration always requires explicit confirmation, protects unknown registrations, and never modifies Chrome profiles or policies. Unpacked first load and bootstrap reload still need Chrome's supported UI. Chrome 0.2.25 reports its version via the registered native origin; Setup shows the last report and its age, not continuous connectivity. Explicit mismatch reload outside conversation cannot publish product files. Stage 15D preserves an optional DEV session for at most 30 minutes across EIDOS restarts using current-user Windows DPAPI. Explicit lock revokes the ticket, credential changes or expiry deny access, and restart does not extend expiry. Product confirmation and User-edition denial remain mandatory. This is a local capability, not a boundary against the Windows account owner.

### EIDOS Windows motion

All EIDOS-owned Tk windows use the shared native move limiter in eidos_classic_theme.py (configure_classic or configure_window_motion for custom dialogs). On drag start, use the nearest monitor refresh rate with a 120 Hz cap and 60 Hz fallback; do not query or re-render on every mouse move. Keep native resize, keyboard moves, cancellation and last position. Native system dialogs are unchanged. Only the main window uses its previously verified opaque backing surface.

### EIDOS window lifecycle

Use parent-relative, monitor-clamped placement for every own Tk child window from the actual native parent rectangle; before the main window maps, use its saved placement, or the OS default on first launch. Native system dialogs retain their owners. Git subprocesses must not flash a console in the desktop. Preserve main geometry outside the selected project. After successful managed product publication only, release the native mutex before restarting the installed launcher with --resume; validate the last registered project, otherwise choose a project. Resume a previously running server; do not extend DEV expiry or restart an unsuccessful publication.


### EIDOS universal extension

Use the shared workflow renderer, connection header, context proposal validation, selection limits and JSON draft-file reader for ChatGPT and Claude. Both support scope variants and index search; validate task, conversation and connection before context delivery. Keep manually loaded Claude drafts subject to explicit origin confirmation. Share profile/path validation and bounded repair diagnostics. Manual loopback pairing requires an explicit check; never silently fall back from native pairing. Verify profile/manual context snapshots against the reviewed paths. Claude repair inserts only into an empty or already matching composer, never submits. Keep provider-specific page and attachment operations in their existing controllers until the shared adapter contract is verified. Preserve manual send, READY and explicit desktop installation. Context Handoff 0.2.29 supports a manually reviewed checkpoint and exact verified snapshot in a native workspace. Keep task and snapshot IDs across providers; authenticate the sender task/context association before explicit destination acceptance, use tab-scoped expiring offers, reject stale sources and never auto-send. Preserve per-provider reply events under one task without a duplicate context-prepared event. Full history extraction and automatic checkpoint generation remain planned. See docs/eidos/EIDOS_UNIVERSAL_EXTENSION.md.

Context Handoff 0.2.30 can propose an editable deterministic checkpoint from visible turns starting at a recognized attachment of the current task. Do not read unrelated or hidden history, call a model, or send automatically. Scope is bounded; optional draft excerpts are unverified. Review sensitive data before explicit transfer; missing anchor requires manual notes.

Keep the project root free of completed EIDOS deliveries. Verified applied root/inbox packages are mirrored in archive/eidos-updates/project; managed product packages and inverses in archive/eidos-updates/product only after publication is verified. Canonical rollback journals stay in EIDOS private data. Source-only developer scripts must create backups directly in archive/eidos-updates/development and archive the script itself after verified success; never sweep unverified or unrelated files. Preserve failed or changed deliveries for recovery.

### EIDOS desktop layout
Use shared Classic theme and conditional scrollbars. Group navigation into Work and Analysis with Settings and Help anchored below. Packages groups import and folder controls at the top, type and location in the table, and reviewed actions at the bottom. Folder shortcuts open existing archives/backups without creating or changing files. DEV tools appear only with active authorization; recovery is emphasized when pending. Keep preview/confirmation and all window motion and placement contracts unchanged. Server address remains in Settings. Destructive actions use the Danger variant where applicable.

<!-- KONIEC FR-1.68 -->
