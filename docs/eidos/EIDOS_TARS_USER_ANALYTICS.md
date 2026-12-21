# THE AION 08 · TARS User AI Analytics

[Plan prac](EIDOS_ROADMAP.md) · [Architektura](EIDOS_ARCHITECTURE.md)

Zalogowany autor może otworzyć miesięczne statystyki pracy AI przez **TARS → ANALYTICS** obok BIOS SETUP lub przez **ACCOUNT → AI USAGE**. Oba wejścia otwierają ten sam dialog. Odczyt obejmuje bieżący miesiąc UTC, liczniki wejścia, wyjścia i sumy oraz zestawienie według operacji i modelu. Brakujące dane zachowują dotychczasowe oznaczenia.

Przycisk w terminalu inicjuje odczyt przez dedykowany fragment Streamlit. Przed zapytaniem dialog sprawdza aktualny zweryfikowany Google `sub` i wewnętrzny identyfikator konta rozpoznany przez aplikację. Przeglądarka wysyła wyłącznie żądanie otwarcia. Repozytorium filtruje zapytanie po aktualnym `user_id`. TARS i konto korzystają z tego samego serwisu i te same rekordy obowiązują w obu widokach.

Ścieżka odczytu obejmuje Concept, Blueprint, Studio, Creative Studio, Reading Room i Studio Initialization. Otwarcie nie wysyła formularza historii ani akcji `launch` z ekranu inicjalizacji. Wskaźniki pochodzą z AI Usage aplikacji, z PostgreSQL. Lokalna analityka EIDOS i dane Codexa zachowują odrębne źródło.

## Sprawdzenie

```powershell
python -B -m unittest discover -s tests -p test_tars_analytics.py -v
python -B -m src.fable_realm.ui.account_session
```

Dwa konta testowe mają odrębne sumy. Opóźnione otwarcie lub ponowne wykonanie dialogu po zmianie tożsamości ma zakończyć się przed zapytaniem. Gość, pusty okres, niepełne liczniki i awaria odczytu mają czytelne stany. Widok otwiera zapytanie dopiero na żądanie.

Ta dostawa udostępnia istniejący zakres miesięczny w terminalu. Historia okresów, filtrowanie projektów i rozbudowa podziału operacji obrazowych pozostają dalszym rozwojem AI Analytics.
