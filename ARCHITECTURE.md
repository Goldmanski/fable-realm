# Fable Realm — architektura

Punktem wejścia jest main.py. Funkcja create_services w bootstrap.py tworzy współdzielone usługi. Dane autora, wybór elementów i szkice pozostają w sesji. Projekty należą do kont uwierzytelnionych przez Google.

| Warstwa | Odpowiedzialność |
|---|---|
| domain | Obiekty historii, reguły zmian, dane pierwotnego planu oraz powiązania dialogu |
| application | Przypadki użycia, przebieg generowania, rozmowa, walidacja i przygotowanie podglądu |
| ai | Dostawcy, osobowości i schematy odpowiedzi |
| infrastructure | PostgreSQL, repozytoria, obrazy i DigitalOcean Spaces |
| ui | Strony, formularze, nawigacja, sesja oraz zasoby assets/interface |

## Od planu do historii

1. Concept zapisuje sekcje i kompletną wymianę wiadomości w jednej transakcji po uzyskaniu odpowiedzi AI.
2. Blueprint dzieli ekran na overview, editor, stan, układ i panel współautora. Akceptacja sekcji otwiera dostęp do potwierdzenia przejścia.
3. StudioService sprawdza właściciela projektu. Dla nowej historii wymagane jest potwierdzenie. Generator ma trzy podejścia do błędów GeneratedStoryValidationError. Błędy połączeń i inne wyjątki nie są błędami treści.
4. StoryOriginService zachowuje wartości siedmiu sekcji Conceptu, dziewięciu sekcji Blueprintu i czas wykonania kopii. StoryOriginRepository sprawdza rewizje po generowaniu. Zapis kopii, historii, przypisania projektu i usunięcie roboczego Blueprintu odbywają się we wspólnej transakcji. Po błędzie sprawdzamy wynik zapisu przed usunięciem ilustracji.
5. Ustawione story_id oznacza pracę w Studio. Studio udostępnia Home i Map. Map prowadzi do podsumowań i Studio. Back w podsumowaniu otwiera mapę. Repozytoria blokują zapis planu dla takiego projektu. Starsze projekty mogą pokazać jedynie zachowany Concept. Brakujące dane nie są odtwarzane przez AI.

## Baza i uruchomienie

Dodatkową tabelę PostgreSQL definiuje src/fable_realm/infrastructure/story_origins.sql. Przy pierwszej inicjalizacji historii aplikacja sprawdza obecność tabeli i w razie potrzeby wykonuje ten skrypt przed wywołaniem generatora. Jeżeli rola aplikacji nie ma uprawnienia CREATE, administrator może wcześniej uruchomić skrypt i przyznać aplikacji SELECT oraz INSERT. Tabela wymaga istniejącej story_projects z tekstowym id. Zachowaj plik SQL przy wdrożeniu. Kod nie wykonuje migracji przy samym imporcie modułów.

Z katalogu projektu uruchom python -m streamlit run main.py. Po podmianie modułów zrestartuj proces Streamlit, aby odświeżyć importy i cache_resource.

## TARS

- ui/coauthor_studio.py obsługuje panel. application/coauthor_conversation_service.py interpretuje wiadomości. ai/coauthor_conversation_schema.py opisuje odpowiedź modelu.
- coauthor_changes.py utrzymuje wersje i intencje. Obejrzenie poprzedniej wersji nie zmienia aktywnej propozycji. W przypadku utraty aktualności szkicu autor może zobaczyć jego treść i rozpocząć nowy.
- coauthor_editing.py waliduje zmianę na kopii. domain/story_impact.py ustala lokalny kontekst. coauthor_impact_assessment.py sprawdza cytaty i przypisuje poziomy I–II. coauthor_impact_dialog.py zarządza podglądem i anulowaniem.
- Aktualne dane historii są nadrzędne. Pierwotny plan jest pomocniczym kontekstem rozmowy. Analiza wpływu pozostaje ograniczona do wskazanych elementów. Poziom III, Solve i ostateczne zatwierdzanie zmian dialogu są planowane osobno.

## Przegląd zmian w Concept

- `concept_workspace.py` obsługuje wejście z terminala i stan Streamlit. `coauthor_concept_review.py` renderuje widoki oraz tłumaczy opcje terminala na akcje. Reguły kolejki, przenoszenie decyzji po rewizji, statusy i licznik znajdują się w `application/coauthor_concept_review_state.py`. Ten moduł nie korzysta ze Streamlit ani z usług zewnętrznych.
- `ConceptService` przyjmuje wiadomość, zbiera dane lub przygotowuje propozycję i zapisuje wymianę. `CoauthorConceptService` buduje instrukcje TARSa, wywołuje model i przeprowadza kontrolę spójności. Propozycja może objąć zmiany zarówno w Concept, jak i w istniejącym Blueprint.
- `pending_changes` przechowuje treść przed i po zmianie, pochodzenie korekt (`_adjustments`) oraz ocenę wpływu (`_impact`). Pole `depends_on` zawiera klucze bezpośrednich zależności wskazanych w ocenie. Starsze propozycje mogą tego pola nie mieć. Mapa wyświetla wtedy elementy dostępne do przeglądu bez domyślnych połączeń.
- Akceptacja w przeglądzie dotyczy propozycji w bieżącej sesji. `CONFIRM` zatwierdza propozycję i dopiero wtedy zapisuje treść w rejestrze. Nawigacja zachowuje dotychczasowe decyzje. Zmiana tekstu lub oceny może skierować zaakceptowany element do ponownego przeglądu.
- Mapa i Outline pokazują decyzję o propozycji obok poziomu zagrożenia. Ostrzeżenie bez propozycji tekstu ma status `Impact only` i nie wchodzi do licznika decyzji. Licznik `Confirmed` w Outline dotyczy zatwierdzonych sekcji rejestru.
- Odczyt projektu, Conceptu i rozmowy korzysta z jednego połączenia i migawki `REPEATABLE READ`. Przejściowy błąd połączenia może ponowić odczyt raz. Zapis zmian i wiadomości ma własną transakcję. Przy pierwszym zapisie propozycji repozytorium sprawdza kolumnę `concepts.pending_changes` i dodaje ją w starszej bazie, jeśli jej brakuje. W środowisku bez uprawnienia `ALTER` kolumnę musi zapewnić administrator bazy.

## Spójność

Odczyt historii i rewizji przebiega we wspólnej migawce REPEATABLE READ. Zapis struktury sprawdza właściciela i rewizję pod blokadą. Wygenerowane rozdziały muszą mieć sceny. Edytor pozwala na puste szkice robocze. Mówcy i obaj uczestnicy jawnej relacji muszą należeć do sceny. Powiązania pośrednie mają charakter informacyjny.

## Spójność planu i pierwszej historii

Projekt i pierwszy Concept powstają w jednej transakcji. Zapis Conceptu i Blueprintu blokuje najpierw rekord projektu, a potem porównuje wersję wiersza PostgreSQL (`xmin`) z wersją odczytaną przed edycją. To krótkotrwały znacznik współbieżności. Nie służy do odtwarzania historii zmian. Zmiana treści Conceptu cofa zatwierdzenia planu i zachowuje jego tekst. Po udanym wejściu do Studio mapa udostępnia pierwotne podsumowania tylko do odczytu.

`OpeningRequirements` dotyczy jednej próby wejścia do Studio wraz z jej ponowieniami. Wymagania trafiają do generatora i walidatora. Nie ograniczają późniejszej edycji szkiców. Usunięcie sceny lub rozdziału zachowuje zasoby ilustracji w historii. Nie usuwa obiektów z magazynu Spaces.

## Konto oraz zapisane projekty

Streamlit sprawdza tożsamość w Google OIDC. account_session.py przekazuje zweryfikowany identyfikator Google do UserAccountRepository. Adres e-mail jest danymi profilu. PostgreSQL nadaje kontu stały identyfikator używany przy wszystkich operacjach projektu. Zmiana konta i wylogowanie czyszczą stan bieżącej sesji. Natywne wylogowanie Streamlit usuwa cookie tej przeglądarki. Już otwarte pozostałe karty utrzymują własne sesje do ich przeładowania.

LOAD PROJECT otwiera My Stories. CONTINUE korzysta z ostatniej udanej wizyty. Na koncie bez zapisanych wizyt wybiera pierwszy projekt w stabilnej kolejności identyfikatorów. Usługi rozwiązują etap na podstawie aktualnego stanu projektu. W Studio zapisywany jest też rozdział i scena. Gdy scena już nie istnieje, Studio wybiera pierwszą dostępną. Concept bez rozmowy udostępnia jawny przycisk rozpoczęcia. Zapisany Blueprint ląduje na TARS HOME, skąd autor może wznowić recenzję. Wejście do zapisanego Studio korzysta z istniejącego story_id i odtwarza scenę bez przywracania zaznaczenia elementu do automatycznej oceny.

### Konfiguracja Google i bazy

1. Na docelowej bazie wykonaj account_schema.sql z katalogu infrastructure po utworzeniu story_projects. Aplikacji przyznaj SELECT, INSERT i UPDATE na user_accounts oraz project_activity, a także obecne uprawnienia do story_projects. Zainstaluj zależności z requirements.txt.
2. W konfiguracji klienta sieciowego Google dodaj dokładny adres powrotu. Dla local dev jest to http://localhost:8501/oauth2callback, dla wdrożenia adres HTTPS aplikacji z końcówką /oauth2callback.
3. Ustaw sekcje [auth] i [auth.google] w lokalnym .streamlit/secrets.toml lub w sekretach wdrożenia.

```toml
[auth]
redirect_uri = "http://localhost:8501/oauth2callback"
cookie_secret = "<losowy sekret>"

[auth.google]
client_id = "<identyfikator klienta Google>"
client_secret = "<sekret klienta Google>"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Po powrocie z Google użytkownik trafia na Home. Zalogowanie jest potrzebne, aby utworzyć lub otworzyć projekt. Historyczny app.py ma osobną konfigurację.

### Przeniesienie wcześniejszych projektów

Po pierwszym logowaniu odczytaj wewnętrzny identyfikator konta z user_accounts. W uprawnionej sesji administracyjnej ustal identyfikatory wybranych projektów z story_projects dla właściciela local_dev_user. Uruchom podgląd, sprawdź tytuły i wykonaj transfer tego samego zestawu z --apply.

```text
python -m src.fable_realm.infrastructure.legacy_project_transfer --account-id ACCOUNT_UUID PROJECT_ID
python -m src.fable_realm.infrastructure.legacy_project_transfer --apply --account-id ACCOUNT_UUID PROJECT_ID
```

Po transferze sprawdź odczyt Conceptu, zapisanej historii i ilustracji na docelowym koncie. Historyczne metryki AI i niezależna biblioteka zasobów pozostają powiązane z pierwotnym użytkownikiem. My Stories pokazuje tekstowe karty.

## Final Story i użycie AI

Final Story odczytuje bieżącą zapisaną wersję historii po sprawdzeniu właściciela. Sceny zachowują kolejność rozdziałów i scen z bazy. Tekst i zapisane dialogi czytnik pokazuje osobno. Ilustracje odczytuje ze znanych kluczy historii. Odczyt i nawigacja nie uruchamiają modeli. Continue wraca do ostatniej sceny w czytniku lub w Studio. Przed wdrożeniem na istniejącej bazie uruchom ponownie account_schema.sql, aby rozszerzyć ograniczenie project_activity o final_story.

Panel konta pokazuje miesięczne użycie w UTC z ai_usage_records, pogrupowane według rodzaju operacji i modelu. Jawny identyfikator z operacji ma pierwszeństwo, a nowe zapisy bez niego mogą przejąć właściciela po identyfikatorze projektu. Historyczne wiersze bez konta nie są przypisywane wstecz. Liczby dotyczą zarejestrowanych odpowiedzi i nie są rachunkiem ani limitem.
