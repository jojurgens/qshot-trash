""" ::

  >>> from qshot.projectpaths import ProjectPaths
  >>> from qshot.programs.maya.scene import MayaScene
  >>>
  >>> paths = ProjectPaths('knutsen')
  >>> animdir = paths.get('animdir', 'q030.0')
  >>> animdir
  Path(u'N:/knutsen/footage/q030.0/anim')
  >>>
  >>> scenefile = MayaScene('%s/%s.ma' % (animdir, 'q030.0_anim'))
  >>> scenefile
  N:/knutsen/footage/q030.0/anim/q030.0_anim.ma
  >>>
  >>> references = scenefile.getReferences() # reads the ascii file
  >>> references.keys()
  ['shark',
   'gris',
   'hvaltivoli_kjeften',
   'xylophone_stick1',
   'halspastil1',
   'spokelse',
   'playing_cards',
   'playing_cards1',
   'playing_cards2',
   'playing_cards3',
   'guitar',
   'skjelettet',
   'ludvigsen',
   'hvaltivoli_kjeften_neon',
   'halspastil',
   'xylophone_stick',
   'knutsen',
   'hval_tivoli',
   'amanda']
  >>>
  >>> references['amanda']
  {'depth': '1',
   'loaded': False,
   'namespace': 'amanda',
   'path': 'N:/knutsen//asset/char/amanda/amanda.mb',
   'referenceNode': 'amandaRN'}
"""
import os, time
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


def link_shots_scenes():
	from qshot.sql.model import Shot,Scene
	SHOTS = Shot.find(Shot.projectname=='knutsen')
	##                 , Shot.seqname=='q098.0')
	SCENES = Scene.find(Scene.projectname=='knutsen')
	SCENES = dict((c.code,c) for c in SCENES)
	for s in SHOTS:
		scene = SCENES.get(s.scenename)
		if not scene:
			print 'MISSING',s.code, s.scenename
		s.scene = scene
		#scenes = dict((scene.code,scene) for scene in s.sequence.scene
		#print s.scenename, s.scene
	Shot.commit()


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
	if assetname == 'gummi_gevar':
		assetname = 'gummi_gevaer'
	if assetname == 'Kjeftflyndre':
		assetname = 'kjeftflyndre'
	if assetname=='castle_lab_backdrop':
		assetname = 'lab_backdrop'
	if assetname=='spaceship':
		assetname = 'spaceship_ext'
	if filename == 'tree_pineA.mb':
		assetname = 'tree_pineA'
	if filename == 'tree_pineB.mb':
		assetname = 'tree_pineB'
	if filename == 'tree_pineC':
		assetname = 'tree_pineC'
	if filename == 'StoneSmallB.mb':
		assetname = 'StoneSmallB'

	if category == 'setdress':
		category = 'SetDress'
	else:
		category = category.capitalize()

	return assetname, category, path, filename

def set_seq_summary():
	from qshot.sql.model import Sequence
	SEQS = Sequence.find(Sequence.projectname=='knutsen', joinedload=['assets'])

	for q in SEQS:
		asset_char1 = [a.shortname for a in q.assets if a.type.lower()=='char' and a.shortname]
		asset_char2 = [a.code for a in q.assets if a.type.lower()=='char' and not a.shortname]
		asset_char = [' '.join(sorted(asset_char1)), ','.join(sorted(asset_char2))]
		asset_set = [a.code for a in q.assets if a.type.lower()=='set']
		print q.code
		q.location = ', '.join(asset_set)
		q.char_names = ' '.join(asset_char)
		print asset_char
		print asset_set
		print '\n'
	Sequence.commit()


if __name__=='__main__':
	tm = time.time()
	from qshot.projectpaths import ProjectPaths
	from qshot.programs.maya.scene import MayaScene
	seqs = Sequence.find(Sequence.projectname=='knutsen',
	                     #Sequence.code.in_(
	                     #    [u'q093.0']),
	                     joinedload=['shots','shots'])
	ASSETS = Asset.find(Asset.projectname=='knutsen')
	ASSETS = dict((a.code, a) for a in ASSETS)

	REPLACE = {
		'gummi_gevar': 'gummi_gevaer',
		'rat_cage': 'cage',
	    'toothbrush_model': 'toothbrush'
	}

	for seq in seqs:
		paths = ProjectPaths('knutsen')
		animdir = paths.get('animdir', seq.code)
		scenenames = sorted(set([s.scenename for s in seq.shots]))
		references = {}
		for scenename in scenenames: # scenename = scenenames[0]
			scenefile = MayaScene('%s/%s.ma' % (animdir, scenename))
			if not scenefile.exists():
				scenefile = MayaScene('%s/%s_anim.ma' % (animdir, scenename))
			if scenefile.exists():
				references.update(scenefile.getReferences())
			else:
				print 'MISSING', scenefile

		SEQ_ASSETS = []

		FOUND = []
		for refName, refData in references.items():
			#print refName
			if 'materialsRN' in refName\
			   or refName.endswith('_materials')\
			   or '/anim/cache' in refData['path']\
			   or refName == 'SUPER_DUPER_LOW_POLYRN1'\
			   or refName == 'SUPER_DUPER_LOW_POLY1':
				continue
			if '/' not in refData['path'] and '\\' not in refData['path'] and refData['path'].endswith('RN'):
				continue
			if refName == 'toothbrush_model':
				refData['path'] = 'N:/knutsen/asset/prop/toothbrush/toothbrush.mb'
			if 'sequence_elements' in refData['path']:
				print 'sequence_elements', refData['path']
				# N:/knutsen//footage/q017.5/sequence_elements/background_trees.mb
				refData
				continue

			try:
				assetname, category, path, filename = resolve_asset_from_path(refData['path'])
			except Exception as err:
				print
				print 'ERROR', ref
				print repr(err)
				print
				continue
			if assetname not in FOUND:
				if assetname in ASSETS:
					SEQ_ASSETS.append(ASSETS[assetname])
					FOUND.append(assetname)
				elif assetname in REPLACE:
					assetname = REPLACE[assetname]
					if assetname not in FOUND:
						SEQ_ASSETS.append(ASSETS[assetname])
						FOUND.append(assetname)
				else:
					print seq.code, '   ', refData['path']
					resolve_asset_from_path(refData['path'])
		SEQ_ASSETS = sorted(SEQ_ASSETS, key=lambda a: (a.type,a.code))
		#print '%s\n\t%s' % (seq.code, '\n\t'.join([a.code for a in SEQ_ASSETS]))
		seq.assets = SEQ_ASSETS
		#for s in seq.shots:
		#	s.assets = SEQ_ASSETS

	Sequence.commit()
	print 'Done',round(time.time()-tm, 3)
##
##
"""
ERRORS
q003.0     \\QFILE01\feature\knutsen\asset\set\side_track\model\dev\work_marius\side_track.ma
q106.0     N:/knutsen/asset/set/bergen_square_crashsite/model/dev/temp_konstantin/SUPER_DUPER_LOW_POLY.OBJ

resirkvesen_01/02
spaceship_ext, spaceship
N:/knutsen//asset/set/castle_lab_backdrop/castle_lab_backdrop.mb

N:\knutsen\footage\q058.0\anim\q058.5_anim.ma
dead, yes?


"""