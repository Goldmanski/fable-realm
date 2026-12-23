# EIDOS 13F · Statystyki bieżącego zadania

Zakładka Statystyki w rozszerzeniu odświeża widok co cztery sekundy,
kiedy jest otwarta. Dane są przypisane do zadania aktualnej rozmowy.
Serwer odczytuje SQLite po uwierzytelnieniu istniejącym tokenem EIDOS.
Do zapytania trafia ID zadania. Odpowiedź zawiera liczniki i etykiety modeli.

- Odpowiedzi to zarejestrowane odczyty szkiców oraz próśb o pliki.
- Dodatkowe ZIP-y mają osobne liczniki przygotowania i dołączenia do szkicu.
- Walidacja rozróżnia podgląd i budowanie oraz pomyślne, odrzucone i niedostępne sprawdzenia.
- Zużycie raportowane pochodzi z ostatniej obserwacji typu reported dla każdego wywołania. Obok licznika widać pokrycie pomiaru. Brak danych pozostaje brakiem danych, a rzeczywiste zero jest wyświetlane jako zero.
- Szacunek treści przelicza rozmiar źródeł i bieżącego szkicu na około jeden token na cztery bajty UTF-8. Dodatkowy ZIP zwiększa rozmiar kontekstu po dołączeniu. Konteksty przygotowane we wcześniejszej wersji mogą nie mieć pomiaru rozmiaru. Szacowane wartości opisują przygotowane materiały, bez doliczania historii rozmowy, instrukcji dostawcy i narzutu jego formatu.

Estymacja szkicu powstaje lokalnie w rozszerzeniu. Odczyt statystyk nie
zapisuje pomiarów i nie korzysta z raportu historycznej oszczędności
pakietów ani z liczników innych zadań.
