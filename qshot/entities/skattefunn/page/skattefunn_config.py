# -*- coding: utf-8-*-
PROJECTS = {


}

COLORS = {
	'beta1':      ('lightblue', 'black'),
	'debrief':    ('orange', 'black'),
	'stabil':     ('lightgreen', 'black'),
	'beta2':      ('lightgrey', 'black'),
	'Unknown1':   ('pink', 'black'),
	'sende_data': ('purple', 'white'),
	'prioritere': ('blue', 'white'),
	'log':        ('green', 'white'),
	'rapport':    ('brown', 'white'),
	'sky':        ('fuchsia', 'white'),
	'sporing':    ('teal', 'white'),
	'Unknown2':   ('pink', 'black'),
	}

HOTKEYS = {
	'beta1'     : ('control', '1'),
	'debrief'   : ('control', '2'),
	'stabil'    : ('control', '3'),
	'beta2'     : ('control', '4'),
	'sende_data': ('alt', '1'),
	'log'       : ('alt', '2'),
	'rapport'   : ('alt', '3'),
	'sky'       : ('alt', '4'),
	'sporing'   : ('alt', '5'),
	'prioritere': ('alt', '6'),
}

NAMES = [
	['beta1'       , u'Beta 1'             , u'BETA V1 - Produksjon'                                     ],
	['debrief'     , u'Debrief Beta 1'     , u'Debrief på BETA V1'                                       ],
	['stabil'      , u'Stabil løsning'     , u'Utvikling av en mer stabil løsning'                       ],
	['beta2'       , u'Beta 2'             , u'BETA V2 - Produksjon'                                     ],
	['Unknown1'    , u'Unknown1'           , u'Unknown1'                                                 ],
	['sende_data'  , u'Sende data'         , u'Standardisere sending av data til prosessering'           ],
	['prioritere'  , u'Prioritering'       , u'Prioritere rekkefølgen på prosesserings oppgavene'        ],
	['log'         , u'Logging'            , u'Overvåkning og logging'                                   ],
	['rapport'     , u'Rapportering'        , u'Data rapportering/integrering'                           ],
	['sky'         , u'Skytjenester'       , u'Integrasjon mot sky tjenesteleverandører'                 ],
	['sporing'     , u'Data-avhengigheter' , u'Sporing av data-avhengigheter'                            ],
	['Unknown2'    , u'Unknown2'           , u'Unknown2'                                                 ],
]

NAMES_DICT = {x[0]: {'key': x[0], 'display': x[1], 'full': x[2]} for x in NAMES}


REALTIME_TEXT = u"""<p>Et av de største tidstyvene for en filmproduksjon er en tiden fra en artist begynner å lage et bilde, til en regissør har mulighet til å kommentere på et ferdig bilde. </p>
  <p>Målet er at artisten skal kunne jobbe i sitt verktøy, enten det er fysisk eller virtuelt med en regissør og se på det kreative arbeidet i sanntid.
  </p>
  </p>
<p>Vi skal <strong>plassere virtuelle objekter i sanntid</strong>, på toppen av det fysiske. Dette skal forskes på med produksjonen KardemommeBy, hvor vi håper at vi kan ha <strong>enkelte dukker i 3D</strong>, fremfor fysisk. </p>
<p>Del to handler om artister og deres programvare hvor vi ønsker å kunne skape en <strong>samarbeidsplattform i realtid, på tvers av software og roller</strong> i selskapet.</p>
<p><strong>Felles</strong><br>
Vi må begrense oss til bruk av <strong>samme visnings teknologi</strong>. Dette er en avgrensning av mulighetene, men det tvinger studioet til å <strong>sette en standard</strong>. Det er ønskelig at visnings teknologien er <strong>open-source</strong>.<br>
</p>
<p><strong>Hovedmål -&nbsp;</strong>&nbsp;Hva skal dere utvikle? Beskriv kort sluttresultatet:</p>
<p>Vi skal kunne gjennom et kamera, eller skjerm <strong>kunne se 3D objekter på fysiske objekter</strong>. Eksempelvis så skal vi kunne plassere Tobias i tårnet sitt. Hvor tårnet er fysisk, og Tobias er virtuell.</p>
<p>Vi skal kunne <strong>benytte samme filer og samme teknologi</strong> på tvers av delene i prosjektbeskrivelsen. <u>Vi skal kunne ha en artist som sitter i Oslo og jobber der, oppdatere Tobias i sanntid på serveren, mens en fotograf som er i Kristiansand Dyrepark skal kunne ser at Tobias blir oppdatert i tårnet</u>.</p>
<ul>
  <li>Vi må tidlig identifisere felles programvare og filer, og hvor vi kan ha en felles  plattform.</li>
  <li>Jobbe med forskjellige sanntids motorer, leke og lage idèr på hvordan vi kan gjennomføre. </li>
  <li>Teste forskjellige realtime motorer.    </li>
  <li>Få inn et prosjekt som vi kan bygge en sanntids prototype arbeidsflyt.    </li>
  <li>Teste Unity og Unreal.</li>
</ul>
<p>DevOps rutiner. Roadmap og Debrief - Vi skal bygge opp Agile rutiner for vedlikehold. Vi skal bygge opp en backlog fra BETA V2, og sette systemet smått i drift.<br>
</p>
<p><strong>Utfordinger</strong></p>
<ul>
  <li>  Når vi viser bildene på kino,  kan vi ikke “jukse” på samme måte som når det bare vises på en mindre  TV.</li>
  <li> Kjempe mot <strong>låste filformater</strong> og skjulte nedlastings mekanismer mot spesifikke bokser, utstyr.</li>
  <li>Løse måten vi skal <strong>spore lokasjonen til det fysiske</strong>, som Tobias sitt tårn, og kamera, får å så putte inn 3D figurene, med riktige skygger og lys. Det blir en utfordring!<br>
  </li>
</ul>
<p><strong>Hva er nytt eller forbedret ved varen, tjenesten eller produksjonsprosessen.</strong></p>
<p> Det å kutte ned tid fra noe lages, til noe kan bedømmes vil skape for oss en helt ny arena vi kan jobbe på. Vi kan kanskje doble antallet produksjoner som vi gjennomfører med de få ansatte vi har.</p>
<p>Hvis vi klarer å plassere Tobias i tårnet i sanntid, så kan vi også begynne å se på andre 3D objekter i sanntid, for andre formål. </p>
<p><strong>Kommersiell eller annen nytte </strong><br>
  Bedriften vil vesentlig senke sin produksjonstid, og <strong>artister og regissører kan samarbeide i sanntid</strong>.</p>
<p><strong>Ny kunnskap og nye ferdigheter</strong></p>
<ul>
  <li>  Et interchange file-format, som kan vise 3D innhold til alle roller i sanntid.</li>
  <li> Vi skal ha fått det visningsformatet og visnings systemet til å fungere på proprietære løsninger.</li>
  <li> Sanntids konfigurasjonene som vi har laget, skal lett kunne leve på flere produksjoner om<br>
    hverandre.</li>
  <li> Vi skal ha bygget det på en ny og modulær måte, som gjør at vi kan lett holde systemet oppdatert.</li>
</ul>"""
u""" Et av de største tidstyvene for en filmproduksjon er en tiden fra en
artist begynner å lage et bilde, til en regissør har mulighet til å
kommentere på et ferdig bilde. Målet er at artisten skal kunne jobbe i
sitt verktøy, enten det er fysisk eller virtuelt med en regissør og se
på det kreative arbeidet i sanntid.

Del en handler om det fysiske, hvor vi skal plassere virtuelle objekter i
sanntid, på toppen av det fysiske. Dette skal forskes på med
produksjonen KardemommeBy, hvor vi håper at vi kan ha enkelte dukker i
3D, fremfor fysisk. Vi kan det fysiske, da dette ble gjort under Flåklypa
Filmene, men vi har ikke gjort dette virtuelt.

Del to handler om artister og deres programvare hvor vi ønsker å kunne
skape en samarbeidsplattform i realtid, på tvers av software og roller i
selskapet.

Felles - Vi må begrense oss til bruk av samme visnings teknologi. Dette er
en avgrensning av mulighetene, men det tvinger studioet til å sette en
standard. Det er ønskelig at visnings teknologien er open-source.
"""

TOOLTIPS = {
	'Unknown1': 'Possibly include on Realtime',
	'Unknown2': 'Possibly include on Batch',
	'prototype2': u"""<h3>Prototype V2 (Aug-Okt 2020)</h3>
<p>Vi skal nå teste med mer fysisk hardware som vi må kjøpe eller leie inn til
  prosjektet. Vi må teste utfallet med de sanntids motorene som kommer fra
Prototype V1. Vi ønsker å få opp en test plattform så fort som mulig</p>
<p>Nå kobler vi det fysiske med det virtuelle, hvor langt kan vi ta eksisterende
  software, uten store modifikasjoner? Vi har allerede funnet ut at vi må hyre på
en utvikler ekstra for å kunne gjennomføre pga vendor lock ins.</p>
<p><strong>Sette opp Prototype V2</strong> - Vi skal fysisk sette opp Prototype V2 i et lager, og begynne å teste<br>
01.08.2020 - 31.10.2020</p>
<p><strong>Prototype til BETA</strong>- Vi skal bumpe opp prototype V2 til et BETA produksjonsverktøy<br>
  01.10.2020 -30.11.2020</p>""",

	'beta1': u"""<h3>BETA V1 - Produksjon (Nov 2020 - Juni 2021)</h3>
<p>Vi bør ha kommet opp på et BETA Nivå, som kan vesentlig
  styrke en tenkelig produksjon. Vi må også vise dette til eiere i bedriften for å få
videre dekning for prosjektet.</p>
<p><strong>Utfordinger: </strong>Det vil være mange bugs med å ha pushet prosjektet så fort. Vi har fortsatt muligheten åpen for å bytte sanntids motorer.</p>
<p><strong>BETA V1</strong> - Vi skal teste dette med et opptak som foregår i Januar. Vi vet ikke om alt vil fungere men prosjektet vil avhenge av det.</p>
<p>01.11.2020 - 30.06.2021</p>""",

	'debrief': u"""<h3>Debrief på BETA V1 (juli-sept 2021)</h3>
<p>Vi skal ta lærdom av det vi lærte for BETA V1. Hva fungerte, hva må optimalisere. Vi er ikke helt klare på detaljene, ettersom<br> det ikke er gjennomført. Men vi vil i sommerperioden ta en fot i bakken og revurdere.</p><p>Utarbeide med en Agile måte, en debrief prosess hvor vi kan lage en liste over bugs som oppstår, og prioritere dem på hva som er viktigst å endre før vi går videre. Et spesifikt mål, er at vi her bestemmer oss for valgt sanntids motor.</p>
<p>01.07.2021 - 30.09.2021</p>""",


	'stabil': u"""<h3>Utvikling av en mer stabil løsning (sep-des 2021)</h3>
<p>Når vi nå har hatt en lengre BETA periode, så skal vi videreutvikle løsningen og jobbe med de problemene som oppsto.</p><p>Ut i fra problemene som vi har funnet, så skal vi arbeide med å ta dem ned.</p>
<p>Utvikle basert på den Agile sprint planen som ble lagt under Debrief.<br>
01.09.2021 - 31.12.2021</p>""",

	'beta2': u"""<h3>BETA V2 - Produksjon (jan-apr 2022)</h3>
<p>Vi bør ha kommet opp på et BETA Nivå, som kan vesentlig styrke en tenkelig produksjon. </p>
<p>Det vil være mange bugs med å ha pushet prosjektet så fort. Vi har fortsatt muligheten åpen for å bytte sanntids motorer.</p><p>Vi skal teste dette med et opptak som foregår i Januar. Vi vet ikke om alt vil fungere men prosjektet vil avhenge av det.</p>
<p>01.01.2022 - 30.04.2022</p>""",

	'sende_data': u"""<h3>Standardisere metoden for å sende data til prosessering
</h3>
<p>En prosesserings-jobb kan inneholde mye materiale - f.eks fil-lenker og innstillinger som varierer etter program og produksjon. Data må hentes in fra andre deler av systemene våre - som lengde på shots, navngiving og plassering av ut-filer, og andre prosjekt-spesifikke innstillinger som må settes riktig i filene før de sendes. Vi må ta høyde for forskjeller mellom operativsystem, maskiner og software-versjoner. Alt dette må standardiseres gjennom et system som bygger opp og sender jobben. </p>

<ul>
  <li dir="ltr" aria-level="1">
    <p dir="ltr" role="presentation"><strong id="docs-internal-guid-f0074bca-7fff-8d97-d1ad-2a073008f498">Researche eksisterende løsninger<br />
      </strong>Studere hvordan dette er gjort i forskjellige animasjons-software, men også vurdere og teste open source løsninger som ikke er utviklet spesifikt for vår bransje. Bygge &ldquo;job builders&rdquo; som fungerer med de systemene vi ser som mest aktuelle. Ut fra dette vil vi fastsette grunnleggende prinsipper for hvordan vårt API skal designes&nbsp; - slik at vi sikrer kompatibilitet med mer enn ett alternativ</p>
  </li>
  <li dir="ltr" aria-level="1">
    <p dir="ltr" role="presentation"><strong id="docs-internal-guid-f0074bca-7fff-8d97-d1ad-2a073008f498">Implementere for hvert program og forskjellige produksjoner<br />
      </strong>Samle opp alle løsninger som pr i dag brukes til å sende prosesserings-jobber, og kombinere mest mulig til et overordnet rammeverk som er helt software-agnostisk. Redusere mengden &ldquo;hacks&rdquo; og individuelle løsninger så mye som mulig - men samtidig gjøre det enkelt å implementere nødvendige overstyringer av standarden, etter hva hvert program og produksjon behøver</p>
  </li>
  <li dir="ltr" aria-level="1">
    <p dir="ltr" role="presentation"><strong id="docs-internal-guid-f0074bca-7fff-8d97-d1ad-2a073008f498">Sikre kompatibilitet<br />
      </strong>Systemet må fungere både med aktive produksjoner, og med ferdige filmer (ettersom det ofte er behov å produsere mer materiale til markedsføring, oppfølgere, etc til disse).&nbsp; En stor del av oppgaven blir derfor å utvikle og kjøre automatiserte tester mot alle produksjoner og programmer. Samtidig må systemet konstrueres slik at det er så lett som mulig å implementere nye programmer og teknologier i fremtidem, uten å bryte kompatibilitet med det vi har pr i dag.<strong>&nbsp;</strong></p>
  </li>
  <li dir="ltr" aria-level="1">
    <p dir="ltr" role="presentation"><strong id="docs-internal-guid-f0074bca-7fff-8d97-d1ad-2a073008f498">Skalerbarhet<br />
      </strong>Sikre at prosseseringsjobber kan sendes til alt fra en enkelt maskin til hundrevis eller tusenvis av maskiner i skyen. Vi må automatisere skalering av antall maskiner, samt oppsett av maskiner, for å sikre at alle maskiner opererer i samme miljø. Vi må kunne kjøre automatiserte tester på maskinene for å kontrollere at alle fungerer likt, og kunne avdekke flaskehalser på et tidlig tidspunkt.</p>""",

	'prioritere': u"""<h3 dir="ltr"><strong>Prioritere rekkefølgen på prosesserings oppgavene.&nbsp;</strong></h3>
<p dir="ltr">Alle jobber som blir sendt inn i prosesserings køen må få satt priorititet. Systemet som skal prioritere må kunne ta avgjørelser basert på inndata informasjon - alt fra deadline, til ressurs kabal over antall prosesserings enheter og tilgjengelighet. Systemet må kunne oppdatere prioriteter underveis, slik at endringer i eksterne data - som tidsfrister - påvirker prioritering av jobber som kjører eller står i kø</p>
<p dir="ltr">FOU utfordringer<br />
  Hvordan skal systemet vite hva som skal prioriteres? Hvordan velge mellom flere likt prioriterte jobber. På hvilke måter kan vi basere prioritering på informasjon fra andre systemer, for eksempel planleggingsdata fra scheduling-systemet. Hvordan kan vi identifisere tidligere jobber som ligner, og sette prioritet basert på hvor lang tid disse tok, hvor mange feil, etc? På hvilke måter kan vi bruke AI/maskinlæring for å finspisse hvordan avgjørelsene om prioritet tas</p>
<br />
<ul>
  <li dir="ltr" aria-level="1">
  <strong>Research</strong><br />
      Det finnes såvidt vi vet ingen funksjonalitet for dette i systemer som er rettet mot vår bransje, så her må vi se på tilsvarende funksjonalitet på andre områder - for eksempel AI og machine learning. Vi må gå grundig gjennom hvilke faktorer som kan påvirke prioritet - både teknisk og relatert til produksjonsstyring - og hvordan de skal vektes mot hverandre</strong></p>
  </li>
  <li dir="ltr" aria-level="1"><strong id="docs-internal-guid-bcce1d65-7fff-730f-d7b1-a5c66ea7a1ec">Prototype<br />
  </strong>Utvikle et sett med plugins som hver behandler en enkelt faktor - f.eks mengden feil på tidligere prosesser som har blitt kjørt på samme sett av filer, deadline på shotet prosessen tilhører, eller hva som stopper opp lenger ned i produksjonskjeden om ikke prossessen blir ferdig. Disse gir en poengsum som kan legges sammen for å bestemme prioritet.&nbsp;  </li>
  <li><strong>Redigeringsverktøy</strong><br />
    Et grafisk grensesnitt som visualiserer prioritetskøen, og de forskjellige faktorer som påvirker prioriteringer. Disse kan så overstyres av artistene ved at de flytter om på prioriteringer, og endrer vektingen melom faktorer. Dette bestemmer den endelige prioriteten - og alle avgjørelser som tas lagres i database for fremtidig bruk til for eksempel maskinlæring</li>
</ul>""",

	'log': u"""<h3 dir="ltr"><strong id="docs-internal-guid-dfdb16d6-7fff-d25e-25d0-aff82dc7ee11">Overvåkning og logging</strong></h3>
<p dir="ltr">Systemet må kunne overvåke samtlige prosesser som systemet har startet - inkludert minnebruk, nettverk og CPU. Det må kunne lese og publisere loggene for hver prosesseringsjobb i sanntid. Dette er uavhengig av hvilke programmer vi bruker til å styre selve prosesseringen. Vi må kunne agere på hendelsene i en logg, om det kommer en feilmelding så må systemet kunne stoppe jobben og varsle om feil.&nbsp;</p>
<p dir="ltr">Finne en optimal måte å hente ut relevant informasjon og lagre loggene så standardisert som overhodet mulig, uavhengig av operativsystem, eller databehandlings-type. Teste ut forskjellige systemer for analyse og søk i loggene og andre rapporterte data. Se på muligheter for å bruke AI til å forbedre og effektivvisere tolkning av logger - for å lettere kunne se mønster i tekniske feil som gjentar seg, og hvilke forhold de forekommer under.&nbsp;</p>
<ul>
  <li dir="ltr" aria-level="1">
     <strong>Lagring og behandling av logger</strong><br />
  Hente ut relevant informasjon fra logger og lagre i en database for å kunne kjøre tekst-søk på alle typer jobber.&nbsp;</li>
  <li dir="ltr" aria-level="1"><strong>
     Feilsøking i logger</strong><br />
      Automatisk gjenkjenne feilmeldinger i logger, i første omgang&nbsp; ved å definere regler for hvilke ord og formuleringer som skal markeres - men med mulighet for å utvide til bruk av machine learning og AI senere. Feil som oppdages må rapporteres, og eventuelt bestemme om jobben skal stoppes automatisk</strong></p>
  </li>
  <li><strong>Brukergrensesnitt</strong><br />
    Et brukervennlig grafisk grensesnit for å kunne søke i logger, få oversikt over hvilke feil som forekommer - inkl når de først dukket opp, på hvilke maskiner og hvor ofte feilen forekommer - med muligheter til å analysere hvilke faktorer som spiller inn - for eksempel software versjon, operativ system, en spesifikk type maskiner, etc.</li>
</ul>""",

	'rapport': u"""<h3 dir="ltr"><strong id="docs-internal-guid-98972319-7fff-508e-6fbb-97d30ddce184">Data rapportering/integrering</strong></h3>
<p dir="ltr">Man må kunne sende jobber direkte fra Qvistens sentrale sentrale in-house system&nbsp; for ressursplanlegging og produksjonsstyring - og dette må så oppdateres med status på jobber i sanntid. Jobbene må linkes til de relevante poster for alle produksjons-elementer og arbeidsoppgaver i planleggingssystemet. Det skal være mulig å søke/filterere&nbsp; jobber etter hva de er knyttet til, og likeså søke i elementer og arbidsoppgaver ut fra status på jobber. Oppdateringen skal skje begge veier i sanntid.</p>
<p dir="ltr">Vi må finne en god måte å kunne standardisere og katalogisere enorme mengder informasjon fra alle applikasjoner. Batch-jobbene skal kunne behandles som en naturlig del av arbeidsflyten - slik at brukeren får en helhetlig opplevelse av alle deler av systemet. Her må vi teste forskjellige løsninger for innhenting av informasjon, se på hvordan disse dataene skal lagres, vaskes og filterers - og gjøre user-experience testing for å se på hvordan det kan presenteres for brukerne på en ryddig og strukturert måte.&nbsp;</p>
<br />
<ul>
  <li dir="ltr" aria-level="1"><strong>
     Grensesnitt for søk</strong><br />
      Kunne se informasjon om prosseseringsjobber, produksjonselementer og arbeidsoppgaver knyttet opp til hverandre i et visuelt grensesnitt. Kunne søke i data på tvers av flere databaser - for eksempel må en artist lett kunne se alle sine arbeidsoppgaver som det har blitt kjørt prosseseringsjobber på det siste døgnet</strong></p>
  </li>
  <li dir="ltr" aria-level="1">
     <strong>Automatisk oppdatering av status og arbeidsoppgaver</strong><br />
      Mange arbeidsoppgaver er avhengig av at visse prosseseringsjobber kjører ferdig. Pr i dag må artistene manuelt sjekke status på jobber de venter på. Her er det stort potensiale til å effektivisere arbeidet kraftig, ved å oppdatere statuser på arbeidsoppgaver automatisk og implementere forskjellige varslingssystemer, så artister f.eks kan få mail når en jobb er ferdig - og produsent, klipper og regissør får beskjed om materiale som skal godkjennes, legges inn i klippen o.l</strong></p>
  </li>
  <li><strong>Grensesnitt for visuell godkjenning</strong><br />
    For jobber som genererer visuelt materiale må dette kobles opp til de produsksjonselementer&nbsp; og arbeidsoppgaver som er knyttet til disse. Artister og regissør skal kunne kommentere på, godkjenne eller avvise jobber så snart de har begynt å kjøre - slik at vi kan stoppe jobber så raskt som mulig hvis det visuelle resultatet ikke blir godkjent. Dette er noe som ikke kan automatiseres - ettersom det stort sett er snakk om kunstneriske vurderinge, så arbeidsflyten for å gjøre dette jevnlig må være så effektiv og strømlinjeformet som mulig</li>
</ul>""",

	'sky': u"""<h3 dir="ltr">Integrasjon mot sky tjenesteleverandører</strong></h3>
<p dir="ltr">I perioder trenger vi å skalere opp kraftig ved å leie databehandlingskraft fra en skyleverandør. Dette må skje så sømløst som overhodet mulig fra et prosess-planleggingssystem. Et overordnet mål er at bestiller skal lett kunne konvertere sin jobb til en skyløsning og kunne få ferdig prosessert data tilbake i realtid.&nbsp;</p>
<p dir="ltr">Hvilken data trenger å være tilgjengelig for skytjenestene for at de skal kunne behandle forespørslene? Hvordan skal vi flytte data fra lokale tjenere til sky tjenere og vice versa. Hvilken skytjenester skal vi prosessere på? Hvordan skal integrasjonen se ut for sluttbruker? Hvordan sette opp jobber så de kan kjøre bpde i sky og lokalt, med misnt mulig endringer</p>
<ul>
  <li dir="ltr" aria-level="1">
    <strong>Overvåke og forutsi&nbsp; prosseserings-behov</strong><br />
      </strong>Registere hvor mye maskinkraft&nbsp; hver jobb bruker - og ut fra det gjøre en projeksjon av hvor mye ressurser som kreves en tid&nbsp; fremover - for å kunne forutsi når det blir nødvendig å skalere maskiner i skyen opp eller ned - og hvor mye materiale som må kopieres til skyen for prossesering. Dette må krysskobles med projeksjoner av kostnader for skytjenester og programlisenser, veid opp mot å kjøre jobbene på Qvistens egne maskiner over lenger tid</p>
  </li>
  <li dir="ltr" aria-level="1">
    <strong>Effektiv skalering av ressurser</strong><br />
      </strong>Vi vil ha et intergrert og automatisert system for å styre selve oppsettet, starting og stopping av&nbsp; sky-maskiner - som fungerer med alle de største leverandørene av skytjenester - og uavhengig av hvilket system vi bruker for distribuering av prosseseringsjobber</p>
  </li>
  <li><strong>Konfigurering og optimalisering</strong><br />
    Det er en enorm utfording å finne den optimale strukturen for nettverksarkitektur, VPN forbindelse, lagrings-oppsett og kompatibilitet mot flere forskjellige skytjeneste-leverandører. Dette innebærer omfattende testing av forskjellige oppsett mot forskjellige typer prosseserings-jober. Vi vil utvikle et&nbsp; mest mulig automatisert system for å teste ut forskjellige oppsett, med registering og sammenligning av resultater. Disse dataene kan vi så bruke til å overvåke systemene og oppdage&nbsp; flaskehalser
  </li>
</ul>""",
	'sporing': u"""<h3 dir="ltr">Sporing av data-avhengigheter </h3>
<p dir="ltr">Når systemet tildeler oppgaver til maskiner - må det kunne kontrollere at riktige programmer og program-tillegg&nbsp; er tilgjengelig for maskinen, at alle baner til filer og mapper er kompatible med Windows, Mac&nbsp; og Linux, og at alle filer jobben behøver er tilgjengelige. Disse må kunne installeres eller oppdateres automatisk om de mangler.</p>
<p dir="ltr">  Hvordan kan vi mest effektivt finne alle relasjoner mellom filer og programmer - og hvordan skal vi lagre og behandle denne informasjonen.&nbsp; Hvordan holde denne informasjonen oppdatert til enhver tid. Hvordan fastsette om avhengighetene krever en spesifikk plattform, eller om de kan kjøre på alle plattformer eller operativsystemer.&nbsp;</p>
<ul>
  <li><strong dir="ltr" role="presentation">Spore avhengighet mellom filer</strong><br />
    Linker mellom filer må registreres i database, slik at det er mulig å finne at filen A er avhengig av filene&nbsp; B og C&nbsp; - B er avhengig av D, E, F også videre. Denne informasjonen må oppdateres&nbsp; fortløpende, ettersom det stadig kommer nye versjoner av filer - og systemet må verifisere at ingen linker går til utdaterte filer. Disse sammenhengende registreres i database, slik at man&nbsp; raskt kan sjekke alle avhengigheter uten å måte åpne hver fil.</li>
  <li><strong> Styre applikasjons-avhengigheter og versjonering</strong><br />
    Ettersom vi gjerne har flere aktive produksjoner samtidig, er det ofte flere varianter av software med hvert sitt sett av inhouse utvidelser og spesialinnstillinger. Her trenger vi bedre, automatisert styring, som knyttes opp til andre systemer vi utvikler parallelt for å holde kontroll på dette (Open Studio prosjektet). For å bevare bakoverkompatibilitet, må vi lagre informasjon om konfigurasjonen hver jobb er kjørt med - for å lettere kunne kjøre nye jobber med samme oppsett senere</p>
  </li>
  <li><strong id="docs-internal-guid-d9dac0f5-7fff-58c9-c960-e83db63dd5f2" dir="ltr" role="presentation">Styre ressursbruk<br />
    </strong>Ved å finne alle relasjoner mellom filer, blir det mye letter å forutsi hvor mye diskplass som kreves på forskjellige tidspunkt, og hvor mye nettverkskapasietet forskjellige jobber vil behøve. Ved å linke fil-dataene opp mot schedule for prossesering, kan vi planlegge hvordan vi vil spre databruken utover for å ikke få altfor store ressurs-flaskehalser i perioder med ekstra mye aktivitet - og vi kan lettere finne materiale som kan fjernes fra skyen og/eller flyttes til billigere lagringsmedier</li>"""
}