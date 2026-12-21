# EIDOS w THE AION

**Karta projektu · wydanie 00C · 21.12.2026 · specyfikacja MVP v2.2**

EIDOS ma skrócić przygotowanie zmian przez AI i pozwolić autorowi sprawdzić wynik przed zapisem. Lokalne narzędzie ma działać także wtedy, gdy po aktualizacji nie można uruchomić THE AION. Drugim celem jest sprawdzenie na danych, kiedy krótsza dostawa faktycznie poprawia wydajność pracy.

| Gdy potrzebujesz… | Otwórz |
|---|---|
| Uzasadnienia, zakresu i wyników audytów | Ten dokument |
| Lokalnego importu danych Codexa | [Punkt odniesienia](EIDOS_BASELINE.md) |
| Obsługi version i check | [Core & Preflight](EIDOS_CORE.md) |
| Granic modułów, danych i odpowiedzialności | [Architektura](EIDOS_ARCHITECTURE.md) |
| Następnego zadania, testów i kryteriów ukończenia | [Plan EIDOS](EIDOS_ROADMAP.md) |
| Reguł pakietu, stanów, pomiarów i zdarzeń | [Kontrakty](EIDOS_CONTRACTS.md) |

## Stan i źródła decyzji

Punktem odniesienia jest **THE AION, Specyfikacja MVP v2.2** z 21.12.2026, plik `THE_AION_Specyfikacja_MVP_v2.2.pdf` przechowywany poza repozytorium. Rozdziały 40–47 (s. 41–48) określają EIDOS. Strony 16–18 opisują stan i MVP, s. 27 strategię produktu, s. 32–40 późniejszą adaptację TARS-a. Poniższe dokumenty pozwalają rozpocząć 01 bez dostępu do pliku PDF.

Baza audytów 00–00B to Goldmanski/fable-realm, gałąź `main`, HEAD `5ade844fdc606c15f55a2686dad271dafe596494`, z lokalnymi zmianami Home i Journey. Nazwa produktu zmieniła się z Fable Realm na THE AION. Nazwy repozytorium, pakietu Python i katalogów kopii pozostają. Przed kolejnym etapem sprawdź bieżące pliki. SHA audytu identyfikuje historyczny punkt odniesienia.

| Status | Znaczenie |
|---|---|
| IMPLEMENTED | Mechanizm znaleziony w badanym kodzie. |
| VERIFIED | Przeprowadzono wskazaną próbę. Wynik dotyczy jej zakresu. |
| PLANNED | Przyjęte wymaganie. Nazwy proponowanych modułów, pól i kodów CLI można doprecyzować w odpowiednim etapie. |
| UNVERIFIED | Brakuje dowodu. Dokument wskazuje potrzebny test. |
| FUTURE | Kierunek wymagający osobnej decyzji po bieżących pracach. |

**00C utrwala decyzje.** Wydanie 01 udostępnia lokalne version i check. Wydanie 01A dodaje lokalną bazę SQLite i jawny import metadanych z wybranej sesji Codexa. Uprawnienia DEV, ekrany i zapis pakietów pozostają w planie. Do czasu odbioru zachowujemy dostawę przez `update_*.py` według `src/fable_update_template.py`, AGENTS.md §6 i AGENTS_INSTANT.md. Publikacja dokumentacji nie zmienia tych zasad.

## Kto korzysta z rozwiązania

| Odbiorca | Docelowe możliwości | Granica |
|---|---|---|
| Autor historii | ANALYTICS obok BIOS SETUP i ACCOUNT → AI USAGE. Własne statystyki pracy w aplikacji. | Dane PostgreSQL ograniczone do konta. Gość nie ma dostępu. |
| Lokalny deweloper | CLI, podgląd zmian i odzyskiwanie. W TARS-ie widoki EIDOS ENGINE i EIDOS ANALYTICS. | Widoki DEV tylko do odczytu po autoryzacji. Zapis wyłącznie z lokalnego CLI. |
| Codex lub Instant | Analiza kodu, wybór zmiany, przygotowanie danych, testy i opis ryzyka. | Model nie nadaje uprawnień, nie zgaduje skrótów i nie dostarcza wykonywalnych instrukcji instalatora w JSON. |
| TARS | Komunikaty o potwierdzonych zdarzeniach, sugestie modelu lub przekazania sesji. | Użytkownik decyduje o zastosowaniu, zmianie modelu, sesji i zgodach. |

## Jak będzie wyglądała jedna zmiana · PLANNED

1. Autor wskazuje rezultat. Model sprawdza aktualny kod, zależności i test regresji. Przygotowuje deklaratywny pakiet na tej samej bazie.
2. Deweloper sprawdza zgodność i czyta diff. Ocenia także działanie kodu po późniejszym uruchomieniu. Poprawny skrót potwierdza treść, lecz nie gwarantuje jej poprawności funkcjonalnej.
3. Po jawnej decyzji silnik ponawia kontrolę, tworzy kopie, publikuje zmiany i sprawdza wynik. Dziennik umożliwia wznowienie diagnostyki po przerwaniu.
4. Analityka porównuje skrypt i pakiet w pamięci. Wyniki zestawia z danymi sesji tylko przy wiarygodnym powiązaniu. TARS pokazuje wynik poza rozmową twórczą.
5. Testy aplikacji weryfikują zachowanie. Ewentualny powrót do wcześniejszej wersji wymaga sprawdzenia późniejszych zmian.

## Audyt 00 · rzeczywisty punkt odniesienia

**IMPLEMENTED** — szablon stosuje HASHES, EDITS i DESTINATIONS, sprawdza bajty, kompiluje Python, przygotowuje plan, zapisuje kopie i publikuje pliki obok celu. Po wyjątku cofa własne zmiany w odwrotnej kolejności. Skrypt jest archiwizowany po sukcesie. Brakuje wspólnego podglądu, trwałego dziennika przerwanej operacji i ręcznego przywracania historii.

**VERIFIED** — sześć skryptów miało identyczne 6868 znaków od funkcji digest do końca. Operacje edycji odtworzono w pamięci na kopiach, bez uruchamiania skryptów. Porównanie dotyczy wstępnej serializacji JSON, przed zamrożeniem formatu.

| Aktualizacja | Skrypt (B) | Próbny JSON (B) | Redukcja |
|---|---:|---:|---:|
| Archive Successful Scripts | 14 159 | 4 212 | 70,3% |
| Creative Journey | 91 646 | 66 530 | 27,4% |
| Homepage | 191 659 | 177 364 | 7,5% |
| Home Menu | 86 799 | 65 230 | 24,8% |
| Home Menu Match | 15 861 | 2 976 | 81,2% |
| Journey Hover | 11 059 | 1 756 | 84,1% |
| **Razem** | **411 183** | **318 068** | **22,6%** |

Różnica wynosi 93 115 B. Dla małych zmian liczy się usunięcie powtarzalnego kodu. Przy dużych zasobach dominuje zawartość. Codex może kopiować szablon programowo, dlatego wyniku nie przeliczamy bezpośrednio na tokeny, koszt ani procent subskrypcji.

## Audyt 00A · obserwacja sesji

**VERIFIED** — w jednej lokalnej sesji Codexa 0.179.0-alpha.5.1 przyrosty 16 kolejnych wpisów odpowiadały licznikom ostatnich wywołań. Powiązano pięć ukończonych tur. Wejście 727 176 obejmowało 621 808 z cache. Wyjście 34 467 obejmowało raportowane 185 rozumowania. Razem 761 643, udział cache 85,51%. Obserwowano okna 300 i 10 080 minut. Rozmiar dziennika rósł mimo stałego czasu modyfikacji, a termin resetu wahał się o kilka sekund.

**UNVERIFIED** — dostęp drugiego procesu do otwartej sesji Desktop, kompletność historii konta, rzeczywista kompakcja, rozliczenie cache i tokenizer badanego modelu. Metadane jednego klienta nie gwarantują zgodności następnych wersji. Nie ma potwierdzonego stałego przelicznika tokenów na limit Plus.

## Audyt 00B · punkty integracji

**IMPLEMENTED** — Google OIDC, wewnętrzne ID, miesięczne AI Usage UTC, TARS 75/90, wspólny terminal, osobny BIOS inicjalizacji i lokalne preferencje. Creative Manager pozostaje podglądem. W Studio ocena dialogu obejmuje I–II, Approve jest nieaktywne. EIDOS nie zmienia reguł akceptacji historii.

**VERIFIED** — lokalnie sprawdzono 10 cykli Shuffle Bag, 120 reakcji BIOS i 83 kategorie Concept. Atrapy objęły zmianę konta, błąd zapisu BIOS, częściowe usage i granicę roku UTC. Polecenie „show analytics” w zwykłym BIOS-ie dotarło do atrapy klasyfikatora. Nowe wejście musi być lokalne. **UNVERIFIED** — rzeczywiste OIDC, dwie karty, migracje PostgreSQL i regresje wizualne.

## Decyzja o sukcesie

Warunkiem odbioru są zgodne wyniki zmian, ochrona pracy autora, działanie bez serwera i możliwość wyjaśnienia każdego wskaźnika. Porównujemy podobne ukończone zadania wraz z poprawkami, konfliktem i czasem testów. Pokazujemy także wyniki ujemne i niejednoznaczne. Migracja wymaga decyzji właściciela po odbiorze. Brak danych nie jest sukcesem statystycznym.

Poza zakresem pozostają automatyczne commity, push, instalacja zależności z pakietu, migracje baz, sterowanie modelem przez TARS-a i publiczne sterowanie plikami. **FUTURE** — wspólna dla produktu adaptacja, embeddings, ranking, uczenie i symulacja świadomości po stabilizacji MVP. Lokalny EIDOS nie przyspiesza wdrożenia modeli lokalnych ani Desktop Edition.
