# Fable Realm • Instrukcja małych zmian w ChatGPT Instant

Wersja 1.32 • aktualizacja 22.12.2026 • porównano z AGENTS.md 1.40 • audyt 19.12.2026 • Goldmanski/fable-realm • main • 378a440d8144b12d408eecc2f14ba5df78d3a722

Cel jednej iteracji to jedna obserwowalna zmiana, którą można osobno sprawdzić i wycofać. Przykład: skrócenie uchwytu Creative Studio przy zachowaniu jego szerokości, kotwicy i ruchu. Podane wartości opisują bazę audytu. Najnowsze dostarczone pliki rozstrzygają, jak działa kod. Pełny AGENTS.md zawiera zasady i wyjątki. Opisz każdą istotną sprzeczność przed zmianą.

## 1. Zacznij od decyzji

**ITER-01 · Samodzielna realizacja.** Gdy zadanie jest zbyt złożone na jedną iterację, podziel je samodzielnie na niezależnie sprawdzalne etapy. Dostarcz pierwszy bezpieczny, działający pakiet EIDOS zamiast kończyć wyłącznie na planie. Przy blokadzie lub regresji: diagnoza → najmniejszy test → minimalna poprawka → weryfikacja → kontynuacja zadania. Gdy brak lokalnego dostępu, podaj konkretne polecenie lub test, oczekiwany wynik i dalszy krok. Nie zgaduj ani nie obchodź zabezpieczeń. Jeśli żadna bezpieczna część nie jest możliwa, wskaż dokładny brak. Proś o decyzję tylko przy zmianie wymagań, ryzyku lub braku niezbędnych danych.

W ChatGPT Instant na początku zadania projektowego odczytaj przez GitHub oba pliki z katalogu głównego Goldmanski/fable-realm. Ustal SHA wskazanej gałęzi (domyślnie main). Z tego samego commita pobierz AGENTS_INSTANT.md, następnie AGENTS.md i potrzebne źródła. W pełnym dokumencie skup się na regułach zadania i DOC-01. Przy kolejnej iteracji sprawdź SHA. Przy niezmienionym SHA wykorzystaj treść już dostępną w kontekście. Po zmianie SHA odśwież obie instrukcje i potrzebny kod. Nowsze pliki lokalne wskazane przez autora mają pierwszeństwo dla ich ścieżek. Wymień wyjątki i sprawdź zgodność z resztą kodu. Podaj gałąź i faktycznie odczytany SHA. Jeśli nie możesz potwierdzić wersji, oznacz to jako UNVERIFIED. Nie używaj SHA audytu ani starych kopii z czatu jako dowodu aktualności. Przy braku dostępu poproś jednorazowo tylko o brakujące aktualne pliki. Nie twórz aktualizacji na niepewnej bazie.

1. Określ ekran, element, oczekiwany efekt oraz rzeczy, które mają pozostać bez zmian. Jeśli autor prosi o analizę, zakończ na diagnozie i propozycji testu.
2. Wybierz wiersz z mapy poniżej. Poproś tylko o brakujące pliki dotyczące zadania. Jeśli masz dostęp do źródeł, odczytaj je samodzielnie. Zrzut ekranu pokazuje objaw. Do przygotowania aktualizacji potrzebujesz aktualnego tekstu zmienianych plików i kontekstu wywołania.
3. Ustal zasięg. Dla pojedynczego widoku znajdź klucz i lokalny selektor. Przy współdzielonym komponencie sprawdź innych odbiorców. Jeżeli nie widzisz ich kodu, zaznacz ograniczenie. Nie zmieniaj globalnego parametru na podstawie jednego zrzutu.
4. Wykonaj najmniejszą spójną poprawkę. Sprawdź rezultat i sąsiednie zachowanie. Po nieudanej próbie porównaj stan sprzed i po zmianie, zanim dodasz następną poprawkę.

**Kiedy poszerzyć analizę.** Przy zmianach autoryzacji, schematu, usuwania danych, kosztów AI albo reguł akceptacji przeczytaj odpowiednie kontrakty §3–4 pełnej instrukcji i ich implementacje. Jeśli brakuje dowodów, wskaż potrzebne źródła i przygotuj bezpieczny test. Nie zgaduj sposobu zapisu.

## 2. Mapa plików do konkretnego zadania

Ścieżki poza `main.py` liczymy od `src/fable_realm/`. Rozwiń `U/` do `ui/`, `F/` do `ui/assets/interface/`, `A/` do `application/`, `I/` do `infrastructure/`. W wynikach i pakietach EIDOS używaj pełnej ścieżki względem repozytorium.

| Zadanie | Otwórz najpierw | Dodatkowy plik lub kontrola |
|---|---|---|
| Przycisk READ STORY | `U/studio_page.py` albo `U/creative_studio_page.py` | Odróżnij `studio_read_story` i `creative_read`. Wspólne warianty w `U/buttons.py`. |
| Styl i stany CTA | `U/buttons.py`, `F/buttons/button_styles.css` | `F/buttons/button_runtime.js` dla refleksji, stanu i przypisania klas. |
| Uchwyt Workspace | `U/workspace_layout.py`, `F/workspace/layout.html` | `U/creative_studio_page.py` dla hosta, `F/app/fullscreen.html` dla ruchu. |
| Wysokość TARS-a | `F/coauthor/layout.html`, `F/creative_studio/styles.html` | Sprawdź szerokość kolumny w `F/workspace/layout.html`. |
| Kolumny Studio | `U/studio_page.py`, `U/studio_layout.py` | `F/studio_layout/panel_styles.css` i skrypty synchronizacji z §3 poniżej. |
| Fala światła | `F/app/fullscreen.html`, `U/coauthor_theme.py` | Ustal, czy aktywny jest canvas, SVG czy animacja CSS. |
| Powitanie TARS-a | `ai/dialogue/tars/concept/en/arrival.json` | `ai/coauthor_concept_reactions.py` dobiera zdarzenie, `ai/coauthor_shuffle_bag.py` wariant. |
| Concept i przegląd | `U/concept_workspace.py`, `A/concept_service.py` | `A/coauthor_concept_review_state.py`, `I/concept_repository.py`. |
| Edytor Blueprint | `U/blueprint_editor.py`, `A/blueprint_service.py` | `U/blueprint_state.py` dla wyboru i przewijania, `I/blueprint_repository.py` dla rewizji. |
| Przejście do Studio | `A/studio_service.py`, `U/blueprint_confirmation.py` | `A/project_creation_service.py` dla pierwszego zapisu. |
| Routing i wznowienie | `main.py`, `U/navigation.py`, `U/my_stories_navigation.py` | `U/account_session.py` dla zmiany konta, `U/workflow_progress.py` dla wskaźnika. |
| Czytnik i książka | `U/final_story_page.py`, `U/book_preview.py` | `A/story_reader_service.py`, `I/book_edition_repository.py`. |
| Kolorowanka | `U/coloring_book_page.py`, `U/coloring_book_frontend/workspace.js` | `A/coloring_queue_runner.py`, `I/coloring_book_repository.py`. |

`main.py` uruchamia aplikację. `app.py` to historyczny przykład. Pomiń skrypty aktualizacji, kopie `*_backup_*` i `.bak`. UI przekazuje dane do usług, domena utrzymuje reguły, repozytoria wykonują SQL, a `bootstrap.py::create_services` łączy zależności. Zachowaj angielski kod, komentarze i tekst UI. Nie dodawaj warstw ani zależności przy kosmetycznej zmianie.

## 3. UI • sprawdź, kto ustala końcową wartość

**UI-01 • przyciski.** Przy migotaniu sprawdź w `U/buttons.py` selektory generowane przez `_build_scoped_button_styles`. Ustal, czy w pierwszej błędnej klatce reguła jest obecna, pasuje i wygrywa w kaskadzie. Sam brak klasy JS nie dowodzi braku stylu. Zacznij od rejestracji `render_button_system` i `variant`. `BUTTON_TOKENS` ustala Source Sans Pro, 14 px, 600, odstęp 1 px, promień 7 px i minimum 52 px. Wariant kompaktowy może nadpisywać geometrię. Zachowaj złoto `#D6B77E`, niebieski TARS, szarą blokadę i czerwone akcje, w tym zatwierdzenie Blueprintu. Zwykły hover podnosi CTA o 2 px. Nie przenoś efektu na uchwyt ani aktywnej obwódki na disabled.

**UI-02 • geometria.** `F/app/global_styles.html` definiuje boczny odstęp `clamp(16px, 2.93vw, 45px)` i dolny 21 px. Linia postępu leży na 113 px, od szerokości 1281 px na 117 px. W Creative Studio bazowa przerwa wynosi 16 px. Szerokość TARS-a ograniczają 42% oraz dostępna wysokość podzielona przez 1,15. Do 1099 px siatka przechodzi w jedną kolumnę.

Studio ma własną synchronizację. W `F/studio_layout/sync_studio_coauthor_workspace_layout.html` ramka do 1280 px ma 570 px wysokości, szerzej skrypt mierzy scenę. `F/studio_layout/sync_studio_viewport_workbench_height.html` dodatkowo ogranicza panel do 521 px od szerokości 1281 px przy pełnym ekranie lub co najmniej 740 px wysokości. Porównaj wynik po obu pomiarach. Nie kompensuj go ujemnym marginesem ani zmianą wnętrza podglądu sceny.

**UI-03 • animacja.** `__fableTarsPulseClock` i `__fableSmoothEnergyWave` współdzielą oś czasu. Puls trwa 2850 ms, fala 5700 ms. Refleksja SVG ma osobny czas 5600 ms. Nie wyrównuj ich automatycznie. Zachowaj reduced motion, usuwanie obserwatorów i wyłączenia dla zablokowanych akcji.

**UI-04 • lokalne różnice.** W chwili audytu `U/workspace_layout.py`, `F/workspace/layout.html` i `F/app/fullscreen.html` zawierały zmiany spoza HEAD. Sprawdź odpowiednio `DRAWER_HANDLE_VARIANTS`, `.fable-drawer-gold` i `installDrawerHandle`. W razie różnic poproś o lokalne wersje. CSS zawiera dwie deklaracje wysokości 76 px. Odszukaj regułę Creative o szerokości 17 px. Nie wykonuj globalnej zamiany. Zachowaj kotwicę, chwilę przekazania uchwytu między elementami DOM, pojedynczą strzałkę i skalę nacisku 0,97.

**TARS-01 • komunikaty.** Dla pustego istniejącego Conceptu sprawdź wybór zdarzenia `empty` w funkcji `arrival`. Zachowaj klucze, placeholdery, oznaczenie humoru `*`, pamięć i zasady `draw_reaction`. Jeśli wystarcza dopisanie kwestii w JSON, pozostaw mechanizm wyboru bez zmian. Poziom III ostrzeżeń Conceptu i poziomy I–II analizy dialogu Studio mają różne zakresy. W podglądzie dialogu `Approve` pozostaje wyłączone.

**Przykład ograniczenia zakresu.** Gdy autor prosi o skrócenie uchwytu Creative z 76 do 68 px, szukaj bloku `__HOST__.st-key-creative_workbench`. Sprawdź wszystkie odwołania do `--fable-drawer-handle-height`, również w stanie otwartym. Oddziel zmianę zmiennej od zmiany jej odbiorców. Pozostaw ogólny wariant 14×76 px. Po poprawce porównaj boczny odstęp galerii, zachowanie przy najechaniu oraz pozycję po rozwinięciu i zwinięciu. Jeśli obraz po zmianie nadal pokazuje 76 px, sprawdź faktycznie załadowany zasób i wartość obliczoną w DOM przed kolejną edycją.

## 4. Granice bezpiecznej zmiany

- **STATE-01.** Nowa sesja otwiera `aion` (`U/aion_page.py::render_aion`), wybór FABLE przechodzi do `home` lub konsumuje `aion_return_page`, wznawiając Journey albo Creative Studio bez resetu sesji. Creative Studio zachowuje wybór projektu, workspace, uchwyt i cel BACK. Wznowienie workspace ma pierwszeństwo. `current_page` i `concept_project_id` wskazują ekran i projekt. Zachowaj klucze widżetów. Konsumuj akcję raz przed `st.rerun()`. `open_saved_project` celowo czyści stan poza `account_*`. Nie kopiuj tego resetu do lokalnego callbacku. Nie przechowuj bieżącego autora ani szkicu we współdzielonych usługach.
- **FLOW-01–03.** Concept wymaga siedmiu zaakceptowanych wartości. Decyzja w przeglądzie poprzedza CONFIRM. Synchronizacja może zmienić pola planu i cofnąć akceptacje. Blueprint wymaga dziewięciu akceptacji. Niezapisany tekst blokuje akceptację, zapis szkicu ją cofa. Przy istniejącym `story_id` wczytaj historię, zachowaj plan tylko do odczytu. Sam procent postępu nie daje dostępu.
- **DEV.** `U/coauthor_developer_tools.py` i `A/developer_access_service.py` wymagają zweryfikowanego wewnętrznego ID zgodnego z lokalną konfiguracją oraz nasłuchu na adresie loopback. Sprawdzaj uprawnienie przy wejściu i przed każdym odczytem DEV. Na Windows przypisanie tworzy `start_the_aion_local_dev.py --setup`, a skrót **THE AION — Local DEV** uruchamia lokalny proces. Ponowne `--setup` odtwarza skrót. Zmiana właściciela wymaga `--replace-owner`. Launcher tworzy kod DEV ważny 5 minut. Klawisz N w jego terminalu wymienia kod i cofa poprzednią zgodę bez restartu Streamlit. `A/developer_authorization_code.py` odmawia po 3 błędnych próbach i po jednokrotnym użyciu. Lokalny LOG IN ma zakładki USER i DEV. Logowanie rozpoczęte w DEV otwiera pole kodu po powrocie z Google. ACCOUNT → UNLOCK DEV pozwala przejść do formularza po zwykłym logowaniu. Zgoda dotyczy bieżącej sesji i zweryfikowanego konta. LOCK DEV lub 30 minut bez aktywności usuwa zgodę bieżącej sesji. LOG OUT właściciela unieważnia kod i zgodę DEV we wszystkich jego kartach lokalnego procesu. Odświeżanie monitoringu w tle nie liczy się jako aktywność. ACCOUNT wyświetla wynik kontroli. Instrukcja i przypadki odmowy są w `docs/eidos/EIDOS_DEVELOPER_ACCESS.md`. W panelu `U/coauthor_eidos_engine.py` używaj walidacji i odczytów CLI przez `I/eidos_reader.py`. Zapis i rollback należą do CLI. Próba silnika jest w `docs/eidos/EIDOS_ENGINE_PANEL.md`. EIDOS ANALYTICS odczytuje lokalną SQLite przez `I/eidos_analytics_reader.py`. `I/eidos_history_dashboard.py` stosuje lokalne dni, pokazuje pokrycie i rozdziela estymacje dostawy od zużycia raportowanego. Pokazuj daty obserwacji limitów i zachowuj brak liczników. Zakres i próby są w `docs/eidos/EIDOS_ANALYTICS_PANEL.md`. Natywne okno **EIDOS ENGINE** na Windows uruchamia `python -m src.fable_realm.ui.eidos_desktop`; `--setup` tworzy skrót na pulpicie. Po osobnej aktualizacji launchera okno otwiera też klawisz E w jego terminalu lub `start_the_aion_local_dev.py --eidos`. Okno działa z uprawnieniami konta Windows. Instalacja i cofnięcie wymagają pełnego podglądu READY i osobnego potwierdzenia w oknie. Wykonuje je lokalny proces silnika EIDOS. Web DEV i Chrome nie udostępniają zapisu. Przycisk Projects otwiera osobny lokalny tryb dla katalogu Git i jawnie wybranych istniejących plików; pakiet jest związany z katalogiem, a zapis i rollback używają silnika EIDOS. ChatGPT i Claude przekazują szkic ręcznie przez ZIP oraz schowek. Suggest files proponuje pasujące nazwy śledzonych źródeł Git, lokalne importy Pythona, testy i instrukcje; autor wybiera pliki przed eksportem. Serwer Chrome i dotychczasowe pakiety Fable Realm zachowują ograniczenia. Zakładka Model advice doradza Instant lub Thinking na podstawie zakresu wybranego przez autora i 30-dniowej historii jednoznacznie oznaczonych zadań Chrome. Walidacja pakietu nie oznacza poprawności funkcjonalnej; brak wystarczającej historii uruchamia regułę domyślną. Nie przełącza modelu. Podgląd pakietu i instalacja w oknie Windows sprawdzają statycznie wynikowe Python i JSON oraz blokują nowe nierozwiązane lokalne importy i pokazują sugestie testów. Nie uruchamiają kodu ani testów pakietu. **Start server** uruchamia narzędzia EIDOS na loopback z odzyskiwaniem sesji. **Pair Chrome** rejestruje Chrome Native Messaging dla podanego ID i przekazuje aktywne połączenie za pomocą lokalnego uwierzytelnionego potoku. Opis jest w `docs/eidos/EIDOS_DESKTOP.md`. TARS Monitoring ponawia kontrolę DEV przy odświeżeniu, odczycie źródeł, zapisie deduplikacji i emisji. AI OUTPUT w TARS-ie pokazuje ostatnią zmianę stanu DEV nad odpowiedzią. Źródła i próby są w `docs/eidos/EIDOS_TARS_MONITORING.md`.
- **DB-01–03.** Kontroluj właściciela przed odczytem i zapisem. Zachowaj sprawdzenie rewizji pod blokadą w `I/story_repository.py::save_studio_edit`. Nie ponawiaj starego zapisu z nową rewizją. Usunięcie projektu w SQL nie usuwa automatycznie obrazów ze Spaces.
- **AI-01–02.** Zachowaj provider, `operation`, model, `usage` i przypisanie do projektu. Przy niepewnym wyniku commit sprawdź istnienie zapisu przed usuwaniem pliku. Nie powtarzaj płatnego żądania po timeout. Brak rekordu usage nie dowodzi braku kosztu. TARS ANALYTICS i ACCOUNT AI USAGE współdzielą miesięczny widok. Przed odczytem potwierdź zgodność Google sub i wewnętrznego ID z bieżącą sesją. Otwarcie nie wysyła szkicu ani akcji launch.
- **READ-01–02.** Oddziel źródłową historię, wersję wydania i szkic kolorowanki. Przy nieaktualnej rewizji odczytaj bieżący stan. Ponowienie zapisu `queue_finish` nie może ponownie uruchamiać generowania obrazu.

## 5. Dowód i dostawa

Z katalogu repozytorium w środowisku projektu wybierz właściwą próbę. Testy są umieszczone w modułach. Nie uruchamiaj `--integration-tests` ani operacji na produkcji.

```powershell
python main.py --manual-tests
python -m src.fable_realm.ui.workspace_layout
python -m src.fable_realm.ai.coauthor_shuffle_bag
python -m src.fable_realm.application.concept_service --local-tests
python -m src.fable_realm.application.blueprint_service --local-tests
python -m src.fable_realm.infrastructure.story_repository --local-tests
```

Test `workspace_layout` potwierdza orientację i paletę. Ruch wymaga sprawdzenia w działającym UI. Dla układu porównaj ten sam widok przed i po przy 1099/1100 oraz 1280/1281 px. Sprawdź tryb okienkowy i pełny ekran, szybkie kliknięcia, resize i ponowny render. Dla tekstu sprawdź przepełnienie i znaki specjalne. Podaj status wykonania każdej istotnej próby.

**EIDOS-01 · Dostawa.** Domyślnie przygotuj `update_<opis>.eidos.json` zgodny z aktualnym `tools/eidos/package.py` i `tools/eidos/planner.py`. Dla replace oblicz SHA-256 dokładnych bajtów przed i po oraz sprawdź jednoznaczność kotwic; dla create użyj kontraktu create. Zachowaj kodowanie i końce linii. Nie generuj własnej walidacji, backupu ani rollbacku. Podaj faktyczną nazwę pakietu i polecenia:

```powershell
python eidos.py check update_<opis>.eidos.json
python eidos.py preview update_<opis>.eidos.json
python eidos.py apply update_<opis>.eidos.json
```

Autor stosuje pakiet po READY i akceptacji diff. ALREADY APPLIED nie wymaga zapisu; przy ERROR, CONFLICT lub stanie częściowym zdiagnozuj przyczynę według ITER-01. Gdy nie masz dokładnych bajtów, nie zgaduj SHA-256: podaj diagnostykę lub poproś tylko o niezbędny plik. Testuj na izolowanej kopii, jeśli dostępna, według §6 AGENTS.md; podaj status EIDOS oraz odrębny wynik testów funkcjonalnych. EIDOS zarządza historią i rollbackiem. Nie wykonuj commitów, pushów ani zapisu w docelowym repozytorium bez zgody. Skrypty update_*.py są historyczne; inny tryb dostawy wymaga uzgodnienia.

## 6. DOC-01 • Instrukcje i publikacja w GitHubie

Po każdym zadaniu sprawdź, czy wynik zmienia reguły, ścieżki, nazwy, przykłady lub komendy w którymkolwiek dokumencie. Przy wdrożeniu zaktualizuj tylko dotknięte fragmenty, usuń sprzeczności i dodaj zmieniane instrukcje jako cele tego samego pakietu EIDOS. Zmień ich wersję, datę aktualizacji i znaczniki końcowe. Zachowaj dane audytu. Nie dopisuj historii. Przy samej analizie oceń wpływ bez edycji. Jeśli brakuje aktualnej wersji, poproś o nią. Szczegóły w AGENTS.md §6, DOC-01.

Podaj trzy statusy dla zadania.

```text
AGENTS.md impact: YES/NO
AGENTS_INSTANT.md impact: YES/NO
GitHub push required: YES/NO
```

Przy YES wskaż pliki, powód i stan wykonania. Push jest potrzebny, gdy wynik zadania ma trafić na GitHub i pozostaje lokalny lub czeka na zastosowanie. Dla pakietu zaznacz, że dotyczy to stanu po zastosowaniu. Przy samej analizie bez zmian lub po potwierdzeniu publikacji wybierz NO. Nie oceniaj niezwiązanych zmian. Jeśli nie można ustalić stanu publikacji wyniku, użyj UNVERIFIED i wskaż brakujący dowód. Status nie upoważnia do commita ani pushu. Nie wymagaj podmiany obu instrukcji w Źródłach ChatGPT.

<!-- KONIEC FR-INSTANT-1.32 -->
