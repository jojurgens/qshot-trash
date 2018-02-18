#!/usr/bin/python
# -*- coding: utf-8-*-

##
##for old, new in [('dippy', 'duppe'),
##                 ('swifty', 'kjapp'),
##                 ('gull', 'klaeb'),
##                 ('gill', 'klure'),
##                 ('crane', 'krana'),
##                 ('smacky', 'sjarke'),
##                 ('big_blinky', 'storeblink'),
##                 ('trawler', 'traale'),
##                 ('trolley', 'tralle')]:
##	ass = Asset.find_one(Asset.code==old, Asset.projectname=='elias')
##	ass.code = new
##	for t in ass.tasks:
##		print t.code,  t.code.replace(old, new)
##		t.code = t.code.replace(old, new)
##Asset.commit()

PROPS = u"""
lyslenke	HELINOR	old (crate with bulbs)
Bannere	DUPPE & KRANA	new
Lykter	DUPPE & KRANA	old (lanterns)
Vimpler	HELINOR	old
skjerm i bauen til ELIAS? (del av karakterdesign?)	ELIAS & GÅPÅ	in char
Fisk (sild) i flertall	KLURE & KLÆB	old
crab	KRANA & KLÆB	old
Beskjed fra hurtigruten (er den fysisk, eller i HÅKONS hukommelse?)	HÅKON	omit
Poleringsklut	GOLIAT & ELIAS	old (use dusting tool)
kamera/telefon til "selfie-stang"	JENTEBÅT	in char
Fiskeskilt	KLURE	--
Søppelkasse med lokk	KLÆB & KLURE	new
Søppelkasse-innhold?	KLÆB & KLURE	old (use div props)
Hvit fender med gullstriper	LE CURBÅTSIER & ELIAS	new
Elias' kamera? Samme som skjerm?	ELIAS	in char
Partyhatt	KRUSE & ELIAS	old
Paraplydrink (på dekket)	TRÅLE	new
crate Norwegium	GAFFELTRUCKER	new
Roboter for å konvertere Elias	ELIAS	new (combine goliat tools)
Nye deler?	ELIAS	in char
olje, hvordan løse?	TRUCKER & DAY-CRUISER	FX
oljete fisk	KLURE & FISKEBÅT	old
Lenser for olje	ELIAS	x
planke	LITEN ARBEIDSBÅT	omit
tørrfisk (hundrevis)	TØRRE & ELIAS	new
Vannslanger (karakterer?)		new
kveil med tau	KLURE	omit
bøtte med sild	KLURE & KLÆB	old
måkebæsj (generic) several scenes	CROONERBÅT	new
slepetau	HURTIGRUTEN & FISKEBÅT	new
radar på taket av hytta	HELINOR	omit
Norwegiumbiter (?)	VÅGHALS	omit
bølgeblikkplate	ELIAS	new
Flaggermus (karakter?)		new
Lenker	VESLE-BORET & LILLE-GRAVE & GRABBEN & KULA	new (based on Elias' chain)
hamburger (?) i papir	KLURE	old (use the sausage)
festepunkt lenke, under vann	DUPPE	in set
nett med fisk, åpnes, fisk detter på Våghals	HELINOR & VÅGHALS	in char
fjær	VÅGHALS	new (based on klure)
nødbluss	VÅGHALS	vfx
Sprekk i fjellet	DUPPE	new
fiskerester og fugleskit	VÅGHALS	in char
fiskeskjelett	KLURE	old (use from Knutsen)
grus og store steiner, bergmateriale		3 different size stones (new)
garn, Helinor surrer inn Kulas kule	TRÅLE & HELINOR & KULA	omit
trenings"L", redningskøytekostymer	STELLA & RACER & RECER & BAJAS & BERIT	new (insert in Racer og Recer asset)
Nytt havneanleggdeler	GRABBEN & KULA	omit
nye sveiseplater (kostyme)	VÅGHALS	x
""".split('\n')
from qshot.sql.model import Asset, Project
PRJ = Project.find_one(Project.code=='elias')
for line in PROPS:
	if line:
		ass, chars, status = line.split('\t')
		chars = ' & '.join([x.lower().capitalize() for x in chars.split(' & ')])
		if chars and status:
			descr = '%s - %s' % (chars, status)
		else:
			descr = chars or status
		#chars = '#'.join([x.lower().capitalize() for x in chars.split(' & ')])
		#status = status.replace('new','NEW').replace('old','OLD').replace('omit','OMIT')
		if 'old' in status:
			tags = 'OLD'
		if 'new' in status:
			tags = 'NEW'
		if 'omit' in status:
			tags = 'OMIT'

		ass  = Asset(ass, project=PRJ,
		             tagstr = tags,
		             description = descr,
		             type = 'prop')
		ass.add_to_session()
Asset.commit()



##