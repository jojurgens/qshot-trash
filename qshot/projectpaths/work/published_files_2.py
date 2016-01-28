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
#os.environ['QSHOT_SQLITE'] = 'True'
from qshot.sql.model import PublishEvent, ProjectFile, SnapShot, Project, Asset
X = 'N:/odd/asset/char/odd/'

if os.getenv('QSHOT_SQLITE'):
	project = Project('odd')
	assets = {
		'odd': Asset('odd', project=project),
		'gunn':Asset('gunn',project=project)}
else:
	project = Project.find_one(Project.code=='odd')
	assets = dict((x.code,x) for x in project.assets if not x.retired)

def do_daddy(i, name, asset):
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
		published_files.append(ProjectFile(path,
		                                   name = path.split('/')[-1],
		                                   path_base = path.replace('N:/odd/',''),
		                                   category = 'release',
		                                   backup = backup,
		                                   #asset = asset,
		                                   publish_event = pub,
		                                   #parents=[workfile])
		                                   ))
	if i in (3,7):
		published_files.append(ProjectFile(X+'{name}/{name}.mb'.format(**baff),
	                                       category = 'public',
		                                   backup = backup,
		                                   #asset = asset,
	                                       publish_event = pub,
	                                       #parents=[workfile]
		                                   ))

	# pretend we do a save as
	baff['v'] = 'v00%i' % (i+2)
	new_workfile = ProjectFile(X+'{name}/dev/{name}_model_{v}.ma'.format(**baff),
		                       category='workfile',
		                       asset = asset)

	pub.add_to_session()
	result =  {'publish_event': pub,
	           'published_workfile': workfile,
	           'published_files':published_files,
	           'new_workfile': new_workfile}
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


##import qshot.gui.main
##qshot.gui.main.main()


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

