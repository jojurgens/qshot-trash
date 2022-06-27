# -*- coding: utf-8 -*-
try:
    from . import qclock_gui as gui
    from .qclock_gui import QClockWindow, show
except:
    print('Probably failed to import Qt')


_OTHER_TASKS = u"""Andre Kostnader
Anim Test
Animasjonsmateriell
Animasjonsregi
Animation Supervisor
Animator 1
Annet Personale
Asset Supervisor
Break Down/Produksjonsplan
Cgi Supervisor
Comp Supervisor
Dekorasjon 1
Dekorasjon 2
Design
Edit (Technical)
Ideling
Innspillingsleder
It Support Animasjon
Kameraassistent
Klippeassistent
Klipper
Manuskript
Møtekostnader
Nedbrekk
New Employee / Setup
Online Tekster
Pipelineutvikler
Pre-Prod: Asset R&D
Pre-Prod: Design
Pre-Prod: Model
Pre-Prod: Møtekostnader
Pre-Prod: Prosjektleder/Line Producer
Pre-Prod: Rig
Pre-Prod: Rig R&D
Pre-Prod: Storyboard/Animatic
Presentasjon
Production Designer
Produksjon Trailer/Teaser
Produksjonsleder
Produsent
Prosjektleder/Line Producer
Regissør
Rig Supervisor
Roms, Poses
Scenograf
Storyboard/Animatic
Tech Fix
Teksting/Oversett
Testing/Delivery
Textless Versjon
Utvikling: Design
Vfx Development
Vfx Supervisor""".split('\n')