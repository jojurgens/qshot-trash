def doDangDang(panel, parentSelection, csvData):
	parentSelection = parentSelection[0]
	key = parentSelection['date'].strftime('%b %d'), int(parentSelection['user.tb'])
	timelogs = csvData['flatt'].get(key, [])
	for i, tml in enumerate(timelogs):
		tml['id'] = i
		tml['entity_type'] = 'SpermBanken'
	panel.HACKSHIT_EntityTabWidget_Page.pageGrid.LOADER.fillGrid(timelogs)

"""
	{'AKTIVITET': <Aktivitet 611110: Administration - Produsent,
 'ANSATT': <Ansatt <Stian Skjelstad (159)>,
 'AnsattID': 159,
 'Avsnitt': '611110',
 'Bilagsnummer': -2145884972,
 'Dato': '2023-10-03T00:00:00',
 'DatoTekst': 'Oct 03',
 'Element1': '611110',
 'EndretDato': '2023-10-04T09:15:54.28',
 'HOURS_STEMPLE': 6.5,
 'HOURS_VIRKE': 6.5,
 'Jobbnr': '324901',
 'Notat': None,
 'Oppgavenr': '2012',
 'OpprettetDato': '2023-10-04T09:15:53.577',
 'TimeregistreringID': 287831,
 'data': {'ArbeidsartNr': '100',
          'Art': '
          'AvdelingID': '2',
          'EndretAv': 159,
          'FAntall': 6.5,
          'Faktor': 1.0,
          'Forelder': 0,
          'IpInn': -16777215,
          'IpRedigert': -16777215,
          'IpUt': -16777215,
          'Kostpris': 408.67,
          'Ma_Timer': 6.5,
          'OpprettetAv': 159,
          'OtValg': 32,
          'PlanFra': '2023-10-03T09:00:00',
          'PlanTil': '2023-10-03T16:30:00',
          'PosteringsKode': 'a',
          'RegistreringsType': 1300,
          'T_ArbT': 7.5,
          'TimeType': 0.0,
          'Tm_Stemple_inn': '2023-10-03T06:00:00',
          'Tm_Stemple_ut': '2023-10-03T12:30:00',
          'Tm_Virk_inn': '2023-10-03T06:00:00',
          'Tm_Virk_ut': '2023-10-03T12:30:00',
          'param': 10}}"""