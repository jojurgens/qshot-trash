# ------------------------------------------------------------------------------
# set sys.path
import imp, os
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.qt import QtGui
from qshot.lib.qpath import Path
import qshot.sql.model as m
import qshot.entities.asset.page.scratch as scratch

def generate_missing_thumbnails(): # use in maya
	from qshot.lib.qpath import Path
	import qshot.sql.model as m
	pelle2 = m.Project.query().filter(m.Project.code=='pelle2').one()
	assets = m.Asset.query().filter(m.Asset.project==pelle2,
	                                m.Asset.path_ref!=None,
	                                m.Asset.path_thumbnail!=None).order_by(m.Asset.path_ref).all()
	ASSETS = {}
	for i, a in enumerate(assets):
		ASSETS[i] = (a.path_ref, Path(a.path_root).name)
	import pprint
	print pprint.pformat(ASSETS)



def add_thumbnails_asset(projectname, thumbdir):
	app = QtGui.QApplication([])
	pelle1 = m.Project.query().filter(m.Project.code==projectname).one()
	#table = {'Asset': m.Asset, 'Shot': m.Shot}[entity_type]

	assets = m.Asset.query().filter(m.Asset.project==pelle1).all()
	assets = dict((a.code, a) for a in assets)

	for f in Path(thumbdir).files():
		if '.jpg' in f.lower():
			name = f.stem
			if name in assets:
				#prinxt name, assets[name], f
				#scratch.save_thumbnail(None, 'Asset', assets[name].id, f, fit='square')
				pass
			else:
				print 'ORPHAN', name
#add_thumbnails_asset('kutoppen', r'S:\pipeline\qshot_storage\misc\kutoppen_assets')

def add_thumbnails_pelle1():
	from qshot.lib.qpath import Path
	import qshot.sql.model as m
	shots = m.Shot.query().filter(m.Shot.projectname=='pelle1').all()
	shots = dict((s.code, s) for s in shots)

	for f in Path(r'S:\pipeline\qshot_storage\misc\pelle1_thumbs2').files():
		if '.png' in f.lower():
			name = f.stem.replace('--1','').replace('__','_')
			if name in shots:
				print name, shots[name], f
				scratch.save_thumbnail(None, 'Shot', shots[name].id, f, fit='width')
			else:
				print 'ORPHAN', name
add_thumbnails_pelle1()


def add_thumbnails_solan():
	from qshot.lib.qpath import Path
	import qshot.gui.datatypes.thumbnail as thumbnail2
	import qshot.sql.model as m

	shots = m.Shot.query().filter(m.Shot.projectname=='solan').all()
	shots = dict((s.code, s) for s in shots)
	sourcedir = 'N:/solan/editorial/publish/thumbnails'

	for i, s in enumerate(shots.values()):
		sourcefile = sourcedir + '/%i/' + '%s_comp.jpg' % s.code
		sizes = []
		for siz in (64,128,240,320,512,720):
			if Path(sourcefile%siz).exists():
				sizes.append(siz)
		if not sizes:
			continue
		thumbdir, thumbfile, sizes = thumbnail2.thumbnail_path('Shot', id=s['id'], sizes=sizes)
		print '%i/%s'%(i,len(shots)), thumbdir, thumbfile, sizes
		for siz in sizes:
			Path(sourcefile%siz).copy(thumbdir+thumbfile%siz)
		s.path_thumbnail = ('%s%s|%s' %  (thumbdir, thumbfile, ','.join(map(str,sizes)))).replace('//','/')
	m.Shot.session.commit()
	m


def add_thumbnails_pelle2():
	from qshot.lib.qpath import Path
	import qshot.gui.datatypes.thumbnail as thumbnail2
	import qshot.sql.model as m

	shots = m.Shot.query().filter(m.Shot.projectname=='pelle2').all()
	shots = dict((s.code, s) for s in shots)
	sourcedir = 'N:/pelle2/edit/publish/thumbnails'

	for i, s in enumerate(shots.values()):
		print '\n%i/%i'%(i,len(shots)), s.code
		steps = []
		for step in ('block','light','comp'):
			sourcefile = sourcedir + '/%i/' + '%s_%s.jpg' % (s.code, step)
			sizes = []
			for siz in (64,128,240,320,512,720):
				if Path(sourcefile%siz).exists():
					sizes.append(siz)
			if not sizes:
				continue
			STEP = step
			if STEP=='block':
				STEP = 'anim'
			thumbdir, thumbfile, sizes = thumbnail2.thumbnail_path('Shot', id=s['id'], sizes=sizes)
			thumbfile = thumbfile.replace('thumbnail', '%s')

			#prinxt 'COPY', (sourcefile%siz), '>', thumbdir+thumbfile % (STEP, siz)

			for siz in sizes:
				if Path(thumbdir+thumbfile % (STEP, siz)).exists():
					steps.append(STEP)
					continue
				if not Path(sourcefile%siz).exists():
					print 'MISSING', sourcefile%siz
					continue
				steps.append(STEP)
				Path(sourcefile%siz).copy(thumbdir+thumbfile % (STEP, siz))

		size_str = ','.join(map(str,sizes))
		step_str = ','.join(steps)
		#prinxt ('%s%s|%s|%s' %  (thumbdir, thumbfile, size_str, step_str)).replace('//','/')

		#s.path_thumbnail = ('%s%s|%s|%s' %  (thumbdir, thumbfile, size_str, step_str)).replace('//','/')

	m.Shot.session.commit()
	# MISSING N:/pelle2/edit/publish/thumbnails/720/q109.0_s008.0_light.jpg
##		for f in files:
##			f.copy_to
##	for f in Path(r'N:\solan\editorial\publish\thumbnails').files():
##		if '.jpg' in f.lower():
##			name = f.stem.replace('_comp','')
##			if name in shots:
##				#prinxt name, assets[name], f
##				save_thumbnail(None, 'Shot', shots[name].id, f, fit='width')
##			else:
##				prinxt 'ORPHAN', name

PROJECTS = {
    'pelle': {'type':'Project','id':744},
    'kutoppen': {'type':'Project','id':742},
    'kurt': {'type':'Project','id':743},
}
def batch_update_pelle_description(projectname):
	from qshot.sql.helpers import execute
	sg = Shotgun()
	sg_shots = sg.find('Shot', [['project','is', PROJECTS[projectname]]],
	                   ['code','sg_custom_data', 'description'])
	sg_shots = dict((int(s['sg_custom_data']), s) for s in sg_shots)
	db_shots = execute(('SELECT itemId, itemParentName, itemName, comments '
	                    'FROM q_shots WHERE project="%s"'%projectname))
	UPDATES = []
	for s in db_shots:
		db_id = s['itemId']
		if s['comments'] and db_id in sg_shots:
			SG_NAME = sg_shots[db_id]['code']
			if projectname == 'pelle':
				DB_NAME = '%s_%s' % (s['itemParentName'],s['itemName'])
			else:
				DB_NAME = s['itemName']

			assert (SG_NAME == DB_NAME) \
			       or (SG_NAME == DB_NAME+' B') \
			       or (SG_NAME == DB_NAME+'x'),\
			       'MISMATCH: %s/%s' % (SG_NAME, DB_NAME)

			comments = s['comments']
			for x in ('vann'," venn", "spann", "annet", "sluttenn", "Vanne", 'begynn', 'synn', "brennt",
			          'inn', "unng", "grunn", u"grønn", "sekvensenn", "annen", "denne", "enn ",
			          "Denne", "bakgrunn", "kjenne", "kjenning", "brenner", "kunne", "unna",
			          "Synn", "gjennom", "brenne", "kunne", u"hørnn", "bunnen"):
				comments = comments.replace(x, x.replace("nn","****"))
			comments = comments.replace('.nn', '\n')
			if 'nn' in comments and '\n' not in comments:
				comments = comments.replace('nn', '\n')
				comments = comments.replace('****', 'nn')
				print comments


##				if s['comments'] == sg_shots[db_id]['description']:
##					continue


				UPDATES.append({'request_type':'update',
					            'entity_type':'Shot',
					            'entity_id':sg_shots[db_id]['id'],
					            'SG_NAME': sg_shots[db_id]['code'],
					            'DB_NAME': (s['itemParentName'],s['itemName']),
					            'DB_COMMENTS': s['comments'],
					            'SG_COMMENTS': sg_shots[db_id]['description'],
					            'data':{
					                'description': comments
					            }})
	sg.batch(UPDATES)


def batch_update_seq_description(projectname):
	from qshot.sql.helpers import execute
	sg = Shotgun()
	sg_ents = sg.find('Sequence', [['project','is', PROJECTS[projectname]]],
	                   ['code','sg_custom_data', 'description'])
	sg_ents = dict((s['code'], s) for s in sg_ents)
	db_ents = execute(('SELECT itemId, itemName, itemName, comments '
	                    'FROM q_seqs WHERE project="%s"'%projectname))
	UPDATES = []
	for s in db_ents:
		if not s['comments']:
			continue
		if not s['itemName']:
			print s
			continue
		SG_NAME = sg_ents[s['itemName']]['code']
		DB_NAME = s['itemName']

		assert (SG_NAME == DB_NAME) \
	           or (SG_NAME == DB_NAME+' B') \
	           or (SG_NAME == DB_NAME+'x'),\
	           'MISMATCH: %s/%s' % (SG_NAME, DB_NAME)
		descr = sg_ents[s['itemName']]['description']
		if descr:
			s['comments'] = descr + '\n\n' + s['comments']
		UPDATES.append({'request_type':'update',
	                    'entity_type':'Sequence',
	                    'entity_id':sg_ents[s['itemName']]['id'],
	                    'SG_NAME': sg_ents[s['itemName']]['code'],
	                    'DB_NAME': s['itemName'],
	                    'DB_COMMENTS': s['comments'],
	                    'SG_COMMENTS': sg_ents[s['itemName']]['description'],
	                    'data':{
	                        'description': s['comments']
		                }})
	sg.batch(UPDATES)


def update_kutoppen_framenums():
	from qshot.sql.helpers import execute
	sg = Shotgun()
	sg_shots = sg.find('Shot', [['project','is',KUTOPPEN]],
	                   ['code','sg_custom_data'])
	sg_shots = dict((int(s['sg_custom_data']), s) for s in sg_shots)
	db_shots = execute('SELECT itemId, itemParentName, itemName, animIn, animOut '+\
	                   'FROM q_shots WHERE project="kutoppen"')
	UPDATES = []
	for s in db_shots:
		db_id = s['itemId']
		if s['animIn'] and db_id in sg_shots:
			SG_NAME = sg_shots[db_id]['code']
			DB_NAME = s['itemName']
			if SG_NAME != DB_NAME:
				print 'MISMATCH', SG_NAME,  DB_NAME
			UPDATES.append({'request_type':'update',
			                'entity_type':'Sequence',
			                'entity_id':sg_shots[db_id]['id'],
			                'SG_NAME': sg_shots[db_id]['code'],
			                'DB_NAME': (s['itemParentName'],s['itemName']),
			                'data':{
			                    'sg_cut_in': s['animIn'],
			                    'sg_cut_out': s['animOut'],
			                    'sg_cut_duration': s['animOut']-s['animIn']+1,
			                }})
	sg.batch(UPDATES)
	sg
"""
#def find_assets_on_disk():
if __name__=='__main__':
	add_thumbnails_pelle2()
	batch_update_seq_description('pelle')
	batch_update_description('pelle')
	update_kutoppen_framenums()
	#generate_missing_thumbnails()
	app = QtGui.QApplication([])
	#add_thumbnails('kutoppen', r'S:\pipeline\qshot_storage\misc\kutoppen_assets')
	from qshot.sql.helpers import execute
	sg = Shotgun()
	sg_shots = sg.find('Shot', [['project','is',{'type':'Project','id':744}]], ['code','sg_custom_data'])
	sg_shots = dict((int(s['sg_custom_data']), s) for s in sg_shots)
	db_shots = execute('SELECT itemId, itemParentName, itemName, comments FROM q_shots WHERE project="pelle"')
	UPDATES = []
	for s in db_shots:
		db_id = s['itemId']
		if s['comments'] and db_id in sg_shots:
			SG_NAME = sg_shots[db_id]['code']
			DB_NAME = '%s_%s' % (s['itemParentName'],s['itemName'])
			assert SG_NAME == DB_NAME or SG_NAME == DB_NAME+' B'
			UPDATES.append({'request_type':'update',
			                'entity_type':'Shot',
			                'entity_id':sg_shots[db_id]['id'],
			                'SG_NAME': sg_shots[db_id]['code'],
			                'DB_NAME': (s['itemParentName'],s['itemName']),
			                'data':{
			                    'description': s['comments']
			                }})
	sg.batch(UPDATES)

	#pelle_shots =
	#shots = exe
##	pelle1 = m.Project.query().filter(m.Project.code=='pelle1').one()
##	assets = m.Asset.query().filter(m.Asset.project==pelle1).all()
##	assets = dict((a.code, a) for a in assets)
##
##	for f in Path(r'N:\pelle2\asset\thumbnails\pelle1_cropped').walk():
##		if '.png' in f:
##			name = f.stem.split('_preview')[0]
##			#prinxt name, f
##			if name in assets:
##				prinxt name, assets[name], f
##				save_thumbnail(None, 'Asset', assets[name].id, f, fit='square')
##
##			else:
##				prinxt 'ORPHAN', name

##	ASSETS = {}
##	from qshot.lib.qpath import Path
##	prinxt 'Type\tAsset Name\tPath ref\tPath Root'
##	for f in Path('N:/pelle2/asset').walk():
##		if 'assetdev' in f.lower():# and '.ma' in f:
##			continue
##		elif '.mb' in f:
##			if f.stem.endswith('_cache') or f.stem.endswith('_model') or 'animatic' in f.stem:
##				continue
##			x = f.parent.split('/')
##			prinxt '%s\t%s\t%s\t%s' % (x[-2], x[-1], f, f.parent)

##	ASSETS = {}
##	from qshot.lib.qpath import Path
##	prinxt 'Type\tSubType\tAsset Name\tPath ref\tPath Root'
##	for f in Path('N:/pelle2/asset').walk():
##		if 'assetdev' in f.lower():# and '.ma' in f:
##			continue
##		elif '.mb' in f:
##			if f.stem.endswith('_cache') or f.stem.endswith('_model') or 'animatic' in f.stem:
##				continue
##			x = f.parent.split('/')
##			prinxt '%s\t%s\t%s\t%s\t%s' % (x[-3], x[-2], x[-1], f, f.parent)

"""