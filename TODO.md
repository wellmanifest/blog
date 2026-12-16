# TODO

## Walidacja i utrzymanie

- [ ] Naprawić uruchamianie zarządzanych kontroli CI w repozytorium bez pliku zależności Pythona: [wellmanifest/new-project#775](https://github.com/wellmanifest/new-project/issues/775). Po wdrożeniu poprawki ponownie sprawdzić kontrolę governance i osobno zbadać wynik `governance / remote lifecycle`.
- [ ] Uzyskać niezależną walidację bieżącej wersji standardu, w tym weryfikację skanera sekretów. Lokalny `wellman check` zgłosił brak potwierdzenia zgodności skanera Validator App.
- [ ] Uzgodnić i udokumentować sposób adopcji standardu przez konkretne blogi, w tym profil prototypowanie.pl, bez traktowania samego parsera jako zatwierdzenia wpisu.
- [ ] Jeśli potrzebna będzie automatyczna kontrola wpisów, zaprojektować oddzielny evaluator Policy DSL: typowane wejścia, jawne mapowanie reguł, brakujące lub nieaktualne dane jako blokada, testy i osobna autoryzacja publikacji. Obecny `docs/check_examples.py` sprawdza tylko przykładowe dane.
- [ ] Zweryfikować przykładowy proces na rzeczywistym szkicu: źródła i daty, cytaty i prawa do materiałów, wersję mobilną, dostępność animacji oraz działanie linków do udostępniania. Zapisać wyniki i ograniczenia.
- [ ] Ustalić proces aktualizacji standardu i przeglądu zgłoszeń dotyczących cytatów oraz korekt po publikacji.

Szczegóły kolejności i kryteriów: [docs/ADOPTION.md](docs/ADOPTION.md).
