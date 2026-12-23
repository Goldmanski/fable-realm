# EIDOS 03A · Pomiar rozmiaru dostawy

[Safe Apply](EIDOS_APPLY.md) · [Punkt odniesienia Codexa](EIDOS_BASELINE.md) · [Plan prac](EIDOS_ROADMAP.md)

Po stanie `APPLIED` silnik porównuje rzeczywiste bajty wejściowego pakietu JSON z hipotetycznym samodzielnym skryptem `update_*.py` dla tych samych operacji. Raport pokazuje oba rozmiary, ich różnicę w bajtach i procent redukcji. Ujemna różnica oznacza większy pakiet JSON.

## Metoda

`legacy-template-v1` używa zamrożonej kopii `src/fable_update_template.py` z audytu. Silnik sprawdza jej SHA-256, uzupełnia HASHES, EDITS i ADDS w pamięci, a następnie koduje taki plik jako UTF-8. Dla edycji bierze LF lub CRLF ze zweryfikowanej kopii pierwotnego pliku. Pomiar JSON obejmuje dokładne bajty dostarczonego pakietu, także jego odstępy. Porównanie wskazuje różnicę reprezentacji. Polecenie apply pozostawia pola tokenów puste. Raport 13E może je uzupełnić dla zweryfikowanych archiwów. Procent w raporcie dostawy dotyczy bajtów. Pomiary Codexa i limity Plus zachowują własne źródła.

## Zapis i ponowienie

- Dane trafiają do tabeli `delivery_metrics` w `%LOCALAPPDATA%/FableRealm/eidos/analytics.db`. Kluczem jest para `run_id` i metoda. SQLite przechowuje także ID aktualizacji, kategorię, wersję silnika, skróty pakietu i szablonu oraz czasy. Dla manifestu z etapu 03 bez pola `applied_at` używany jest ostatni zapis czasu w dzienniku.
- Zapis pomiaru jest uruchamiany po zatwierdzeniu manifestu i przed archiwizacją. Błąd SQLite albo obliczenia daje ostrzeżenie w CLI. Udany zapis plików i próba archiwizacji zachowują swój wynik.
- Ponowne apply z tym samym pakietem i jednoznacznie dopasowanym manifestem `APPLIED` zachowuje jeden rekord. Jeżeli pomiaru zabrakło przy pierwszej próbie, można ponowić apply z pakietem w archiwum danego uruchomienia. Silnik rozpoznaje zgodne pliki i próbuje uzupełnić pomiar. Przy kilku pasujących manifestach pomija pomiar zamiast przypisywać go do przypadkowego uruchomienia.
- Check, preview, konflikt, wycofana próba oraz zgodny stan bez pasującego manifestu nie zapisują pomiaru. Baza v1 przechodzi transakcyjnie na v2 przy imporcie Codexa lub pierwszym zapisie metryki. Dotychczasowe tabele pomiarów sesji i ich dane pozostają dostępne.

Przykładowe zapytanie do odczytu:

```sql
SELECT update_id, method, baseline_bytes, package_bytes,
       baseline_bytes - package_bytes AS saved_bytes
FROM delivery_metrics
ORDER BY recorded_at DESC;
```

Porównując kilka dostaw, dziel sumę oszczędzonych bajtów przez sumę rozmiarów skryptów tej samej metody. Raporty okresowe opisuje [instrukcja raportów](EIDOS_REPORTS.md). Porównanie tokenów reprezentacji opisuje [raport 13E](EIDOS_DELIVERY_TOKENS.md).
