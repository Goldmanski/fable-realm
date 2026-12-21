# EIDOS 07 · Codex App Server

[Plan prac](EIDOS_ROADMAP.md) · [Import JSONL](EIDOS_BASELINE.md) · [Raporty](EIDOS_REPORTS.md)

`codex-status` odczytuje stan wskazanego wątku i okna konta. Uruchom polecenie z katalogu głównego projektu. Środowisko, w którym Codex udostępnia `CODEX_THREAD_ID`, dostarcza domyślny identyfikator.

```powershell
python eidos.py codex-status
python eidos.py codex-status --thread 'identyfikator-wątku'
python eidos.py codex-status --session 'C:\ścieżka\do\rollout.jsonl'
python eidos.py codex-status --session 'C:\ścieżka\do\rollout.jsonl' --watch 15
```

W zwykłym PowerShellu podaj konkretny lokalny identyfikator UUID lub wskaż plik JSONL, z którego EIDOS odczyta identyfikator. Przy obu argumentach identyfikatory muszą się zgadzać. JSONL musi mieć nagłówek z tym samym katalogiem projektu. Przeszukaj lokalny katalog sesji po nazwach plików i wybierz właściwy rollout. Monitor odczytuje wyłącznie jawnie wskazany plik.

Domyślny transport uruchamia `codex app-server --listen stdio://` jako własny proces. Opcja `--transport proxy` łączy się z już działającym soketem sterującym, jeśli lokalny klient go udostępnia. Na sprawdzonej instalacji proxy zakończył połączenie przed odpowiedzią. Tryb stdio odczytał sesję oraz realne okna Plus. Uwierzytelnienie zapewnia klient Codex. EIDOS nie pobiera plików logowania i nie uruchamia logowania ani generowania.

| Dane | Źródło i znaczenie |
|---|---|
| Sesja | `thread/read` z `includeTurns=false`. Pokazuje stan wątku z perspektywy procesu App Server. `notLoaded` może oznaczać, że sesja jest widoczna w magazynie, ale nie jest aktywna w tym procesie. |
| Szacunek tokenów wątku | `account/usage/read` z `threadId`, jeśli klient zwróci `threadUsage`. Sumy zachowują braki składowych. To szacunek usługi, odrębny od liczników lokalnych. |
| Limity konta | `account/rateLimits/read`. Wyświetla plan, okna, zużycie i czas odnowienia w UTC. Dla Plus obserwowano 300 i 10 080 min. W trybie obserwacji sygnał resetu wymaga spadku zużycia oraz przesunięcia czasu resetu o ponad 60 s w tym samym oknie. |
| Liczniki lokalne | Gdy App Server nie zwraca szacunku lub połączenie zanika, jawnie wskazany JSONL dostarcza ostatni dostępny pomiar. Wynik pokazuje czas i źródło LAST OBSERVED. |

W audycie z klientem 0.179.0-alpha.5.1 odczyt bieżącego wątku zwrócił `threadUsage: null`. Ścieżkę z dostępnym oszacowaniem, zmianę okna limitu i odłączenie sprawdzono na izolowanym procesie testowym. W tej wersji EIDOS nie wznawia wątku, nie subskrybuje jego powiadomień i nie odtwarza kompakcji kontekstu. Dokładne liczniki z JSONL nadal można zapisać osobnym importem etapu 01A. Monitor nie dopisuje pomiarów do SQLite.

## Brak danych i utrata połączenia

`--watch N` odświeża wynik co N sekund. Po zerwaniu połączenia, EOF lub upływie `--timeout` oznacza zachowane odczyty App Server jako STALE i kończy kodem 1. Bez wcześniejszego pomiaru pokazuje UNAVAILABLE. Można uruchomić polecenie ponownie. Ctrl+C kończy obserwację. Przy odmowie pojedynczego odczytu pozostałe sekcje mogą nadal działać. Jeżeli wszystkie odczyty RPC są niedostępne w pojedynczej próbie, polecenie kończy się kodem 2.

Źródła interfejsu: [Codex App Server](https://developers.openai.com/codex/app-server/), lokalny schemat `NullableGetAccountTokenUsageParams` oraz `GetAccountTokenUsageResponse` wygenerowane poleceniem `codex app-server generate-json-schema`.

```powershell
python -B -m unittest discover -s tests/eidos -p test_app_server.py -v
```
