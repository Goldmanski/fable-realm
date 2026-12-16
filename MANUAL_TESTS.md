# Testy manualne Fable Realm

## Bez usług zewnętrznych

Uruchamiaj polecenia w katalogu głównym projektu, w środowisku aplikacji. Do lokalnej kontroli użyj poniższych poleceń. Testy integracyjne wymagają jawnej flagi `--integration-tests`. Uruchamiaj je tylko na izolowanej bazie z testowymi danymi dostępowymi. Mogą zapisywać dane i generować koszty. Flaga `--local-tests` pomija tę część.

```powershell
python main.py --manual-tests
python -m src.fable_realm.domain.blueprint_section
python -m src.fable_realm.infrastructure.database_ids
python -m src.fable_realm.infrastructure.concept_repository --local-tests
python -m src.fable_realm.application.coauthor_concept_review_state
python -m src.fable_realm.ui.coauthor_concept_review --local-tests
python -m src.fable_realm.ui.concept_workspace --local-tests
python -m src.fable_realm.application.concept_service --local-tests
python -m src.fable_realm.application.coauthor_concept_service --local-tests
python -m src.fable_realm.ui.coauthor_setup --local-tests
python -m src.fable_realm.application.blueprint_service --local-tests
python -m src.fable_realm.application.project_creation_service --local-tests
python -m src.fable_realm.application.story_ai_service --local-tests
python -m src.fable_realm.infrastructure.story_repository --local-tests
python -m src.fable_realm.application.story_initialization_service
python -m src.fable_realm.application.studio_service
python -m src.fable_realm.application.story_origin_service
python -m src.fable_realm.infrastructure.story_origin_repository
python -m src.fable_realm.application.coauthor_conversation_service
python -m src.fable_realm.application.coauthor_changes
python -m src.fable_realm.application.coauthor_editing
python -m src.fable_realm.application.coauthor_impact_assessment
python -m src.fable_realm.ui.coauthor_studio
python -m src.fable_realm.ui.coauthor_impact_dialog
```

## Concept w przeglądarce bez API

Uruchom Concept z syntetycznym projektem i atrapą usług. Przygotuj co najmniej dwie proponowane zmiany, jedną zależność między nimi i jedno dodatkowe ostrzeżenie bez propozycji tekstu.

1. Przejdź z CHANGES do IMPACTS i otwórz element bezpośrednio z listy. Przejdź do COMPARE i REVISE, następnie wróć przyciskami Back to review. Sprawdź zmianę podpowiedzi pola przy edycji.
2. Otwórz IMPACT MAP. Zmień element przez gałąź oraz przez pozycję w legendzie. Sprawdź, czy mapa pozostaje otwarta, bieżący element jest wyróżniony, a Outline pokazuje równocześnie status i zagrożenie.
3. Na ekranie IMPACTS wybierz Accept all suggestions. Wróć z CONFIRM do IMPACTS i wybierz Review individually. Znaczniki Accepted i pełny licznik powinny pozostać. Ostrzeżenie bez propozycji powinno mieć status Impact only i nie zwiększać licznika.
4. Zasymuluj automatyczną korektę, która zachowuje uzasadnioną zależność. Sprawdź, czy mapa nadal pokazuje jej krawędź. Zmień treść wcześniej zaakceptowanej propozycji i sprawdź status Revision required na mapie i w Outline.
5. Przejdź do TARS HOME i wznów przegląd. Otwórz i zamknij BIOS SETUP. Sprawdź, czy propozycja i decyzje z sesji pozostały. Powtórz wejście przez numer opcji zamiast przycisku.

## Przejście do Studio

Użyj osobnego projektu testowego. Generowanie historii i obrazów może wiązać się z kosztami.

1. Zapisz siedem sekcji Conceptu i zaakceptuj dziewięć sekcji Blueprintu. Zanotuj tytuł i treść jednej sekcji.
2. Otwórz Studio. Sprawdź złote przyciski i informację o Navigation Map. Wybierz Go back. Sprawdź, czy można dalej edytować plan.
3. Wejdź z mapy. Potwierdź Enter Writing Studio tylko raz. Po sukcesie sprawdź, czy Studio pokazuje Home i Map bez Back. Porównaj numerację w drzewie, nagłówku i Review Path. Tytuł i treść powinny odpowiadać oryginałowi.
4. Kliknij Map. Sprawdź kłódki, View original Concept, View original Blueprint oraz Continue writing. Przewiń oba podsumowania i sprawdź, czy przyciski nie zasłaniają treści. Sprawdź powrót przez Back do mapy oraz Return to Studio bezpośrednio do historii. Powrót do Studio nie powinien generować ponownie historii ani Blueprintu.
5. Otwórz starszą historię bez kopii. Sprawdź komunikat o brakującym planie i dostępność Studio.

## Rozmowa i relacje

1. Poproś o dwie wersje kwestii. Poproś o wyświetlenie pierwszej, a potem ostatniej. Ostatnia powinna pozostać aktywna.
2. Wyślij „Yes, but shorter”. Sprawdź, czy powstała poprawiona propozycja. „Display preview” powinno otworzyć podgląd bez zmiany historii.
3. Oceń wpływ, wróć do rozmowy, popraw tekst i otwórz nowy podgląd. Stara ocena nie może pozostać aktywna. Cancel edit usuwa szkic.
4. Utwórz nowy szkic. W drugiej sesji zapisz zmianę struktury tej samej historii. Po odświeżeniu wybierz Start a new draft. Poprzedniej wersji nie można zatwierdzić.
5. W pierwszej scenie dodaj relację dwóch obecnych postaci. W drugiej z jedną z tych postaci sprawdź oznaczenie indirect i brak możliwości odpięcia. W pierwszej odepnij relację. Pośrednia informacja może pozostać.

## Awarie na izolowanym środowisku

Sprawdź osobno błąd walidacji, awarię odpowiedzi Conceptu, zmianę planu w trakcie generowania, błąd zapisu po utworzeniu obrazów oraz utratę połączenia przy zatwierdzeniu transakcji. Po wycofaniu zapisu plan ma pozostać edytowalny. Przy nieznanym wyniku zapisu obrazy mają pozostać do sprawdzenia.

## Dwie sesje i kontrola generowania

1. Otwórz ten sam plan w dwóch sesjach. W B zmień tytuł. W A spróbuj zatwierdzić stary tytuł. Sprawdź odmowę i zachowanie tekstu z B. Powtórz dla zatwierdzania zbiorczego.
2. Zmień zasadę świata w Concept. Sprawdź, czy tekst planu pozostał i wymaga ponownego zatwierdzenia. Rozmowa bez zmiany pól powinna zachować akceptacje.
3. Na testowej bazie wymuś błąd drugiego zapisu podczas tworzenia projektu. Nie powinien pozostać osierocony projekt. Ponowienie z zajętym ID nie może odłączyć historii.
4. Przed otwarciem Studio wybierz dwa rozdziały po dwie sceny i sześć kwestii w scenach wieloosobowych. Prolog liczy się jako pierwszy rozdział. Zbyt krótka odpowiedź powinna prowadzić do ponowienia przed utworzeniem ilustracji.
5. Otwórz mapę w A i zakończ generowanie w B. W A otwórz Concept lub Blueprint. Powinno pojawić się podsumowanie bez edytora. Przy błędzie odczytu sprawdź, czy komunikat pozostaje widoczny po zniknięciu nakładki.
6. Zasymuluj błąd oceny elementu w Studio. Przed kliknięciem Retry review nie powinno być kolejnego automatycznego wywołania. Po sukcesie sprawdź, czy powrót do elementu korzysta z zapisanej sugestii.

## Final Story i użycie AI

- Otwórz READ STORY w My Stories, wybierz drugą scenę w spisie i przejdź do EDIT IN STUDIO. Studio otwiera tę samą scenę bez automatycznej recenzji. READ STORY ze Studio wraca do niej.
- Na stronie Home wybierz CONTINUE po ponownym uruchomieniu sesji. Czytnik wraca do ostatniej sceny. Final Story na mapie jest dostępne dla zapisanej historii.
- Sprawdź opowieść bez scen, scenę bez ilustracji oraz błąd odczytu ilustracji. Awaria ilustracji pozwala dalej czytać tekst.
- Otwórz ACCOUNT → AI USAGE dla dwóch kont. Wiersze należą tylko do bieżącego konta i miesiąca UTC. Odczyt czytnika i statystyk działa z zablokowanymi dostawcami modeli.
- Wykonaj python -m src.fable_realm.application.story_reader_service.

## Konto i My Stories

- Wykonaj python -m src.fable_realm.application.my_stories_service oraz python main.py --manual-tests.
- Na lokalnej instancji z podstawioną tożsamością i zapisanymi projektami zablokuj dostawców AI. Home jest dostępny dla gościa, a LOAD PROJECT, CONTINUE i wejście do Conceptu pokazują logowanie.
- Otwórz zapisaną historię przez LOAD PROJECT, zmień scenę, wróć do Home i użyj CONTINUE. Zamknij sesję i powtórz. Oczekiwany jest ten sam projekt i scena, bez nowej opowieści, ilustracji i recenzji AI.
- Otwórz zapisany Concept i Blueprint. Concept bez rozmowy czeka na START CONVERSATION. Blueprint otwiera TARS HOME i czeka na wznowienie recenzji. Przy błędzie odczytu projekt nie jest generowany.
- Zmień konto. My Stories i CONTINUE nie pokazują projektów poprzedniego użytkownika. Próba otwarcia, zmiany tytułu lub oznaczenia obcego projektu jako Completed kończy się odmową. Wylogowanie usuwa aktywny projekt i roboczy stan.
- Osobno na testowej bazie sprawdź account_schema.sql, powtórne logowanie tego samego subject oraz podgląd i transfer wybranych projektów. Prawdziwy powrót Google OIDC wymaga skonfigurowanego klienta i stanowi test integracyjny.

### Studio Initialization

We wszystkich terminalach TARSa (Concept, Story Record, Blueprint, Studio Initialization, Studio i BIOS Setup) sprawdź wejście i powrót z innej zakładki. Zielone przerywane separatory wewnątrz panelu odpowiedzi są całkowicie ukryte w pierwszej klatce. Odsłaniają się od lewej do prawej przez 600 ms równolegle z deszczem binarnym. Każda odsłonięta kreska zachowuje docelowy kolor i położenie. W sąsiednich panelach startują i kończą jednocześnie. Ramki i szare nagłówki są stałe. Zmiana suwaka, aktualizacja wartości i wiadomość na tej samej zakładce nie powtarzają animacji linii. Przy ograniczeniu ruchu linie są widoczne od razu.

Na lokalnym projekcie testowym z zatwierdzonym Blueprintem wybierz **Continue to Studio**. Poczekaj na zakończenie każdej animacji.

- Od pierwszej klatki widać ramki, zakładki i szare nagłówki kanałów. Zielone kontrolki odsłania deszcz binarny, potem obie kolumny równolegle pokazują treści informacyjne. TARS wypisuje powitanie, a potem komunikat o oczekiwaniu na konfigurację.
- Przy szerokim oknie linie nad **Recovery Protocol** i **Generation Analysis** mają tę samą wysokość. Przy wąskim oknie kanały ustawiają się jeden pod drugim, bez przewijania w poziomie.
- Zmień suwaki i sprawdź liczbę scen, poziom obciążenia i reakcję TARSa. Wróć z **BIOS Setup** i sprawdź, czy ustawienia otwarcia zostały zachowane, a powitanie wypisuje się od początku do końca.
- Wróć do Blueprintu i otwórz inicjalizację ponownie. Przy zaślepionej usłudze generowania sprawdź sekwencję odliczania i wygaszania, powrót po błędzie oraz ponowienie zakończone wejściem do Studio.

- W Studio Initialization sprawdź kremowe podświetlenie obu zakładek myszą i klawiaturą. Wszystkie cztery segmenty obciążenia powinny odsłaniać się w deszczu binarnym. W obu zakładkach szare ramki i nagłówki kanałów powinny być widoczne od pierwszej klatki. Po powitaniu komunikat o oczekiwaniu powinien się wypisać.
- W BIOS Setup wpisz `Help`, `Set humor to 60%`, `Be more honest`, `Save settings` i `Restore defaults`. Przy niezapisanej zmianie sprawdź `Wróć` oraz każdą z opcji zapisu, odrzucenia i anulowania. Sprawdź również `Back to Blueprint` i `Zaczynajmy`. Samo polecenie rozpoczęcia pokazuje podsumowanie i wybór dalszej akcji. Potwierdzenie sprawdzaj z zaślepioną usługą generowania.

- Porównaj górną krawędź ramki Studio Initialization z górną krawędzią linii postępu oraz boczne marginesy z tabelą Blueprint. W trakcie deszczu binarnego sprawdź, czy szare nagłówki są stale widoczne. Dwa kliknięcia **BIOS Setup** powinny zostawić tę zakładkę otwartą. **Studio Initialization** wraca do konfiguracji, a górne **Home**, **Map** i **Back** prowadzą odpowiednio do strony głównej, mapy i Blueprint.
