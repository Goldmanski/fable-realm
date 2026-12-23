# EIDOS 13E — szacunek tokenów dostawy

Opcjonalną zależność zainstaluj w środowisku analityki.

    python -m pip install tiktoken==0.12.0

Pierwsze załadowanie o200k_base może pobrać publiczny słownik. Liczenie
tokenów plików projektu odbywa się lokalnie. Proces zachowuje pełny tekst
UTF-8 każdego pliku, łącznie z końcami linii. Obie reprezentacje są liczone
przez encode_ordinary, więc fragmenty wyglądające jak znaczniki specjalne
są traktowane jak zwykły tekst.

Uruchom odczyt próbny z katalogu projektu.

    python -m tools.eidos.analytics.delivery_tokens

Raport pokazuje liczbę par, które dało się odtworzyć, oraz różnicę między
liczbą tokenów skryptu legacy-template-v1 i rzeczywistego archiwalnego
pakietu JSON. Wartość procentowa używa sumy tokenów skryptów jako podstawy.

Aby zapisać zweryfikowane estymacje do już istniejących rekordów dostawy:

    python -m tools.eidos.analytics.delivery_tokens --store

Ponowne uruchomienie z tym samym wynikiem pomija istniejący zapis. Niezgodność
z wcześniej zapisaną metodą lub licznikami przerywa transakcję. Brak lub
niezgodność archiwum pozostawia dany rekord bez nowego pomiaru. Raport
pokazuje pominiętą parę i zwraca status 2 przy niepełnym pokryciu.

Zapisane estymacje można odczytać bez uruchamiania tokenizera.

    python -m tools.eidos.analytics.delivery_tokens --saved

Raport 13E opisuje objętość dwóch reprezentacji tej samej zmiany.
Rzeczywiste użycie modeli nadal pochodzi z oddzielnych liczników.
Zapis nie zmienia pomiarów sesji Codexa ani limitów konta.
