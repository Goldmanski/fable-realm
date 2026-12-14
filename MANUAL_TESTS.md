# Testy manualne Fable Realm

## Bez usług zewnętrznych

Uruchamiaj polecenia w katalogu głównym projektu, w środowisku aplikacji. Do lokalnej kontroli użyj poniższych poleceń. Testy integracyjne wymagają jawnej flagi `--integration-tests`. Uruchamiaj je tylko na izolowanej bazie z testowymi danymi dostępowymi. Mogą zapisywać dane i generować koszty. Flaga `--local-tests` pomija tę część.

```powershell
python main.py --manual-tests
python -m src.fable_realm.domain.blueprint_section
python -m src.fable_realm.infrastructure.database_ids
python -m src.fable_realm.infrastructure.concept_repository --local-tests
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
