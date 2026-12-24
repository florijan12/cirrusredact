# Predlog spletne strani — Cirrus Redact (zgodovinski osnutek)

> **Nadomeščeno:** Ta dokument je zgolj zgodovinski osnutek in ni veljavno navodilo. Trenutna javna besedila in licenčna obvestila so v `README.md` ter mapi `website/`. Spodnja vsebina ohranja starejše odločitve samo zaradi zgodovine in se ne sme uporabiti za novo objavo.

Različica 2 — po odločitvi: **trenutno brez komercialne različice**, **en sam build** (osebni/lokalni),
spletna stran služi za **preverjanje zanimanja** preko prijave na e-novice.

Splošni predlog, ne pravno mnenje.

## 1. Namen strani

- Predstavitev aplikacije in **prenos edinega builda** (osebna/lokalna različica).
- **Prijava na e-novice**: uporabnik odda e-pošto, da prejme obvestila o novostih — tudi o tem,
  **če bo kdaj na voljo komercialna različica**. Brez prodaje, brez cen, brez licenciranja na strani.

## 2. Struktura pristajalne strani (ena stran, enak »cloud/sky« slog kot aplikacija)

```
┌─────────────────────────────────────────────┐
│ Navigacija: Cirrus Redact | Prenos | Novice | Pogosta vprašanja │
├─────────────────────────────────────────────┤
│ HERO                                         │
│ »Trajna anonimizacija osebnih podatkov       │
│  v slovenskih PDF dokumentih — lokalno,      │
│  na vaši napravi.«                           │
│  [Prenesi za Windows] [Prijavi se na novice →] │
├─────────────────────────────────────────────┤
│ KAKO DELUJE (3 koraki)                       │
│ 1. Prenesite in zaženite  2. Izberite PDF-je │
│ 3. Preglejte in prenesite rezultat           │
├─────────────────────────────────────────────┤
│ PRENOS — OSEBNA/LOKALNA RAZLIČICA            │
│ • Brezplačno, samo za osebno uporabo         │
│ • Windows 10/11 (x64), ~2,2 GB, deluje offline│
│ • [Prenesi .zip] + navodila za zagon         │
│ • Opozorilo: ni za komercialno uporabo       │
│   (edini build; komercialna različica        │
│   trenutno ni na voljo)                      │
├─────────────────────────────────────────────┤
│ PRIJAVA NA E-NOVICE                          │
│ »Ostavite e-pošto in obvestili vas bomo      │
│  o novostih — tudi če bo kdaj na voljo       │
│  komercialna različica.«                     │
│ ┌── Obrazec ─────────────────────────────┐   │
│ │ E-pošta *                               │   │
│ │ [ ] Strinjam se, da mi na ta naslov      │   │
│ │     pošiljate obvestila o novostih       │   │
│ │     aplikacije Cirrus Redact.            │   │
│ │     (privzeto NEobkljukano)              │   │
│ │ [Prijavi me]                             │   │
│ │ Povezava: Politika zasebnosti            │   │
│ └────────────────────────────────────────┘   │
│ Opomba: odjava mogoča kadar koli (povezava   │
│ v vsakem sporočilu).                         │
├─────────────────────────────────────────────┤
│ POGOSTA VPRAŠANJA                            │
│ • Ali dokumenti zapustijo moj računalnik? Ne.│
│ • Je na voljo komercialna različica?         │
│   Trenutno ne — prijavite se na novice.      │
│ • Katere licence uporablja aplikacija?       │
├─────────────────────────────────────────────┤
│ NOGA: Politika zasebnosti | Licence | Kontakt │
└─────────────────────────────────────────────┘
```

## 3. Besedila ključnih sekcij (osnutek)

**Hero:**
> Trajna anonimizacija ali psevdonimizacija osebnih podatkov v slovenskih PDF dokumentih in besedilu.
> Vse se obdela lokalno na vaši napravi — dokumenti ne zapustijo računalnika.

**Prenos:**
> Brezplačna različica za osebno in lokalno uporabo. Ni namenjena komercialni uporabi, distribuciji ali prodaji.
> Prenos: CirrusRedact-windows.zip (~2,2 GB) · Windows 10/11 x64 · deluje brez interneta.
> Komercialna različica trenutno ni na voljo.

**Prijava na novice:**
> Obvestili vas bomo o novostih aplikacije — tudi o morebitni prihodnji komercialni različici.
> Brez vsiljevanja: odjava z enim klikom v vsakem sporočilu.

**GDPR v FAQ (previdno):**
> Aplikacija je orodje za obdelavo dokumentov; odgovornost za zakonito obdelavo osebnih podatkov
> ostaja na uporabniku. Aplikacija sama po sebi ne zagotavlja skladnosti z GDPR/ZVOP-2.

## 4. Zbiranje e-pošte — pravne točke (GDPR / ZVOP-2)

E-poštni naslov je osebni podatek. Pred objavo obrazca uredite:

- [ ] **Jasna privolitev**: ločen, privzeto neobkljukan checkbox z namenom (»obvestila o novostih,
  tudi o morebitni komercialni različici«). Brez vnaprej obkljukanih polj.
- [ ] **Politika zasebnosti** na strani (uporabite `PRIVACY_POLICY_TEMPLATE.md`): upravljavec,
  namen, pravna podlaga (privolitev), hramba, odjava, pravice posameznika, kontakt.
- [ ] **Double opt-in** (potrditvena povezava v e-pošti) — priporočeno, dokazljiva privolitev.
- [ ] **Odjava** v vsakem sporočilu + brisanje naslova ob odjavi.
- [ ] **Ponudnik e-pošte**: če uporabite zunanjo storitev (npr. MailerLite, Buttondown),
  preverite pogodbo o obdelavi podatkov in morebitni prenos v tretje države; enostavneje je
  gostiti seznam sam (lastna baza) ali izbrati ponudnika z EU strežniki.
- [ ] **Varnost**: HTTPS, zaščita obrazca proti spamom (npr. Cloudflare Turnstile), brez
e-poštnih naslovov v dnevnike/analitiko.
- [ ] Ne pošiljajte marketinga brez privolitve; obvestila naj bodo skladna z namenom privolitve.

## 5. Tehnična izvedba

| Del | Priporočilo |
|---|---|
| Stran | Ena statična `index.html` v enakem slogu kot aplikacija |
| Gostovanje | GitHub Pages / Cloudflare Pages / poljuben statični hosting |
| Prenos builda | ZIP mape `CirrusRedact/` (~2,2 GB) na hostingu ali ločenem file hostingu |
| Obrazec | Lastna pot `/api/subscribe` (FastAPI) z shranjevanjem (e-pošta, čas, potrjena privolitev) + double opt-in e-pošta; ali zunanja storitev z EU strežniki |
| E-poštna obvestila | SMTP ponudnik; pošiljanje samo potrjenim naslovom |
| Analytika | Brez nje ali agregatna, brez osebnih podatkov |

## 6. Predlagani naslednji koraki

1. Izdelava statične pristajalne strani (lahko pripravim HTML osnutek v enakem slogu).
2. Priprava ZIP prenosa edinega builda + kratkih navodil za zagon.
3. Izpolnitev in objava politike zasebnosti (obrazec že zbira e-pošto!).
4. Odločitev o načinu zbiranja e-pošte (lastna pot ali zunanja storitev) + double opt-in.
5. Objava strani → merjenje zanimanja (število prenosov in prijav).
