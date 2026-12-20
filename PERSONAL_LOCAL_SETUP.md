# Najpreprostejša zakonita različica — osebna/lokalna uporaba

Splošna smernica, ne pravnega mnenja.

> **Strogo opozorilo:** Aplikacija ni namenjena komercialni uporabi ali prodaji. Distribuira se lahko za osebno uporabo.

## Obseg

- Aplikacijo uporabljate samo za osebno ali interno delo.
- Dokumenti se obdelajo lokalno na vaši napravi.
- Aplikacija ne zbira, ne shranjuje in ne posreduje vsebine dokumentov na zunanji strežnik.
- Ne uporabljate analitike, oglasov, spletnih naročnin ali spletnega preverjanja licenc.

## Najenostavnejša nastavitev

1. Lokalni backend vežite samo na `127.0.0.1`/`localhost`.
2. Če uporabljate Docker za razvoj, host port vežite na `127.0.0.1`; ne izpostavljajte storitve prek `0.0.0.0`.
3. Za offline delovanje vključite potrebne modele in Tesseract lokalno.
4. Preprečite runtime prenos modelov, če želite popolnoma offline delovanje.
5. Osebnih podatkov ne zapisujte v dnevnike ali analitiko.
6. Na Windows ob zagonu nastavite `PYTHONIOENCODING=utf-8`, `HF_HOME` (lokalni predpomnilnik modelov) in `PATH` z mapo `tesseract.exe` — podrobnosti v [LOCAL_WINDOWS_SETUP.md](LOCAL_WINDOWS_SETUP.md).

## Uporabnikova odgovornost

- Pred končno uporabo ročno preverite celoten obdelan dokument.
- Preverite metapodatke, priponke, anotacije, skriti tekst in prejšnje različice.
- GDPR ključe za psevdonimizacijo shranjujte ločeno in varno.
- Psevdonimizirani podatki še vedno ostanejo osebni podatki, dokler obstaja ključ za ponovno povezavo.

## Licence še vedno veljajo

Osebna uporaba ne odpravlja licenčnih obveznosti:

- PyMuPDF uporabljate pod AGPLv3; tudi osebna uporaba ne odpravlja licenčnih obveznosti.
- Modeli GLiNER2 so navedeni pod Apache-2.0; pri redistribuciji upoštevajte licenco in obvestila.
- Pripravite pregled vseh uporabljenih odvisnosti.

## Če se kasneje odločite za komercialno distribucijo ali prodajo

Ta različica ni namenjena komercialni distribuciji ali prodaji. Pred komercialno distribucijo ali prodajo ponovno ocenite:

- GDPR in ZVOP-2 obveznosti,
- politiko zasebnosti za Microsoft Store,
- potrošniške in naročniške obveznosti,
- varnost strežniške različice.

## Kontrolna lista

- [ ] Uporaba je omejena na osebno/interno uporabo.
- [ ] Dokumenti ne zapuščajo naprave.
- [ ] Ni analitike, oglasov ali spletnih naročnin.
- [ ] Lokalni backend je omejen na loopback.
- [ ] Ročni pregled je izveden.
- [ ] Licence in odvisnosti so pregledane.
