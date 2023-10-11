import json
from datetime import datetime
from qshot.qsix import basestring

_digits = list('0123456789.')
def _to_int(data):
	return data.copy()
	for k, v in data.items():
		if k=='Notat':
			continue
		try:
			if isinstance(v, basestring):
				if v and all([x.isdigit() for x in list(v)]):
					data[k] = int(v)
				elif v and all([x in _digits for x in list(v)]):
					data[k] = float(v)
		except:
			print(k)
	return data

class Prosjekt(object):
	def __init__(self, data):
		data = _to_int(data)
		self._data = data
		self.Ansvarlig   = data['Ansvarlig']
		self.Avdeling    = data['Avdeling']
		self.Kundenummer = data['Kundenummer']
		self.OppgaveNotat= data['OppgaveNotat']
		self.OppgaveNr   = data['OppgaveNr']
		self.Oppgavenavn = data['Oppgavenavn']
		self.id          = data['id']

	def __repr__(self):
		return u'<Prosjekt {Oppgavenavn} - ({OppgaveNr})>'.format(**self.__dict__)

	def __getitem__(self, key):
		return self.__dict__.get(key, self._data.get(key))

##	def as_dict(self):
##		data = {}
##		for k, v in dir(self):
##			if k.startswith('_'):
##				continue
##			elif isinstance(v, Prosjekt):
##				data[k] = v.as_dict()
##			else:
##				data[k] = v
##		{k: v for k, v in [k for k in dir(self)}



class Ansatt(Prosjekt):
	def __init__(self, data):
		data = _to_int(data)
		self._data = data
		self.Aktiv            = data.pop('Aktiv')
		self.Ansattnummer     = int(data.pop('Ansattnummer'))
		self.AvdelingID       = data.pop('AvdelingID')
		self.EpostAdresse     = data.pop('EpostAdresse')
		self.Etternavn        = data.pop('Etternavn')
		self.Fornavn          = data.pop('Fornavn')
		self.Identifikator    = data.pop('Identifikator')
		self.Notat            = data.pop('Notat')
		self.Ok               = data.pop('Ok')
		self.RessursID        = data.pop('RessursID')
		self.SistEndretDato   = data.pop('SistEndretDato')
		self.AKTIVITETER      = []
		self.TIDSLOGGER       = []

	def __repr__(self):
		return u'<Ansatt <{Fornavn} {Etternavn} ({Ansattnummer})>'.format(**self.__dict__)


class Aktivitet(Ansatt):
	def __init__(self, data):
		data = _to_int(data)
		self._data = data
		self.AktivitetsNavn   = data.pop('AktivitetsNavn')
		self.AktivitetsNr     = data.pop('AktivitetsNr')
		self.Avsluttet        = data.pop('Avsluttet')
		self.AvsnittsNr       = data.pop('AvsnittsNr')
		self.Ferdig           = data.pop('Ferdig')
		self.FerdigDato       = data.pop('FerdigDato')
		self.JobbNr           = data.pop('JobbNr')
		self.OppgaveNr        = data.pop('OppgaveNr')
		self.SistEndretDato   = data.pop('SistEndretDato')
		self.Timer            = data.pop('Timer')
		self.Varenr           = data.pop('Varenr')
		self.id               = data.pop('id')
		self.ANSATTE          = []
		self.TIDSLOGGER       = []

	def __repr__(self):
		return u'<Aktivitet {AvsnittsNr}: {AktivitetsNavn}'.format(**self.__dict__)



class TidsLogg(Ansatt):
	def __init__(self, data):
		data = _to_int(data)
		self._data = data
		self.AnsattID           = data.pop('AnsattID')
		self.Avsnitt            = data.pop('Avsnitt')
		self.Bilagsnummer       = data.pop('Bilagsnummer')
		self.Dato               = data.pop('Dato')
		self.DatoTekst          = datetime.strptime(
			str(self.Dato).split('T')[0], '%Y-%m-%d'
			).strftime('%b %d')
		self.Element1           = data.pop('Element1')
		self.EndretDato         = data.pop('EndretDato')
		self.HOURS_STEMPLE      = data.pop('HOURS_STEMPLE')
		self.HOURS_VIRKE        = data.pop('HOURS_VIRKE')
		self.Jobbnr             = data.pop('Jobbnr')
		self.Notat              = data.pop('Notat')
		self.Oppgavenr          = data.pop('Oppgavenr')
		self.OpprettetDato      = data.pop('OpprettetDato')
		self.TimeregistreringID = data.pop('TimeregistreringID')
		self.AKTIVITET          = None
		self.ANSATT             = None
		#assert self.Avsnitt == self.Element1
		#assert self.HOURS_STEMPLE == self.HOURS_VIRKE

	def __repr__(self):
		return u'<TidsLogg {ANSATT[Fornavn]} - {Avsnitt}: {AKTIVITET[AktivitetsNavn]}, {DatoTekst} - {HOURS_STEMPLE}/{HOURS_VIRKE}h>'.format(**self.__dict__)



def hent_alle_forpulte_data():
	import time
	tm = time.time()
	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken-employees.json', 'r') as f:
		_ansatte = list(map(Ansatt, json.load(f)))
		ansatte = {ans.Ansattnummer: ans for ans in _ansatte}
		assert len(_ansatte) == len(ansatte)

	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken-aktiviteter.json', 'r') as f:
		_aktiviteter = list(map(Aktivitet, json.load(f)))
		aktiviteter = {akt.JobbNr: akt for akt in _aktiviteter}
		assert len(_aktiviteter) == len(aktiviteter)

	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken2.json', 'r') as f:
		tidslogger = list(map(TidsLogg, json.load(f)))

##	with open(r'S:\Schedule\qshot\tidsbanken_csv\prosjekter.json', 'r') as f:
##		prosjekter = list(map(Prosjekt, json.load(f)))


	lausunger = []
	for tml in tidslogger:
		if tml.Jobbnr in aktiviteter:
			akt = aktiviteter[tml.Jobbnr]
			ans  = ansatte[tml.AnsattID]
			tml.AKTIVITET = akt
			tml.ANSATT = ans
			akt.TIDSLOGGER.append(tml)
			ans.TIDSLOGGER.append(tml)
			if akt not in ans.AKTIVITETER:
				ans.AKTIVITETER.append(akt)
		else:
			lausunger.append(tml)

	print('Read csvs in {:.1f} sec'.format(time.time()-tm))

	for ans in ansatte.values():
		ans.AKTIVITETER = list(sorted(ans.AKTIVITETER, key=lambda x: x.AvsnittsNr))
		ans.TIDSLOGGER  = list(sorted(ans.TIDSLOGGER,  key=lambda x: x.Dato))

	dager = {}
	flat = {}
	for ans in ansatte.values():
		for tml in ans.TIDSLOGGER:
			key = (tml.DatoTekst, ans.Ansattnummer)

			dager.setdefault(key, [])
			dager[key].append(tml)


##			satanIgatan = {}
			flat.setdefault(key, [])
			flatt = flate_data(tml)
			if unikNoekkel(flatt) not in [unikNoekkel(x) for x in flat[key]]:
				flat[key].append(flatt)

##	TimeregistreringID = [x['TimeregistreringID'] for x in tidslogger]
##	len(TimeregistreringID) == len(tidslogger)

	return {
		'ansatte': ansatte,
		'aktiviteter': aktiviteter,
		'tidslogger': tidslogger,
		'dager': dager,
		'flatt': flat
	}

def unikNoekkel(tml):
	return (tml['AktivitetsNavn'], tml['Varenr'], tml['Tm_Stemple'], tml['Tm_Virke'])

def flate_data(tml):
	data = {
		k: tml[k] for k in (
			'Avsnitt',
			'Dato',
			'DatoTekst',
			'Element1',
			'EndretDato',
			'Jobbnr',
			'Notat',
			'Oppgavenr',
			'OpprettetDato',
			#'TimeregistreringID',
		)
	}
	data['Tm_Stemple'] = tml.HOURS_STEMPLE
	data['Tm_Virke'] = tml.HOURS_VIRKE
	data['id'] = tml.TimeregistreringID
	data.update({
		'AktivitetsNavn':       tml.AKTIVITET.AktivitetsNavn,
		'AktivitetsNr':         tml.AKTIVITET.AktivitetsNr,
		'AktivitetsJobbNr':     tml.AKTIVITET.JobbNr,
		'AktivitetsOppgaveNr':  tml.AKTIVITET.OppgaveNr,
		'AktivitetsId':         tml.AKTIVITET.id,
		'Varenr':               tml.AKTIVITET.Varenr
	})
	data.update({
		'Ansattnummer':         tml.ANSATT.Ansattnummer ,
		'AvdelingID':           tml.ANSATT.AvdelingID   ,
		'AnsattEpostAdresse':   tml.ANSATT.EpostAdresse ,
		'AnsattEtternavn':      tml.ANSATT.Etternavn    ,
		'AnsattFornavn':        tml.ANSATT.Fornavn      ,
		'AnsattIdentifikator':  tml.ANSATT.Identifikator,
		'AnsattRessursID':      tml.ANSATT.RessursID
	})
	return data

if __name__ == '__main__':
	hent_alle_forpulte_data()
