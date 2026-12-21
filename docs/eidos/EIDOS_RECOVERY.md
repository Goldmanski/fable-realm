# EIDOS 04 · Historia i przywracanie

[Safe Apply](EIDOS_APPLY.md) · [Plan prac](EIDOS_ROADMAP.md) · [Kontrakty](EIDOS_CONTRACTS.md)

Z katalogu głównego projektu wykonaj kolejno:

```powershell
python eidos.py history
python eidos.py show '<run_id>'
python eidos.py rollback '<run_id>'
```

Skopiuj pełne `run_id` z historii. History pokazuje wykonania bieżącej kopii repozytorium i ich stany. Show odczytuje manifest, pokazuje lokalizację kopii i archiwum, a następnie sprawdza aktualny stan każdego celu.

| Wynik show | Znaczenie |
|---|---|
| BASE | Aktualny plik lub jego brak odpowiada stanowi przed wykonaniem. |
| RESULT | Aktualny plik lub jego brak odpowiada wynikowi wykonania. |
| DIVERGED | Stan odpowiada innym bajtom lub innej obecności pliku. |
| UNAVAILABLE | Odczyt lub sprawdzenie celu nie powiodły się. |
| backup PASS / FAIL / N/A | Kopia ma oczekiwaną sumę, nie przeszła weryfikacji albo cel nie istniał przed wykonaniem. |

History i show działają bez zapisu. Dane pochodzą z manifestów pod `%LOCALAPPDATA%/FableRealm/update-backups/<run_id>/`. Baza SQLite służy wyłącznie statystykom dostaw i pracy z AI.

## Przywracanie

Rollback przyjmuje zakończone wykonanie `APPLIED` z tej samej kopii repozytorium. Pod blokadą sprawdza bieżący wynik i komplet kopii przed pierwszym zapisem. Rozbieżność choćby jednego celu blokuje całą operację. Sprawdza też ponownie bajty tuż przed publikacją. Przywraca wcześniejsze bajty, a pliki utworzone przez wybrane wykonanie usuwa po potwierdzeniu zgodności. Błąd w połowie powoduje wycofanie samych zmian przywracania.

Udane przywracanie ma nowy `run_id`, manifest z `kind=rollback` i pole `reverts_run_id`. Kopie z tego wykonania przechowują stan sprzed przywrócenia. W razie potrzeby można wybrać ten nowy identyfikator i przejść te same kontrole, by odwrócić przywracanie. Metryki historycznego apply są zachowane bez dodawania nowej dostawy.

Gdy wykonanie przerwano w PREPARED lub APPLYING albo pozostał stan RECOVERY_REQUIRED, sprawdź je poleceniem show. Porównanie BASE, RESULT i DIVERGED służy diagnostyce, a zapis jest zablokowany do wyjaśnienia. Brak lub uszkodzenie manifestu wymaga sprawdzenia wskazanego katalogu. Automatyczne dokończenie przerwanej operacji leży poza zakresem tego polecenia.

Na izolowanych kopiach sprawdzono przywrócenie bajtów, usunięcie tylko utworzonych plików, odwrócenie przywrócenia, odmowę po późniejszej edycji, uszkodzoną kopię, obcy klon, brak manifestu i diagnostykę po wymuszonym przerwaniu.
