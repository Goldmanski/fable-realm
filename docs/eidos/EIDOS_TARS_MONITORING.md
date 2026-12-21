# THE AION 12 · TARS Monitoring

Po odblokowaniu DEV kodem TARS sprawdza pomiary i dzienniki przy odblokowaniu, przy ponownym renderowaniu i co 30 sekund w aktywnej karcie. Ręczna blokada lub upływ limitu bezczynności zatrzymuje kolejne odczyty, zapisy deduplikacji i powiadomienia z monitoringu tej sesji. Wylogowanie właściciela w dowolnej karcie zatrzymuje monitoring jego sesji w tym samym lokalnym procesie. Ostatni komunikat o stanie DEV jest widoczny w **AI OUTPUT** nad odpowiedzią TARS-a. Pozostaje w bieżącej sesji i jest oddzielony od historii oraz powiadomień o aktualizacjach EIDOS i limitach Codexa. TARS → DEV → **TARS MONITORING** pokazuje ostatnie zgłoszone komunikaty, z krytycznymi zdarzeniami na początku. Odświeżenie historii w panelu pozwala zobaczyć zdarzenia zauważone także przez inną kartę.

| Źródło | Podstawowe powiadomienia |
|---|---|
| Manifesty bieżącego katalogu roboczego | Rozpoczęta operacja, zastosowanie aktualizacji albo przywrócenia, automatyczne cofnięcie, błąd archiwizacji lub stan wymagający odzyskania. Krótkie etapy pomiędzy odczytami mogą nie zostać zauważone. Wymóg odzyskania jest zgłaszany także dla starszych manifestów. |
| Importowane limity Codexa | Okno 5 h i tydzień. Progi 50%, 70%, 85%, 95% i 100%. Gdy próbka przeskoczy kilka progów, TARS zgłasza najwyższy. Ponowne uzbrojenie po resecie wymaga próbki zaobserwowanej po poprzednim terminie z późniejszym terminem resetu. |

Zwykły status aktualizacji i obserwacja limitu są używane przez 30 minut od zapisanej obserwacji. Próbka limitu wymaga znanego zużycia i aktywnego okna z podanym terminem resetu. TARS nie traktuje odczytu historycznego jako aktualnego salda. Nowe próbki pojawiają się po `eidos.py import-codex`. Monitor nie uruchamia Codexa, generacji AI ani CLI EIDOS. Konflikt preflight bez manifestu pozostaje w raporcie CLI.

Deduplikacja zapisuje stan w `%LOCALAPPDATA%/FableRealm/eidos/monitoring.db`, dla katalogu roboczego i zweryfikowanego konta. Zapis SQLite odbywa się przed emisją komunikatu. Jeżeli karta zamknie się tuż po zapisie, wpis pozostanie w historii DEV. Dla danego okna limitu historia zachowuje ostatni zgłoszony próg. Odczyty analityki i plików projektu pozostają tylko do odczytu. Rekomendacje, przekazanie sesji i dobór wypowiedzi należą do dalszego rozwoju.

## Próby izolowane

~~~powershell
python -B -m unittest discover -s tests -p test_tars_monitoring.py -v
python -B -m unittest discover -s tests -p test_developer_access.py -v
~~~

Próby obejmują zmianę statusu, przeskoczenie progu, brak lub wygaśnięcie pomiaru, ponowne uzbrojenie, izolację kont i repozytoriów oraz równoczesne odczyty dwóch kart.
