import os
from qshot import Path
from qshot.sql.model import Sequence, Asset, Shot
##import qshot.sql.events
##qshot.sql.events.NO_EVENTS = True


##shots = Shot.find(Shot.projectname=='solan2_animatic35',
##                  joinedload=['assets'])
##for s in shots:
##	s.assets = []
##Shot.commit()
##print 823783287

def resolve_asset_from_path(path):
	#from qshot import Path
	if os.path.isfile(path):
		path, filename = os.path.split(path)
	else:
		filename = ''
	path = path.replace('\\','/')
	assert 'asset' in path.lower()
	base = path.split('/asset/')[1]
	category = base.split('/')[0]
	assetname = path.split('/')[-1]

	if category == 'setdress':
		category = 'SetDress'
	else:
		category = category.capitalize()

	return assetname, category, path, filename
"""
gummi_gevar gummi_gevaer
rat_cage.mb cage
"""


"""
DAMNI DELETE q044.0_s014.0   q044.0_s015.0


q002.5_s027.0 - Sequencer end   changed from 1689 to 1688

Kan du dobbeltsjekke dette
"""
if __name__=='__main__':
	seqs = Sequence.find(Sequence.projectname=='knutsen', joinedload=['shots'])
	assets = Asset.find(Asset.projectname=='knutsen')
	assets = dict((a.code, a) for a in assets)

	REPLACE = {
		'gummi_gevar': 'gummi_gevaer',
		'rat_cage': 'cage',
	}

	for seq in seqs:
		SEQ_ASSETS = []
		configdir = Path('n:/knutsen/footage/%s/.config' % seq.code)
		if configdir.exists():
			configs = configdir.files('references*.txt')
			if configs:
				references = configs[-1].read()
				references = [r.split('{')[0] for r in references.split('\n') if r]
				for ref in references:
					try:
						assetname, category, path, filename = resolve_asset_from_path(ref)
					except Exception as err:
						print
						print 'ERROR', ref
						print repr(err)
						print
						continue
					if assetname in assets:
						SEQ_ASSETS.append(assets[assetname])
					elif assetname in REPLACE:
						SEQ_ASSETS.append(assets[REPLACE[assetname]])
					else:
						print seq.code, '   ', ref
		SEQ_ASSETS = sorted(SEQ_ASSETS, key=lambda a: (a.type,a.code))
		seq.assets = SEQ_ASSETS
		#for s in seq.shots:
		#	s.assets = SEQ_ASSETS

	Sequence.commit()
##
##
