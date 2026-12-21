# Pakiety EIDOS strict v1

[Plan prac](EIDOS_ROADMAP.md) · [Podgląd](EIDOS_CORE.md) · [Zapis](EIDOS_APPLY.md) · [Historia](EIDOS_RECOVERY.md)

Pakiet opisuje zmianę względem sprawdzonych bajtów. Może zawierać wyłącznie dane JSON. Gotowy pakiet ma rozszerzenie `.eidos.json` i kodowanie UTF-8 bez BOM. Etap 05 udostępnia procedurę pracy z pakietami. Domyślna dostawa projektu nadal podlega AGENTS.md i AGENTS_INSTANT.md. Starsze skrypty `update_*.py` pozostają dostępne do decyzji o migracji po odbiorze.

## Obowiązkowe pola

| Pole | Wartość |
|---|---|
| `format` | Liczba całkowita `1`. |
| `min_engine` | Wersja `major.minor.patch`. Dla przykładów `"1.0.0"`. |
| `id`, `name`, `description`, `category` | Niepuste teksty. Stosuj stabilne ID zmiany, krótki tytuł, konkretny opis i kategorię, np. `bugfix`, `ui_animation` albo `testing`. |
| `files` | Od 1 do 32 różnych celów. Kolejność na liście określa kolejność publikacji. |

Nieznane pola i zduplikowane klucze wywołują błąd. Maksymalny rozmiar pakietu to 2 MiB. Łącznie można zadeklarować do 256 operacji, licząc każdy nowy plik jako jedną. Źródło i każdy wynik pośredni mogą mieć do 2 MiB. Ścieżki są względne wobec katalogu głównego projektu, z separatorem `/`, i przechodzą lokalną politykę celów. Katalog nadrzędny musi już istnieć.

| Rodzaj | Dokładne pola | Reguła |
|---|---|---|
| Edycja | `path`, `before`, `after`, `replace` | Dwa różne SHA-256 po 64 cyfry oraz niepusta lista obiektów `{"old": "...", "new": "..."}`. Silnik wymaga dokładnie jednego dopasowania `old` w bieżącym wyniku. |
| Dodanie | `path`, `create` | Pełna treść nowego pliku UTF-8. Plik o identycznych bajtach jest już zastosowany, a inna istniejąca treść powoduje konflikt. |

W fragmentach `replace` używaj LF zapisywanego w JSON jako `\n`. EIDOS dostosuje go do jednolitych LF albo CRLF źródła i zachowa pozostałe bajty, w tym BOM. Zastąpienia działają kolejno, więc po każdym zmienia się wejście następnego. Pusty `new` usuwa fragment, a dodanie przed lub po fragmencie zachowuje go w `new`. Dla `create` tekst stanowi dokładną docelową zawartość. Dopisz `\n` na końcu tylko wtedy, gdy jest wymagane.

## Codex

1. Potwierdź katalog i odczytaj aktualne bajty wszystkich celów. Sprawdź zmianę lokalną względem HEAD oraz dopuszczalność ścieżek.
2. Przygotuj krótkie, jednoznaczne zastąpienia. Zbuduj oczekiwane wyniki w pamięci, z zachowaniem BOM i końców linii. Oblicz SHA-256 stanu przed i po. Zapisz oczekiwany skrót również wtedy, gdy cała baza jest dostępna tylko na izolowanej kopii.
3. Uruchom `check` i `preview`. Porównaj diff z zamiarem i wykonaj test zachowania. Raportuj bazę, ścieżki, testy i nieweryfikowalne elementy. W projekcie stosuj `apply` po decyzji właściciela.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'ścieżka/do/pliku'
python eidos.py check 'update_nazwa.eidos.json'
python eidos.py preview 'update_nazwa.eidos.json'
```

Obliczaj `after` z bajtów oczekiwanego wyniku przygotowanego w pamięci lub na osobnej kopii. Edytor, konwersja końców linii i przejście przez tekst w czacie mogą zmienić skrót. Weryfikuj ten sam plik, na którym ma działać pakiet.

## Instant

Przekaż aktualne fragmenty, ścieżki, oczekiwaną zmianę oraz informację o kodowaniu. Przy dostępie jedynie do fragmentów lub widoku GitHuba poproś o propozycję `old` i `new` ze wskazaniem plików. Taką propozycję uzupełnij lokalnie na pełnych bajtach i przepuść przez preflight. Brak obu zweryfikowanych skrótów blokuje dostawę strict dla edycji. Zmiana skrótu po konflikcie wymaga ponownego odczytu i oceny diffu.

Poniższy prompt uzupełnia reguły dostępne już w projekcie.

> Przygotuj pakiet EIDOS strict v1 dla opisanej zmiany. Pokaż zakres i oczekiwany wynik każdego celu. Jeżeli nie masz dokładnych bajtów obu wersji i nie możesz zweryfikować SHA-256, podaj tylko propozycję replace lub create do lokalnego dokończenia. Dla każdej edycji wskaż fragment wymagający sprawdzenia.

Nowy plik może zostać opisany samym `create`. O tym, czy lokalny katalog istnieje i czy ścieżka jest wolna, decyduje preflight.

## Wynik kontroli i decyzja

| Wynik | Co oznacza |
|---|---|
| `READY` | Wszystkie cele mają właściwą bazę, wynik i wymagane kontrole. |
| `ALREADY APPLIED` | Wszystkie bieżące cele odpowiadają wynikowi. |
| `CONFLICT` lub `CONFLICT / PARTIAL_STATE` | Baza jest inna lub tylko część celów odpowiada wynikowi. Ustal aktualne bajty. |
| `ERROR` | Odczytaj przyczynę, np. błędne pole, zła ścieżka, niejednoznaczny fragment albo niezgodność sumy wyniku. |

Po akceptacji diffu `apply` sprawdza jeszcze raz cały pakiet. Udane wykonanie można odnaleźć w `history`, odczytać z `show` i cofnąć przez `rollback` według identyfikatora. `READY` potwierdza zakres raportowanych kontroli. Test działania funkcji pozostaje osobną próbą.

## Przykłady izolowane

Każdy przykład uruchamiaj na świeżej kopii repozytorium z osobnym `LOCALAPPDATA`. Pakiety celowo współdzielą pliki wejściowe w `tests/eidos/fixtures/workflow/`.

| Przykład | Zakres |
|---|---|
| [edit_text](examples/edit_text.eidos.json) | Jedno zastąpienie istniejącego tekstu. |
| [create_note](examples/create_note.eidos.json) | Dodanie jednego pliku. |
| [multi_file](examples/multi_file.eidos.json) | Dwie edycje i dodanie pliku. |
| [Journey Hover](examples/journey_hover.eidos.json) | Historyczny przypadek CRLF. Na pliku po poprawce daje `ALREADY APPLIED`. |

```powershell
python eidos.py check docs/eidos/examples/multi_file.eidos.json
python eidos.py preview docs/eidos/examples/multi_file.eidos.json
python eidos.py apply docs/eidos/examples/multi_file.eidos.json
python eidos.py history
```

Test odbiorowy porównuje każdy z trzech nowych przykładów z odpowiednikiem utworzonym z wersjonowanego szablonu starego skryptu. Obie metody dostają identyczne wejście. Porównywane są wszystkie pliki testowe, a brak `before` lub `after` jest osobnym scenariuszem odmowy.

```powershell
python -B -m unittest discover -s tests/eidos -p test_workflow_examples.py -v
```
