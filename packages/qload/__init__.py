# -*- coding: utf-8-*-

__version__ = '4.0-alpha1'

def launch():
	from .manage import launch
	return launch()

# A lot of crashing started happening when auto selecting first row in grid after load
_CRAZYCRASH = True
SHOW_EXTRA_STUFF = False
SHOW_SHOTS = False

import qshot
API3 = False
API_ASSERT = False
CHECK_FILE = True
SHOW_SUBTABS = True
QGRID = 'whenVisible' # crash galore in Maya

u"""TODO

Project-config for steps

ja hei

Her er en ønskeliste sålangt, sikkert mer men jeg har notert ting etterhvert som jeg har oppdaga de, deler av det her trenger sikkert mer forklaring.

- Sammsvar mellom thumbnails i publish og thumbnails i qload.
- Virker ikke som qshot blir oppdatert når man publisher assets.
- Screengrab har en tendens til å forvirre, kan vi bare bruke thumbnails?
- check boxes for model light og rig, og hvis man åpner qload i en anim scene så blir bare rig huka av, ellers reffer de feil scene.
- Det ønskes at rekkefølge på model, rig og look bestandig er den samme.
- når man bruker piltastene opp og ned når man har valgt en asset, oppdateres ikke lista til høyre over model, look og rig.
- Hadde vært fint med status på model, rig og look.

FIXED
- Raskere startup (dette er beta - skru på qmenu>scripts>Fast Qload Startup)
- Søke felt over asset lista, slik at man slipper å bruke tid på å lete i lista, ofte er lista så lang at man bruker lang tid.
- Hadde vært fint med shapes i tillegg til model, rig og look.
- Refferencing funker ikke, hvis man høyreklikker på model, look eller rig, fint hvis det hadde funka.
- Det ønskes at registrering av assets skjer "behind the scenes", dette er noe artister burde slippe å tenke på.
- at create knappen funker, nå ser den ut til å ikke gjøre noe.

Frodo:
Ingenting som haster, men jeg savner 2 ting, 1: hvis man starter qload, og
qload vinduet allerede fins, at det popper opp. nå hvis det vinduet liger
bak 100 andre vinduer, så må man lete til man finner det, hadde vært
fint om det poppa opp hvis det var minimert, og at det kom til fronten av
alle vinduene. 2: det at man kan unreffe references, jeg reffer utrolig
mange ganger fra qload daglig, hadde vært fint om kan kunne høyreklikka
og unreference i stedet for å finne tak i refference editorn hver gang man
skal fjerne en refference.
"""
# bugs 2018:
# Snapshot fails and window hangs when registering currently open file
# Hide stupid tools iconButton in SnapShot dialog

# Run in Maya:
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\packages')
sys.path.append(r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev')
import qload.manage
qload.manage.launch()
"""