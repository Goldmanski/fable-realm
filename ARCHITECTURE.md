# Fable Realm — architektura

Punktem wejścia jest main.py. Funkcja create_services w bootstrap.py tworzy współdzielone usługi. Dane autora, wybór elementów i szkice pozostają w sesji. LOCAL_USER_ID służy do pracy lokalnej. Przed udostępnieniem aplikacji wielu osobom potrzebne jest uwierzytelnianie.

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

## Spójność

Odczyt historii i rewizji przebiega we wspólnej migawce REPEATABLE READ. Zapis struktury sprawdza właściciela i rewizję pod blokadą. Wygenerowane rozdziały muszą mieć sceny. Edytor pozwala na puste szkice robocze. Mówcy i obaj uczestnicy jawnej relacji muszą należeć do sceny. Powiązania pośrednie mają charakter informacyjny.

## Spójność planu i pierwszej historii

Projekt i pierwszy Concept powstają w jednej transakcji. Zapis Conceptu i Blueprintu blokuje najpierw rekord projektu, a potem porównuje wersję wiersza PostgreSQL (`xmin`) z wersją odczytaną przed edycją. To krótkotrwały znacznik współbieżności. Nie służy do odtwarzania historii zmian. Zmiana treści Conceptu cofa zatwierdzenia planu i zachowuje jego tekst. Po udanym wejściu do Studio mapa udostępnia pierwotne podsumowania tylko do odczytu.

`OpeningRequirements` dotyczy jednej próby wejścia do Studio wraz z jej ponowieniami. Wymagania trafiają do generatora i walidatora. Nie ograniczają późniejszej edycji szkiców. Usunięcie sceny lub rozdziału zachowuje zasoby ilustracji w historii. Nie usuwa obiektów z magazynu Spaces.
