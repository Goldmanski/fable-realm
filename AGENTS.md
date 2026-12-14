# Fable Realm — zasady rozwoju

Projekt służy do nauki Pythona i projektowania aplikacji. Rozwijaj aktywną aplikację uruchamianą z main.py. Zachowaj app.py jako historyczny przykład.

## Czytelność

- Stawiaj czytelność ponad zwięzłość. Używaj opisowych nazw, prostych warunków, zmiennych pomocniczych i klasycznych pętli. Ograniczaj zagnieżdżenia. Preferuj dodatnie warunki i jawne sprawdzenie obu granic zakresu.
- Przyjmij orientacyjny cel 90/10. W około dziewięciu na dziesięć miejsc wybieraj jawny przepływ zamiast wyrażenia warunkowego, comprehension, generatora lub continue. Pozostawiaj wartościowe przykłady w wybranych modułach. Obok każdego przykładu wyjaśnij kolejność odczytywania oraz cel konstrukcji. Nie komplikuj kodu dla samej statystyki.
- Zachowuj możliwości aplikacji, bezpieczeństwo, walidację, dostępność i wygląd. Uzasadniona bardziej zaawansowana konstrukcja jest dopuszczalna. Unikaj klas, dekoratorów, metod i optymalizacji, które niczego nie upraszczają.
- Grupuj funkcje w logiczne sekcje z komentarzami jak w pozostałych modułach. Kod, komentarze i interfejs pisz po angielsku. Komentarze powinny tłumaczyć cel mniej oczywistych decyzji.

## Nazewnictwo i odpowiedzialność

- Pliki Python powinny mieć unikatowe nazwy w całym pakiecie z wyjątkiem __init__.py. Ekrany kończą się na _page.py. Moduły zajmujące się TARS-em zaczynają się od coauthor_. Dodaj nazwę obszaru i rolę, np. coauthor_blueprint_service.py. Domena pozostaje niezależna od asystenta.
- Zachowaj kierunek zależności opisany w ARCHITECTURE.md. Po zmianie nazwy sprawdź importy, mocki, dokumentację i odwołania do zasobów. Zachowuj stabilne klucze widżetów.
- Przed zmianami sprawdzaj lokalny stan projektu. Nie usuwaj zmian autora, istniejących scenariuszy ani edukacyjnych wydruków. Nie zapisuj sekretów w kodzie i logach.

## Testy

Na dole każdego modułu utrzymuj jedną sekcję MANUAL TESTS. Wplataj nowe przypadki w kolejność istniejących testów. Wykonuj operację raz, wypisuj wynik przez print i sprawdzaj go przez assert. Dla efektów wizualnych podaj krótkie kroki i oczekiwany wynik. Oddziel testy lokalne od wywołań płatnych usług oraz zapisów w bazie. Sprawdź również przepływy z MANUAL_TESTS.md.
