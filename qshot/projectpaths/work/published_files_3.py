CHILDREN = ['N:/Odd/asset/char/odd/model/odd_model.abc',
            'N:/Odd/asset/char/odd/model/odd_model.fbx',
            'N:/Odd/asset/char/odd/model/odd_model.mb',
            'N:/Odd/asset/char/odd/model/odd_model.mtl',
            'N:/Odd/asset/char/odd/model/odd_model.obj',
            'N:/Odd/asset/char/odd/model/Odd_newUVs_allsubtools_assembled.ZTL'],

PREVIEWS = ['N:/Odd/asset/char/odd/model/dev/capture/odd_sculpt_002.mpg',
            'N:/Odd/asset/char/odd/model/dev/capture/odd_turntable_001.mpg',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/3dmodel_Odd_wip_006.jpg',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/3dmodel_Odd_wip_007.jpg',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/Odd_3D.JPG',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialANimation_test2.mov']

EXPORT = ['N:/Odd/asset/char/odd/model/dev/work_Christer/odd_allmodels_01.FBX',
          'N:/Odd/asset/char/odd/model/dev/work_Christer/odd_allmodels_01.obj',
          'N:/Odd/asset/char/odd/model/dev/odd_model.mtl',
          'N:/Odd/asset/char/odd/model/dev/odd_model.obj',
          'N:/Odd/asset/char/odd/model/dev/odd_model.fbx',
          'N:/Odd/asset/char/odd/model/dev/work_nicolas/ref.obj']

SNAPSHOT = ['N:/Odd/asset/char/odd/model/dev/odd_model-78.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_model-81.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_model-89.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_model_nicolas.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_sculpt_026_deletingOldHeads.ZTL',
            'N:/Odd/asset/char/odd/model/dev/odd_sculpt_0453.ZTL',
            'N:/Odd/asset/char/odd/model/dev/odd_sculpt_0454.ZTL',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/odd_displacement_maps.rar',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/zsculpt_Odd_16.ZTL',
            'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V11.ma',
            'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V12.ma',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/Odd_Facial_Nicolas_V09_movement_test.ma'
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/Odd_body_test.ma',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test.ma',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test.mb',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test2.ma',]


import os
import datetime as dt
os.environ['QSHOT_SQLITE'] = 'True'
from qshot.sql.model import PublishEvent, ProjectFile, SnapShot, Project, Asset
X = 'N:/odd/asset'
from qshot import Path

if os.getenv('QSHOT_SQLITE'):
	project = Project('odd')
	assets = {
		'odd': Asset('odd', project=project),
		'gunn':Asset('gunn',project=project)}
else:
	project = Project.find_one(Project.code=='odd')
	assets = dict((x.code,x) for x in project.assets if not x.retired)

def _update_filedata(projectfile):
	with Path(projectfile.code) as f:
		if f.exists():
			size = f.size_bytes()
			projectfile.file_exists     = True
			projectfile.file_created    = f.created().datetime
			projectfile.file_modified   = f.modified().datetime
			projectfile.file_last_seen  = dt.datetime.now()
			projectfile.file_size_bytes = size
			projectfile.file_size_mb    = size / 1024
		else:
			projectfile.file_exists = False


def register_workfile(entity_type, project, parent_entity, category, step, workfile, parent_file=None):
	if isinstance(workfile, ProjectFile):
		path = Path(workfile.code)
	else:
		path = Path(workfile)

		# search for existing record
		workfile = ProjectFile.find(ProjectFile.code==path, precommit=False)
		if workfile:
			workfile = workfile[0]
		else:
			workfile = ProjectFile(path, project = project,
				                   name = path.split('/')[-1],
				                   category = category,
			                       step = step,
				                   path_base = path.replace('N:/odd/',''))
			workfile.add_to_session()
			if entity_type == 'Asset':
				workfile.asset = parent_entity
			if entity_type == 'Shot':
				workfile.shots = parent_entity
	if parent_file:
		workfile.parents.append(parent_file)
	_update_filedata(workfile)
	return workfile

##workfile_template = 'N:/odd/asset/{type}/{name}/dev/{name}_model_01_v{v:>03d}.ma'
##for type, name, step, version, publish, save_public,  in [
##    ('char', 'odd', 'model', 1, False, False),
##    ('char', 'odd', 'model', 2, True, False),
##    ('char', 'odd', 'model', 3, True, False),
##    ('char', 'odd', 'model', 4, True, False),
##    ('char', 'odd', 'model', 5, True, True)]:
##	path = workfile_template.format(type=type, name=name, step=step, v=version)
##	print path
w1      = register_workfile('Asset', project, assets['odd'], 'workfile', 'rig', 'N:/odd/asset/char/odd/dev/odd_rig_01-v001.ma')
w2      = register_workfile('Asset', project, assets['odd'], 'workfile', 'rig', 'N:/odd/asset/char/odd/dev/odd_rig_01-v002.ma')
w3      = register_workfile('Asset', project, assets['odd'], 'workfile', 'rig', 'N:/odd/asset/char/odd/dev/odd_rig_01-v003.ma')
w3_rel1 = register_workfile('Asset', project, assets['odd'], 'release',  'rig', 'N:/odd/asset/char/odd/odd_rig_01-v003.mb',  w3)
w3_rel2 = register_workfile('Asset', project, assets['odd'], 'release',  'rig', 'N:/odd/asset/char/odd/odd_rig_01-v003.abc', w3)
w3_rel3 = register_workfile('Asset', project, assets['odd'], 'public',   'rig', 'N:/odd/asset/char/odd/odd_01.mb', w3)
w4      = register_workfile('Asset', project, assets['odd'], 'workfile', 'rig', 'N:/odd/asset/char/odd/dev/odd_rig_01-v004.ma')
w4_rel1 = register_workfile('Asset', project, assets['odd'], 'release',  'rig', 'N:/odd/asset/char/odd/odd_rig_01-v004.mb',  w4)
w4_rel2 = register_workfile('Asset', project, assets['odd'], 'release',  'rig', 'N:/odd/asset/char/odd/odd_rig_01-v004.abc', w4)
w4_rel3 = register_workfile('Asset', project, assets['odd'], 'public',   'rig', 'N:/odd/asset/char/odd/odd_01.mb', w4)

def do_daddy(i, name, asset):

	path = X+'{name}/dev/{name}_model_{v}.ma'.format(**baff)
	baff = {'name': name,
            'v': '00%i' % (i+1),
            'now': dt.datetime.now().strftime('%Y-%m-%d_%H.%M')+'.0%i'%i}

	pub = PublishEvent(name+'_model_pub%03d' % (i+1),
	                   step = 'model',
	                   link_type = 'Asset',
	                   link_code = asset.code,
	                   asset = asset)

	# search for existing record
	workfile = ProjectFile.find(
	    ProjectFile.code==X+'{name}/dev/{name}_model_{v}.ma'.format(**baff))

	if workfile:
		workfile = workfile[0]
	else:
		path = X+'{name}/dev/{name}_model_{v}.ma'.format(**baff)
		workfile = ProjectFile(path,
		                       name = path.split('/')[-1],
		                       category='workfile',
		                       path_base = path.replace('N:/odd/',''),
		                       #asset = asset,
		                       publish_event = pub)
		workfile.add_to_session()
	workfile.publish_event = pub
	workfile.published = False

	published_files = []
	for path in (X+'{name}/model/{name}_model.mb'.format(**baff),
                 X+'{name}/model/{name}_model.abc'.format(**baff),
                 X+'{name}/model/{name}_model.yaml'.format(**baff)):
		backup = X+'{name}/model/publish_backup/{name}_model_{v}.zip'.format(**baff)
		prf = ProjectFile(path,
		                  name = path.split('/')[-1],
		                  path_base = path.replace('N:/odd/',''),
		                  category = 'release',
		                  backup = backup,
		                  asset = asset,
		                  publish_event = pub,
		                  parents=[workfile])
		published_files.append(prf)

	if i in (3,7):
		prf = ProjectFile(X+'{name}/{name}.mb'.format(**baff),
	                                       category = 'public',
		                                   backup = backup,
		                                   asset = asset,
	                                       publish_event = pub,
	                                       parents = [workfile])
		published_files.append(prf)

	# pretend we do a save as
	baff['v'] = 'v00%i' % (i+2)
	new_workfile = ProjectFile(X+'{name}/dev/{name}_model_{v}.ma'.format(**baff),
		                       category='workfile',
		                       asset = asset)

	pub.add_to_session()
	result =  {'publish_event':      pub,
	           'published_workfile': workfile,
	           'published_files':    published_files,
	           'new_workfile':       new_workfile}
	print result
	return result

from random import randint
PUBLISHES = []
for name, asset in assets.items():
	#count = 10 if name=='odd' else 6
	if asset.type=='set':
		count = randint(10,50)
	elif asset.type=='char':
		count = randint(23,112)
	else:
		count = randint(1,5)
	for i in range(count):
		PUBLISHES.append(do_daddy(i, name, asset))
PublishEvent.commit()


import qshot.gui.main
qshot.gui.main.main()


##pub = PublishEvent('odd_model_pub01')
##X = 'N:/odd/asset/char/odd/'
##
##workfile = ProjectFile(X+'odd/dev/odd_model.ma',
##                         category='workfile')
##workfile.publish_events.append(pub)
##
##snapshot = SnapShot(X+'odd/dev/odd_model.ma',
##                    projectfile = workfile,
##                    publishevent = pub)
##
##
##backup = X+'odd/model/publish_backup/odd_model_2016-01-27_14.33.21.zip'
##release1 = ProjectFile(X+'odd/model/odd_model.mb',   category='release', publish_event=pub, backup=backup, parents=[workfile])
##release2 = ProjectFile(X+'odd/model/odd_model.abc',  category='release', publish_event=pub, backup=backup, parents=[workfile])
##release3 = ProjectFile(X+'odd/model/odd_model.yaml', category='release', publish_event=pub, backup=backup, parents=[workfile])
##public   = ProjectFile(X+'odd.mb',                   category='public',  publish_event=pub, backup=backup, parents=[workfile])


pub.add_to_session()
pub.commit()
pub


workfile

