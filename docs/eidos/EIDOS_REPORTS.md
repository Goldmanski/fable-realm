# EIDOS 06 · Raporty analityczne

[Import Codexa](EIDOS_BASELINE.md) · [Pomiar dostawy](EIDOS_DELIVERY_METRICS.md) · [Plan prac](EIDOS_ROADMAP.md)

Raport czyta lokalne SQLite i wyświetla wynik w terminalu. Uruchom go z katalogu głównego projektu.

```powershell
python eidos.py report --from 2026-12-01 --to 2027-01-01 --group-by month
python eidos.py report --from 2026-12-01 --to 2027-01-01 --group-by category
python eidos.py report --from 2026-12-01 --to 2027-01-01 --group-by model
```

Obie granice są opcjonalne. Raport przyjmuje dni UTC w formacie `YYYY-MM-DD`. `--from` obejmuje pierwszy dzień, a `--to` wyłącza wskazany dzień. Dostępne grupowania to `total` (domyślne), `day`, `week` (od poniedziałku UTC), `month`, `category` i `model`.

| Źródło | Zakres i miary |
|---|---|
| Tokeny Codexa | Próbki według UTC odczytu. Suma raportowanych przyrostów wejścia, cache, wyjścia, rozumowania i licznika łącznego. Podano liczbę próbek z licznikiem łącznym oraz liczby luk i resetów. |
| Dostawy | Zdarzenia według dnia wykonania `apply`. Rozmiary skryptu wzorcowego i JSON są sumowane oddzielnie dla każdej metody porównania. Różnica może być dodatnia, zerowa albo ujemna. |

Cache należy do wejścia, a rozumowanie może należeć do wyjścia. Kolumna Total sumuje zapisane liczniki łączne. Zero jest dostępną wartością, a `N/A` oznacza brak pomiaru dla danej kolumny. Próbki bez przypisanego modelu pojawiają się w grupie `(unknown)`. Statystyki obejmują wyłącznie zaimportowane próbki, więc nie odtwarzają całego wykorzystania planu Plus.

Próbki Codexa nie mają kategorii aktualizacji. Przy grupowaniu kategorii ich blok pokazuje sumy okresu. Dostawy nie mają powiązania z modelem. Przy grupowaniu modeli ich blok pokazuje sumy według metody. Raport wiąże dostawy z bieżącą kopią repozytorium. Do zawężenia sesji Codexa używa zapisanej nazwy projektu, więc sesje z kopii o tej samej nazwie mogą zostać pokazane razem.

## Jak odczytać redukcję i wycofania

Redukcja grupy to `100 × (suma bajtów skryptów − suma bajtów JSON) / suma bajtów skryptów`. Przykładowo 1 000 B skryptów i 820 B JSON daje 180 B oszczędności i 18% redukcji. Raport pokazuje tę proporcję oddzielnie dla każdej metody.

Późniejszy rollback nie usuwa historycznego pomiaru dostawy. Kolumna Rolled back pokazuje osobno dostawy obecnie cofnięte według manifestów, również gdy rollback wykonano po raportowanym okresie. Cofnięcie samego rollbacku przywraca poprzedni stan. Przy braku manifestu, problemie z historią lub niedokończonym przywracaniu stan może być nieznany. Raport zachowuje wtedy historyczne bajty i podaje liczbę rekordów w Unknown state.

Raport otwiera istniejącą bazę w trybie odczytu. Brak pliku daje komunikat, a baza v1 pokazuje dostępne tokeny bez migracji i bez odczytu nieistniejącej tabeli dostaw. Tworzenie i aktualizacja schematu pozostają częścią importu Codexa lub zapisu pomiaru dostawy.

```powershell
python -B -m unittest discover -s tests/eidos -p test_reports.py -v
```
