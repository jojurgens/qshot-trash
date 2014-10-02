from qshot.sql.model import Shot, Asset
import time

def add_puppet_assets(projectname):
	SHOTS = Shot.find(Shot.projectname==projectname,
	                  joinedload=['assets'])
	ASSETS = Asset.find(Asset.projectname==projectname)


	ASSETS = dict((a.code.lower(), a) for a in ASSETS)
	ASSETS['shop lady']   = ASSETS['coffeseller/shop lady']
	ASSETS['slappen']     = ASSETS['olram slaapen']
	ASSETS['plosen']      = ASSETS['frimand plosen']
	ASSETS['postman']     = ASSETS['postmann']
	ASSETS['extra man']   = ASSETS['felleskjop mann']
	ASSETS['extra man 1'] = ASSETS['felleskjop mann']
	ASSETS['extra man 2'] = ASSETS['junkie']
	ASSETS['felleskjop man'] = ASSETS['felleskjop mann']
	ASSETS['reodor']      = ASSETS['reodor felgen']
	ASSETS['post man']    = ASSETS['postmann']
	ASSETS['melvin']      = ASSETS['melvind snerken']
	ASSETS[u'crowd6 Synnøve'] = ASSETS['crowd6 synnove']

	PIPS = []
	CHANGED = []
	NEW = []
	for s in SHOTS:
		shot_assets = []
		if s.sm_puppet:
			if not s.sm_puppet_count:
				s.sm_puppet_count
			pupp1 = s.sm_puppet.split('\n')
			pupp2 = [p.split(' - ')[0]\
				                .split(' no ')[0]\
				                .split(' on ')[0]\
				                .split('?')[0]\
				                .split(' (')[0]\
				                .split(' not')[0]\
				                .split(' scarf')[0]\
				                .split('backpack')[0]\
				                .split('bouncingboots')[0]\
				                .split('cheeseharness')[0]\
				                .split(' skates')[0]\
				                .strip() for p in pupp1 if p]
			for p in sorted(pupp2):
				if 'crowd6' in p.lower():
					p = 'crowd6 synnove'
				if p.lower() not in ASSETS:
					print 'missing:', s.code, p
				else:
					asset = ASSETS[p.lower()]
					shot_assets.append(asset)
##					if asset not in s.assets:
##						s.assets.append(asset)

		shot_assets = sorted(shot_assets, key=lambda s: (s.type, s.code))

		loc_assets = [a.code for a in s.assets if a.type=='Set']
		if loc_assets:
			loc_assets

		if sorted([a.code for a in s.assets if a.type=='Char'])\
		   == sorted([a.code for a in shot_assets]):
			#print 'same', s.code, sorted([a.code for a in s.assets])
			pass
		else:
			if s.assets:
				print 'new', s.code, '\n', sorted([a.code for a in s.assets]) , '\n',  sorted([a.code for a in shot_assets])
				CHANGED.append(s.code)
			else:
				print 'new', s.code, sorted([a.code for a in s.assets if a.type=='Char']) , '///', sorted([a.code for a in shot_assets])
				NEW.append(s.code)
			'new'

		s.assets = shot_assets

	Shot.commit()

def add_location_assets(projectname):
	SHOTS = Shot.find(Shot.projectname==projectname,
	                  #Shot.seqname=='q002.0',
	                  joinedload=['assets'])
	ASSETS = Asset.find(Asset.projectname==projectname, Asset.type=='set')


	ASSETS = dict((a.code.lower(), a) for a in ASSETS)

	PIPS = []
	CHANGED = []
	NEW = []
	for s in SHOTS:
		shot_assets = []
		if s.location:
			#print s.location.lower().strip()
			location = ASSETS[s.location.strip().lower()]
			shot_assets = [a.code.lower() for a in s.assets]
			if location.code.lower() not in shot_assets:
				print s.code, '>', location.code
				s.assets.append(location)

	Shot.commit()

def times_locations():
	from qshot.sql.model import Shot, Sequence

	db_shots = Shot.find(Shot.projectname=='solan2',
		                 joinedload=['sequence'])
	shots = {}
	for s in db_shots:
		shots.setdefault(s.seqname, [])
		shots[s.seqname].append(s)

	for seq, seqShots in shots.items():
		locs = [s.location.replace('.','') for s in seqShots if s.location]
		if locs:
			locs = sorted(set(locs))
			seq = seqShots[0].sequence
			seq.location = ', '.join(locs)
			print seq.code, seq.location

		times = [s.time_of_day for s in seqShots if s.time_of_day]
		if times:
			times = sorted(set(times))
			seq = seqShots[0].sequence
			seq.time_of_day = ', '.join(times)
			print seq.code, seq.time_of_day
	Shot.commit()
times_locations()

def sequence_puppetnames(projectname):
	from qshot.lib.dicts import odict
	ASS_SHORTNAMES = odict()
	ASS_SHORTNAMES[4632] = [0, 'So',  'circle',     'orange']
	ASS_SHORTNAMES[4626] = [1, 'Lu',  'circle',     '#0F3']
	ASS_SHORTNAMES[4629] = [2, 'Re',  'circle',     '#3CF']
	ASS_SHORTNAMES[4628] = [3, 'Plo', 'halfCircle', '#B0BEF7']
	ASS_SHORTNAMES[4631] = [4, 'Mel', 'halfCircle', '#9FC']
	ASS_SHORTNAMES[4819] = [5, 'Rob',  'halfCircle', '#F99']
	ASS_SHORTNAMES[4625] = [6, 'Kle', 'square',     '#D2BCFC']
	ASS_SHORTNAMES[4630] = [7, 'Olr', 'square',     'pink']
	ASS_SHORTNAMES[4624] = [8, 'Em',  'square',     '#F9F']

	def sort_puppets(assets):
		if not sort_puppets:
			return
		entries = []
		for ass in assets:
			if ass['id'] in ASS_SHORTNAMES:
				(weight, shortname, shape, color) = ASS_SHORTNAMES[ass['id']]
				entries.append((weight, ass['shortname'].split(' ')[0]))
			elif 'crowd' in ass['code']:
				entries.append((666,  ass['shortname'].split(' ')[0]))
			else:
				entries.append((555, ass['shortname'].split(' ')[0]))
		entries = [e[1] for e in sorted(entries)]
		return ' '.join(entries)



	db_shots = Shot.find(Shot.projectname==projectname,
		                 joinedload=['sequence','assets'])
	shots = {}
	for s in db_shots:
		shots.setdefault(s.seqname, [])
		shots[s.seqname].append(s)

	for seq, seqShots in shots.items():
		if not shots:
			continue
		seq = seqShots[0].sequence
		assets = []
		for s in seqShots:
			if s.assets:
				assets.extend(s.assets)
		if assets:
			assets = list(set(assets))
			seq.char_names = sort_puppets(assets)
			print seq.code, seq.char_names

	Shot.commit()

if __name__=='__main__':
	#'solan2_animatic35'
	#add_puppet_assets('solan2')
	add_location_assets('solan2')
	sequence_puppetnames('solan2')



##		print s.code
##		try:
##			print s.sm_puppet
##		except:
##			print 'UNICODE'
##		print '-'*80