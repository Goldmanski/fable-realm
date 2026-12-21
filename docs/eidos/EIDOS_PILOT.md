# Pilotaż EIDOS

[Plan prac](EIDOS_ROADMAP.md) · [Format pakietu](EIDOS_PACKAGE_FORMAT.md) · [Apply](EIDOS_APPLY.md) · [Odzyskiwanie](EIDOS_RECOVERY.md)

Pilotaż obejmuje pliki tekstowe obsługiwane przez format strict v1. Pierwsza dostawa dodaje tę instrukcję i odsyłacz w planie prac.

## Odbiór pakietu

1. Umieść otrzymany plik w katalogu głównym i uruchom polecenia z tej lokalizacji.

   ~~~powershell
   python .\eidos.py check .\update_eidos_pilot_01.eidos.json
   python .\eidos.py preview .\update_eidos_pilot_01.eidos.json
   ~~~

2. Odczytaj diff i sprawdź, czy oba polecenia zwracają `READY`. Przy konflikcie lub częściowo zastosowanej zmianie sprawdź bieżący stan celów przed przygotowaniem kolejnego pakietu.
3. Po akceptacji diffu zastosuj pakiet i odczytaj historię.

   ~~~powershell
   python .\eidos.py apply .\update_eidos_pilot_01.eidos.json
   python .\eidos.py history
   ~~~

4. Otwórz odsyłacz w mapie prac i zachowaj identyfikator wykonania z `history`. Po udanej archiwizacji roboczy pakiet znika z katalogu głównego. `show` podaje lokalizację archiwum i stan kopii.

## Próba cofnięcia na kopii

W izolowanej kopii użyj identyfikatora wykonanego tam apply. Sprawdź najpierw `show`, wykonaj `rollback` i ponownie uruchom `show` dla pierwotnego wykonania. Wynik przy poprawnym odtworzeniu to `current=BASE`. Dla tej dostawy odsyłacz wraca do poprzedniego stanu, a dodany plik znika. Rollback tworzy osobny wpis historii.

## Zapis wyniku pilotażu

Zapisz identyfikator wykonania, liczbę zmienionych plików, wynik odbioru i ewentualne konflikty. Jeżeli powstał pomiar dostawy, sprawdź go w `report --group-by category` lub w **DEV → EIDOS ANALYTICS**. Porównanie pakietu i symulowanego skryptu dotyczy bajtów. Wnioski o zużyciu tokenów wymagają pomiaru tokenów dla porównywalnych zadań.
