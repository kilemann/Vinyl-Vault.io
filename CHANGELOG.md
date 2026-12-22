# Endringslogg – Vinyl Vault

## 1.19.1 – 2026-12-22
- Topplinja har god plass også på smale telefoner (360 px): mens lagringsstatus vises, står låseknappen bare som 🔓.

## 1.19.0 – 2026-12-22
- **📲 Installerbar app:** manifest og ikoner, så appen kan legges på startskjermen og åpnes i fullskjerm. «Installer appen» vises under Mer når nettleseren tilbyr det. Snarveier til «Har jeg denne?» og ønskelisten.
- **Uten nett:** etter første besøk åpner appen uten nett, med samlingen slik den var sist, og diagrammer. Siden hentes alltid fra nettet først, så nye versjoner kommer som før. Er nettet tregt, brukes kopien etter 4 sekunder. Endringer gjort uten nett lagres når nettet er tilbake.
- **📚 Skann hylla** (under Mer, i redigeringsmodus): kameraet står på mens du skanner platene én etter én. Appen kobler strekkoden til riktig plate du eier og lagrer utgaven (format, land, år, plateselskap, katalognummer). Mangler platen sider eller spilletid, fylles hullene fra akkurat den utgaven når sporene stemmer. Plater som ikke kjennes igjen, kan velges fra en liste. Hver kobling kan angres.
- **Utgave og strekkode** er nye felt på platen. De vises på albumsiden og kan skrives inn for hånd, også på eldre plater uten strekkode. «Har jeg denne?» lagrer også utgaven.
- **Innkjøp** på oversikten: plater kjøpt og kroner brukt, per år eller de siste 12 månedene.
- Rettet: «Lagre nå» og lagringsstatusen dekket (i)-knappen på mobil. De er kortere på smal skjerm. Diagrammene bruker norsk tusenskille.
- **🏷️ Rydd sjangre** (under Mer): gi en sjanger nytt navn, eller slå sammen flere, med angre.

## 1.18.2 – 2026-12-22
Rettinger:
- **Endringer fra to enheter slås sammen.** Appen husker samlingen fra siste synk og ser hva som er endret hvor, felt for felt. Den spør bare når samme felt på samme plate er endret begge steder. En plate som er slettet ett sted og endret et annet sted, beholdes. Før måtte du velge én enhet, og endringene fra den andre gikk tapt.
- Går GitHub-nøkkelen ut mens noe er ulagret, blir endringene liggende på enheten og slås sammen når du låser opp igjen.
- **Utfylte skjemaer spør «Forkaste endringene?»** ved klikk utenfor, Escape, Avbryt og tilbakeknappen.
- **Tilbakeknappen lukker vinduet** som er åpent, i stedet for å bytte side bak det.
- **Strekkode:** 12-sifret kode og samme kode med 0 foran (13 siffer) regnes som like, både i samlingen og i søket hos MusicBrainz.
- **Varsel om dobbel plate:** «The Beatles», «Beatles» og «Beatles, The» regnes som samme artist, og «&» som «and». (Live) og lignende regnes som en egen plate, mens (Remastered), (Deluxe Edition) og lignende ikke gjør det.

## 1.18.1 – 2026-12-13
- «🧩 Mangler info» gjelder nå bare plater du eier. Plater på ønskelisten og plater du mangler er ikke med, og telles ikke i prosenten.
- «Hent spilletid og sider» på den siden henter bare for plater du eier.
- «Ikke koblet til MusicBrainz» og «Artister uten MusicBrainz-kobling» er tatt ut av «Mangler info».

## 1.18.0 – 2026-12-13
- **📷 Har jeg denne?** (knapp på oversikten og under Mer): skann strekkoden bak på en plate, eller skriv inn tallene.
  - Svarer om du eier platen, om den står på ønskelisten, eller om den er ny. Viser utgaven (format, land, år, plateselskap, katalognummer) fra MusicBrainz.
  - Ny plate kan legges til som eid eller på ønskelisten, under riktig artist (eller ny artist, eller en mappe). År, sjanger, cover, trackliste, spilletid og sider hentes med en gang.
  - Plate på ønskelisten: «✅ Merk som kjøpt».
  - Strekkoden lagres på platen, så neste skanning svarer uten nett.
  - Kameraet virker i nettlesere med BarcodeDetector (Chrome på Android). Ellers skriver du inn tallene. Kameraet slås av når du forlater siden.
- **Varsel om dobbel plate:** når du lagrer en plate med samme artist og tittel som en du har fra før (store/små bokstaver, mellomrom og tegn teller ikke), får du beskjed og må trykke «Lagre likevel».
- **🧩 Mangler info** (under Mer): hvilke plater som mangler MusicBrainz-kobling, cover, år, sjanger, trackliste, spilletid, A/B-sider, og for eide plater kjøpspris, kjøpsdato og tilstand. Med antall, tips om hvordan det fylles ut, ✏️ for å redigere rett fra lista og knapp for å hente spilletid og sider for alle.
- Rettet: lukket eller lastet du appen på nytt rett etter en endring, kunne den neste gang spørre om «Ulagrede endringer» selv om endringen var lagret. Nå sjekker den om GitHub har det samme innholdet.
- Automatisk test i repoet (`tests/run.py`, `npm test`) og GitHub Actions-jobb som kjører den ved endringer i koden.

## 1.17.0 – 2026-12-03
- Fem skinn, valgt under **Mer → 🎨 Utseende**. Valget huskes på enheten (også for de som bare ser på samlingen).
  1. **Mørk** – slik appen har sett ut til nå (uendret).
  2. **Vinyl** – svart, en stor plate med riller og rød/kremhvit etikett som roterer sakte i hjørnet, serif-overskrifter (DM Serif Display).
  3. **Lys** – papir og plateomslag i varme, lyse farger. Godt i dagslys.
  4. **Neon** – 80-talls synthwave: lilla himmel, stripet solnedgang, bevegelig rutenett, rosa og cyan neon, Orbitron-overskrifter.
  5. **Rainbow** – tulletemaet fra PLC SignalScope: pastell regnbuebakgrunn, Comic Sans, regnbuefarget overskrift og fremdriftslinjer, menyknapper i hver sin regnbuefarge, svevende enhjørninger, regnbuer, hjerter og stjerner.
- Diagrammene på oversikten og fremdriftsringen følger fargene i skinnet.
- Skrifttypene for Vinyl, Neon og Rainbow hentes bare når skinnet er valgt.
- Bevegelse i bakgrunnen stoppes når enheten er satt til redusert bevegelse.
- Faste farger i stilarket er samlet i variabler, så nye skinn er enkle å legge til.

## 1.16.0 – 2026-11-24
- Eget coverbilde: «📷 Eget cover» på albumsiden (bare i redigeringsmodus). Velg et bilde fra mobilen (kamera eller galleri) eller PC-en.
  - Forhåndsvisning med «↻ Roter». Bildet beskjæres til et kvadrat i midten og skaleres til 500 px og 250 px (JPEG).
  - Bildene lagres i repoet i `mycovers/` via GitHub API. Egen mappe, fordi cover-roboten rydder i `covers/`.
  - GitHub Pages bruker noen minutter på å vise nye filer, så bildet vises fra en kopi på enheten det første døgnet.
  - Angre-knapp etter lagring.
- «Oppdater fra nettet» beholder et eget opplastet cover.

## 1.15.1 – 2026-11-15
Rettinger etter ny gjennomgang:
- Oversikten: feilen «Canvas is already in use» er borte. Den oppsto når siden ble tegnet to ganger mens Chart.js ble lastet.
- Samlingen kan bli større enn 1 MB. GitHub gir ikke innholdet i vanlige svar for så store filer, så appen henter det da som råtekst. Uten dette ville redigering stoppet ved ca. 800 plater.
- Meldingen når diagrammene ikke kan lastes, nevner ikke lenger cdnjs.

## 1.15.0 – 2026-11-07
- Ny lenke «📖 Wikipedia ↗» til artisten øverst på artistsiden (ikke i artistlisten). Samme oppslag som for album: MusicBrainz → Wikidata → engelsk Wikipedia, ellers norsk.
- Artister uten MusicBrainz-kobling får et søk på engelsk Wikipedia med artistnavnet. Koble artisten med «🔎 Hent album» for en direkte lenke.
- Resultatet huskes på enheten i 30 dager.

## 1.14.0 – 2026-11-07
- Wikipedia-lenken under tracklisten slår nå opp artikkelen via Wikidata: engelsk Wikipedia først, ellers norsk. Finnes ingen av dem, åpnes et søk på engelsk Wikipedia.
- Svarer ikke Wikidata, brukes Wikidatas egen videresending til engelsk artikkel som før.
- Innholdspolicyen (CSP) tillater nå også kall til wikidata.org.
- Resultatet huskes på enheten i 30 dager (ett kall til MusicBrainz og ett til Wikidata per album).

## 1.13.0 – 2026-11-07
- Under tracklisten er Google-søket byttet med en Wikipedia-lenke («📖 Wikipedia ↗»).
  - Har MusicBrainz en Wikidata-kobling for albumet, åpnes den engelske Wikipedia-artikkelen direkte (via Wikidata).
  - Ellers (eller før koblingen er hentet, eller for plater uten MusicBrainz-kobling) åpnes et søk på engelsk Wikipedia.
  - Koblingen huskes på enheten i 30 dager, så det blir ett kall per album.

## 1.12.0 – 2026-11-04
- Navn, versjon og info-knapp (i) øverst til venstre (i sidemenyen på PC), med bruksanvisning og versjonsliste, som i de andre appene.

## 1.11.1 – 2026-11-04
Rettinger etter gjennomgang av koden:
- Tekst du holder på å skrive (notater, trackliste, singler) forsvinner ikke lenger når en bakgrunnsjobb eller en annen fane oppdaterer siden. Lagring bruker alltid den nyeste samlingen.
- Ødelagt adresse (f.eks. `#/album/%`) gir «Fant ikke siden» i stedet for en feil.
- Import og gjenoppretting: dobbelte id-er rettes, og du får beskjed om album som ikke blir med fordi artisten eller mappen mangler.
- «Hent info»: Avbryt mens info hentes stopper nå overskrivingen.
- Konfliktdialogen («Samlingen er endret et annet sted») venter til et åpent skjema er lukket, så du ikke mister det du holder på med.
- Hvis GitHub ikke svarer ved oppstart, beholdes den lagrede kopien på enheten i stedet for en eldre kopi fra GitHub Pages.
- Bedre valg av vinylutgave: alle utgivelser i MusicBrainz sjekkes (opptil 300, før 25), og utgaven som passer best med antall spor platen har fra før velges (±2). Hindrer at et bokssett erstatter en vanlig LP. Finnes ingen offisiell utgave med spor, prøves alle statuser.
- Bildebufferen (`sw.js`) lagrer bare bilder den kan kontrollere. Bilder fra andre nettsteder uten svar-info lagres ikke, siden de kan være feilsvar. Gammel buffer ryddes bort.

Sikkerhet:
- Innholdspolicy (CSP): siden kan bare kontakte seg selv, GitHub og MusicBrainz. Det begrenser hva et eventuelt skadelig script kunne gjort med GitHub-nøkkelen.
- Chart.js lagres som egen kopi i repoet (`vendor/`, hentes én gang fra npm av GitHub-jobben) og brukes før cdnjs. Til da brukes cdnjs som før.

## 1.11.0 – 2026-11-04
Albumsiden:
- Ny layout på PC/nettbrett: cover og trackliste til venstre, info, singler og notater til høyre.
  På mobil: cover, info, trackliste, singler, notater.
- Tracklisten viser spilletid per spor, total spilletid og A/B-sider med nummer fra 1 på hver side.
  Sider og spilletid hentes fra vinylutgaven i MusicBrainz når den finnes.
- Ny lenke under tracklisten: «Søk etter vinylplaten på Google».
- Singler vises uten bilde: tittel, år og spilletid (spilletiden for samme spor på albumet).
- Notatene ligger under singlene.

Redigering:
- Tracklisten kan redigeres med sider og spilletid: «Side A» / «Side B» på egne linjer, spilletid til slutt (3:45). «A1 Tittel» forstås også.
- «🔎 Hent spilletid og sider» på albumsiden for plater som mangler det, med «Angre».
- «🎵 Spilletid og sider» under Data og backup henter for alle plater som mangler det (ca. 1 sekund per plate).

## 1.10.0 – 2026-11-04
- Ny boks «Singler» på albumsiden: singlene som ble gitt ut fra albumet, med år og cover. Trykk for detaljer på MusicBrainz.
  - Hentes fra MusicBrainz-relasjonen «single from» (singel tatt fra albumet).
  - Er ingen registrert: artistens singler med samme tittel som et spor på albumet, utgitt fra året før til 3 år etter, merket «sannsynlig».
  - Huskes på enheten i 30 dager, så det blir ingen lagringer til GitHub av å bla. ↻ henter på nytt.
  - Vises også for besøkende uten redigeringstilgang.
- Singler kan legges inn eller rettes for hånd (én per linje, år i parentes). Da lagres de på platen. Tøm feltet for å hente fra nettet igjen.
- Krever at platen er koblet til nettet med «🔎 Hent info».

## 1.9.0 – 2026-10-31
- Hent info for én plate overskriver nå med info fra nettet: tittel, år, sjanger, cover og trackliste (og artistnavn for plater i mapper).
  Pris, tilstand, kjøpsdato, notater og eierstatus beholdes. «Angre» i 7 sekunder.
- Knappen vises på alle plater: «🔎 Hent info», eller «🔎 Oppdater fra nettet» når platen har info fra før.
- «Hent info for alle» i en mappe fyller fortsatt bare tomme felt.
- Ønskeliste og favoritter: artister med flere album samles i en stabel, som i mappene. Gjelder egne sider og boksene på Oversikten.

## 1.8.0 – 2026-10-31
- Mapper: artister med 2 eller flere plater i samme mappe samles automatisk i en stabel med antall plater.
  Trykk på stabelen for å se platene. Søk i mappen viser treffene enkeltvis.
- Fra en stabel: «＋ Legg til plate» og pluss-knappen fyller ut artistnavnet. Albumsiden viser «📁 Mappe › Artist» som vei tilbake.
- Rettet: lange artist- og albumnavn kunne gjøre rutenettet bredere enn skjermen på mobil (Samling, mapper m.fl.).

## 1.7.0 – 2026-10-30
- Artister: artistene vises først, mappene nederst.
- Samling: mappene står sist i filteret.
- Ny plate rett i en mappe med «＋ Legg til plate» på mappesiden (eller pluss-knappen i mappen). Artistnavnet skrives som tekst,
  med forslag fra navn du har fra før, og det lages ingen egen artist. «Hent info fra nettet etter lagring» er valgt som standard.

## 1.6.0 – 2026-10-30
Oversikt:
- «Mest komplette artister», «Album per artist» og «Topp 10 artister» viser bare artister du eier minst 2 plater av.
- Ønskelisten på oversikten viser alle platene i en egen boks som kan rulles, sortert på artist.

Hent album:
- Ingen album er forhåndsvalgt. Du krysser av selv, eller bruker «Velg alle».

Mapper (nytt):
- Lag egne mapper, f.eks. «Til salgs» eller «Diverse», for å samle plater uten å ha mange artister. Mappene vises øverst på Artister-siden.
- «📁 Flytt til mappe» på albumsiden. Platen beholder artistnavnet. Blir artisten tom, får du spørsmål om å slette den. Kan angres.
- Flytt mellom mapper, eller tilbake til en egen artist (artisten opprettes på nytt om den er slettet).
- «🔎 Hent info for N plater» i mappen søker opp hver plate (artist + tittel) i MusicBrainz og fyller ut år, cover og sjanger.
  Bare sikre treff brukes. Tracklister hentes i bakgrunnen.
- «🔎 Hent info» på albumsiden for plater uten MusicBrainz-kobling. Viser treff du velger mellom, og lar deg justere søket.
  Bare tomme felt fylles ut.
- Plater i mapper teller med i totaler, samlingsverdi og diagrammet per tiår, og vises i Samling (egen mappe-chip) og Mangler.
- Sletting av mappe sletter platene i den, med bekreftelse og «Angre».

## 1.5.0 – 2026-10-29
- Samlingen lagres til GitHub 1 minutt etter siste endring i stedet for 1,5 sekunder. Færre commits og publiseringer.
- Ny knapp «💾 Lagre nå» øverst mens noe venter på å bli lagret.
- Lagrer straks når appen legges i bakgrunnen (som før). Lukkes fanen med ulagrede endringer, spør nettleseren først.

## 1.4.0 – 2026-10-29
Raskere coverbilder:
- Ny GitHub-jobb «Lagre cover» henter cover fra Cover Art Archive (250 og 500 px) og lagrer dem i repoet under `covers/`.
  Den kjører automatisk når samlingen endres. Egne cover-lenker lagres også (opptil 2 MB).
  Bilder for album som er slettet, ryddes bort. Album uten cover sjekkes på nytt etter 14 dager.
- Appen viser cover fra repoet (GitHub Pages) når de finnes, ellers fra nettet som før.
- Hver enhet husker coverbildene etter første visning (service worker `sw.js`), så de vises straks neste gang, også uten nett.
  Bare bilder bufres. Appen og samlingen hentes alltid fersk.

## 1.3.0 – 2026-10-29
Mindre mobildata:
- Rutenett og lister bruker 250 px-cover fra Cover Art Archive. 500 px brukes bare på albumsiden.
- Chart.js hentes først når Oversikten åpnes, og bare én gang.

Tryggere redigering:
- Bekreftelse før spor fjernes fra tracklisten og før et notat slettes.
- Albumskjemaet viser hva som blir fjernet (spor, notat, cover, pris, dato, tilstand) og krever et ekstra trykk på «Fjern og lagre».
- «Angre» i 7 sekunder etter sletting av album og artist, endring av eierstatus, tracklister og notater.
- Slettebekreftelsen sier tydelig hva som forsvinner.

## 1.2.0 – 2026-10-29
- Hent album automatisk fra MusicBrainz når en ny artist legges til (valg i skjemaet, på som standard).
- Velg riktig artist blant søketreffene, og velg album gruppert som studio, live, samle og annet. Studioalbum er forhåndsvalgt.
- Album legges inn som «Mangler» med år, sjanger og cover fra Cover Art Archive.
- Tracklister hentes i bakgrunnen. Vinylutgaven foretrekkes når den finnes.
- Knappen «Hent album» på artistsiden henter det som mangler for eksisterende artister.
  Album du allerede har med samme tittel får cover og trackliste, og legges ikke inn på nytt.
- Knappen «Hent trackliste» på albumsiden for album uten spor.
- Kall til MusicBrainz går i kø med minst 1,1 sekund mellomrom, og prøves på nytt hvis tjenesten er travel.

## 1.1.0 – 2026-10-29
- Samlingen ligger nå i `collection.json` i GitHub-repoet. Alle som åpner lenken ser samme samling.
- Lesemodus for alle. Redigering låses opp med en GitHub-nøkkel (fine-grained token med «Contents: Read and write»
  for Vinyl-Vault.io), som lagres bare på enheten den legges inn på.
- Endringer lagres automatisk til GitHub ca. 1,5 sekunder etter siste klikk. Statusvisning: Lagrer… / Lagret / Ikke lagret – prøv igjen.
- Varsler hvis samlingen er endret fra en annen enhet, og lar deg velge hvilken versjon som skal gjelde.
- Ulagrede endringer sendes neste gang appen åpnes.
- Ved første opplåsing tilbys en samling lagret lokalt i v1.0.0 lastet opp (en lokal backup tas uansett).
- Rettet: visningen kunne krasje hvis samlingen ble byttet ut mens et album som ikke lenger fantes var åpent.

## 1.0.0 – 2026-10-29
Første versjon.
- Oversikt med statistikk, samlingsverdi, siste innkjøp, mest komplette artister, ønskeliste og favoritter
- Fire diagrammer (Chart.js 4.4.0): album per artist, album per tiår, eier vs mangler, topp 10 artister
- Artistside med kompletthet i % og fremdriftslinje, søk og sortering
- Artistdetaljer med alle album; trykk ✅/❌ for å veksle eierstatus
- Albumdetaljer med cover, fakta, trackliste og notater som kan redigeres direkte
- Samling med søk, sortering (artist, album, år, kjøpsdato) og filter (eide, mangler, alle, valgte artister)
- Mangelliste gruppert per artist
- Legg til, rediger og slett artister og album, med bekreftelse før sletting
- Automatisk generert cover når cover-URL mangler
- Eksport/import av JSON, backup og gjenoppretting i nettleseren
- Eksempeldata: Pink Floyd, Dire Straits, Iron Maiden og Rush
