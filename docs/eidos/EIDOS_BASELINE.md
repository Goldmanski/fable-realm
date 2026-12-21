# EIDOS 01A · Punkt odniesienia Codexa

[Plan prac](EIDOS_ROADMAP.md) · [Kontrakty](EIDOS_CONTRACTS.md) · [Core & Preflight](EIDOS_CORE.md)

Uruchom w katalogu THE AION i wskaż jeden plik sesji Codexa z tego katalogu roboczego. Przykład PowerShell:

```powershell
python eidos.py import-codex 'C:/ścieżka/do/rollout-2026-12-21-…jsonl' --workflow legacy
```

Pliki klienta są zwykle w `%USERPROFILE%/.codex/sessions` lub `archived_sessions`. Wybierz sesję obejmującą pracę, którą chcesz uwzględnić. Import zweryfikuje katalog z nagłówka. Możesz powtórzyć polecenie po dopisaniu nowych zdarzeń albo podać przeniesiony, zgodny plik tej samej sesji. `legacy` to domyślny sposób pracy przed migracją. Dla porównania użyj nowych sesji z `--workflow eidos`. Etykieta opisuje całą sesję i jest stała po pierwszym imporcie. Do porównań wybieraj podobne zadania i osobne sesje dla obu metod.

Jawne polecenie tworzy lub uzupełnia `%LOCALAPPDATA%/FableRealm/eidos/analytics.db`. Na innym koncie systemowym baza ma osobną lokalizację. Version i check korzystają z dotychczasowej ścieżki bez zapisu. Baza używa biblioteki standardowej Pythona i własnej wersji schematu. Dane produkcyjne aplikacji mają osobny magazyn.

| Dane | Co trafia do bazy |
|---|---|
| Sesje i tury | ID techniczne, nazwa projektu, wersja klienta, czas, etykieta workflow, stan zakończenia, model i effort, gdy są dostępne. |
| Tokeny | Przyrosty liczników, cache, reasoning, ostatnie wejście, okno kontekstu i jakość próbki. Miary z niepewnym przypisaniem do tury pozostają na poziomie sesji. |
| Limity | Odczyty obu zgłaszanych okien z czasem obserwacji, długością, zużyciem i resetem. Odczyt dotyczy konta w danej chwili. |
| Punkt wznowienia | Pozycja, skrót ostatniej kompletnej linii i ostatnie liczniki. Wspólna transakcja SQLite zapisuje próbki oraz punkt wznowienia. |

Niepełna końcowa linia czeka na następny import. Uszkodzona pełna linia, skrócony plik, zmieniona kotwica lub próba zmiany etykiety sesji powodują odmowę. Import utrwala pola z jawnej listy. Prompty, odpowiedzi, wyjście narzędzi, pełna ścieżka sesji i dane logowania nie trafiają do SQLite ani podsumowania. Dane wejściowe traktuj jako metadane prywatnego środowiska pracy.

Reset licznika daje próbkę bez wartości i nową bazę przyrostów. Przy rozbieżności z ostatnim wywołaniem przechowywany przyrost ma znacznik coverage_gap, bez przypisania do tury. Brak licznika ma wartość NULL. Suma raportu obejmuje dostępne wartości także z próbek o niepełnym przypisaniu. Cache stanowi część wejścia, a raportowane rozumowanie może być częścią wyjścia. Suma tokenów sesji stanowi punkt odniesienia. Procent limitu, oszczędności i wpływ na czas pracy wymagają osobnych porównań.

```powershell
python -B -m unittest discover -s tests/eidos -v
```

01A obsługuje lokalny format JSONL potwierdzony w audycie 00A. [Obserwację przez App Server](EIDOS_CODEX_APP_SERVER.md) można uruchomić oddzielnie. [Raporty](EIDOS_REPORTS.md) odczytują pomiary z bazy. Łączenie tur z aktualizacjami pozostaje osobnym zadaniem.
