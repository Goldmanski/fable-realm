# THE AION 09 · Developer Authorization

Zakładka DEV działa w TARS-ie, także na ekranie Studio Initialization. Otwiera dialog Developer tools z widokami [EIDOS ENGINE](EIDOS_ENGINE_PANEL.md) i [EIDOS ANALYTICS](EIDOS_ANALYTICS_PANEL.md).

## Jednorazowe przypisanie konta w Windows

Użyj PowerShella w środowisku aplikacji i w katalogu repozytorium. Jeśli poprzednia instancja Streamlit zajmuje port 8501, zatrzymaj ją przez Ctrl+C w terminalu, w którym została uruchomiona, i ponów start. Jeśli znasz swoje wewnętrzne ID z ACCOUNT, przejdź do polecenia z `--setup`. W przeciwnym razie uruchom aplikację lokalnie.

~~~powershell
python .\start_the_aion_local_dev.py
~~~

Zaloguj się swoim kontem Google pod `http://localhost:8501`. W ACCOUNT skopiuj wyłącznie wartość **Internal account ID for local DEV setup**. Zatrzymaj serwer przez Ctrl+C i wpisz:

~~~powershell
python .\start_the_aion_local_dev.py --setup
~~~

Wklej ID w terminalu i naciśnij Enter. Skrypt zapisze przypisanie w `%LOCALAPPDATA%/FableRealm/dev/owner.json` i utworzy na Pulpicie skrót **THE AION — Local DEV**. Następne uruchomienia zacznij od tego skrótu. Używa on Pythona z konfiguracji i uruchamia Streamlit na `127.0.0.1:8501`. Adres przeglądarki odpowiada lokalnemu przekierowaniu Google `localhost:8501`. Okno terminala pozwala zatrzymać serwer przez Ctrl+C.

Po zalogowaniu ACCOUNT pokazuje wynik kontroli DEV. Komunikat **DEV enabled for this account.** wskazuje odblokowanie narzędzi w bieżącej sesji. Ponowne `--setup` odtwarza skrót dla bieżącego przypisania bez pytania o ID. Aby jawnie zmienić właściciela lub naprawić nieprawidłowy plik przypisania, uruchom `python .\start_the_aion_local_dev.py --replace-owner`, wpisz ID i zrestartuj serwer. Aby cofnąć dostęp we wszystkich kartach, zatrzymaj serwer i usuń plik przypisania przed ponownym startem. LOG OUT właściciela odwołuje dostęp DEV we wszystkich jego kartach podłączonych do lokalnego procesu przed wylogowaniem Streamlit. Inne karty mogą nadal pokazywać zalogowane konto Google do czasu rozpoczęcia nowej sesji.

## Kody DEV w launcherze

Po uruchomieniu skrótu z przypisanym kontem launcher pokazuje sześciocyfrowy kod w swoim terminalu. Ważność wynosi 5 minut od wygenerowania. Klawisz **N** w terminalu launchera tworzy nowy kod bez restartowania Streamlit. Wymiana unieważnia poprzedni kod i każdą nadal aktywną zgodę DEV z tego uruchomienia. Kod trafia do serwera prywatnym potokiem i pozostaje w pamięci procesu. Po trzech błędnych próbach, upływie ważności lub użyciu kodu nowy kod można uzyskać klawiszem **N** w terminalu launchera. Próby innego konta są odrzucane przed sprawdzeniem kodu. Otwórz ACCOUNT → LOG IN → DEV i zaloguj się przez Google. Po powrocie z Google formularz kodu otworzy się automatycznie w tej samej karcie. Wpisz kod z terminala i wybierz **AUTHORIZE ACCESS**. Intencja otwarcia formularza zostaje zużyta przy powrocie i wygasa po 10 minutach. Jeśli logowanie zaczęło się w USER lub przeglądarka blokuje pamięć sesji, użyj ACCOUNT → UNLOCK DEV. Dopiero wtedy pojawi się zakładka DEV w TARS-ie. Po wylogowaniu właściciela także niewykorzystany kod zostaje unieważniony. Naciśnij **N** w terminalu, aby uzyskać świeży kod także po ponownym zalogowaniu. Zgoda dotyczy tej sesji Streamlit i tego konta. Nowa karta z osobną sesją zaczyna w trybie USER. Wylogowanie, zmiana konta i restart serwera wymagają ponownego odblokowania. Produkcja pokazuje tylko zakładkę USER.

## Blokowanie sesji DEV

W ACCOUNT wybierz **LOCK DEV**, aby schować narzędzia i zachować zalogowane konto Google. Sesja DEV wygasa także po 30 minutach bez kliknięcia, naciśnięcia klawisza lub przewinięcia w aplikacji. Odświeżanie monitoringu w tle nie przedłuża sesji. Serwer odmawia dostępu po upływie limitu, a aktywna karta usuwa widok DEV przy najbliższym sprawdzeniu co 15 sekund. Po wylogowaniu w innej karcie odmowa działa od razu na serwerze, a otwarta karta pokazuje przy tym samym sprawdzeniu komunikat o cofnięciu uprawnienia.

TARS pokazuje ostatnie odblokowanie albo blokadę DEV w **AI OUTPUT**, nad bieżącą odpowiedzią. Blokada zatrzymuje monitoring w tej sesji. Aby odblokować DEV po blokadzie, potrzebujesz nowego kodu. W otwartym terminalu **THE AION — Local DEV** naciśnij **N**, otwórz ACCOUNT → UNLOCK DEV i wpisz najnowszy kod. Nie zamykaj terminala podczas pracy.

## Kontrakt serwerowy

- Skrót wczytuje przypisanie dla każdego uruchomienia i przekazuje je tylko do procesu lokalnego Streamlit. Serwis akceptuje jedno dokładne wewnętrzne ID z `FABLE_REALM_DEV_ACCOUNT_ID` przy `FABLE_REALM_ENV=local` i faktycznie ustawionym `server.address` równym `127.0.0.1` albo `::1`. Każde wdrożenie poza lokalną instalacją powinno mieć `FABLE_REALM_ENV=production` lub pozostawić zmienną bez wartości. Lokalne włączenie zakłada serwer bez udostępniania przez proxy lub tunel.
- `is_current_account` porównuje zweryfikowane Google `sub` z danymi bieżącej sesji i wewnętrznym ID. Tożsamość z przeglądarki jako parametr nawigacji nie jest częścią kontraktu.
- Zakładka, fragment otwierający, dialog i monitoring sprawdzają uprawnienie oraz zgodę sesji zapisaną po zaakceptowaniu kodu. Samo logowanie Google pozostawia DEV zablokowany. Ekran Studio Initialization dostaje wyłącznie wartość logiczną sterującą widocznością. Kolejne panele używają tej samej kontroli bezpośrednio przed każdym odczytem i działaniem.
- ACCOUNT pokazuje bieżącemu zalogowanemu użytkownikowi jego własne ID wyłącznie w trybie lokalnym na adresie loopback. Produkcja, zwykłe konto i gość mają odmowę dostępu DEV. ANALYTICS użytkownika nadal korzysta z osobnego widoku AI Usage.

## Weryfikacja

~~~powershell
python -m unittest discover -s tests -p test_developer_access.py -v
python -m unittest discover -s tests -p test_local_dev_launcher.py -v
python -m unittest discover -s tests -p test_developer_authorization_code.py -v
~~~

Atrapy obejmują uprawnione konto, zwykłe konto, gościa ze starym stanem sesji, zmianę konta, cofnięcie konfiguracji, odmowę po stronie dialogu i produkcję także z wpisanym ID właściciela.

Próba w Streamlit 1.56.0 i Edge używała atrap kont na dwóch kartach. Obejmowała widoczność i otwarcie DEV w terminalu i podczas inicjalizacji Studio, zachowanie szkicu, klawiaturę, zmianę rozmiaru oraz odmowę z konfiguracją produkcyjną. Rzeczywiste logowanie Google i wdrożenie produkcyjne pozostają poza weryfikacją izolowaną.
