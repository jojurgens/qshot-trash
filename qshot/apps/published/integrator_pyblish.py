##import os
##import shutil
##import socket
##import pymel.all as p
##
##import qshot
##import qscripts
##import qpublish
##import pyblish
##import pyblish.api
##import qshot.api
###import qshot.projectpaths.work.published_files_3 as qspub
###reload(qspub)
import qshot.api as api
from qshot import Path
from qshot.apps.published.context import Context
import qshot.projectpaths.resolve_path as respath

##METADATA = {
##    'qshot_version':     qshot.__detailed_version__,
##    'qshot_path':        qshot.__path__[0],
##    'qpublish_version':  qpublish.__version__,
##    'qpublish_path':     qpublish.__path__,
##    'pyblish_version':   pyblish.__version__,
##    'pyblish_path':      pyblish.__path__,
##    'qscripts_version':  qscripts.__version__,
##    'qscripts_path':     qscripts.__path__,
##    'hostname':          socket.gethostname(),
##    'user':              os.getenv('USER', os.getenv('USERNAME')),
##    'maya':              p.about(installedVersion=1).replace('Autodesk Maya ',''),
##
##}

"""
(entity_type = context.entity_type,
	                                      project = context.project,
	                                      entity = context.entity,
	                                      category = 'workfile',
	                                      step = context.step,
	                                      workfile = filepath)
"""


def _process(self, context, instance):
	workfile  = context.data("current_file")
	assert workfile == p.sceneName()
	project   = respath.resolve_path('Project', p.sceneName())
	assetname = respath.resolve_path('Asset', p.sceneName())
	published_file = instance.data['publish_files']['official_model']
	entity = api.resolve('Asset', assetname, project)
	
	# cheap step hack
	step = Path(workfile).up(2).name

	entity_context = Context(entity, entity.project, step=step)

	


	# cheap hack to figure out step
	

	# Published files, thumbnail etc are passed from Pyblish
	# eg: {'cache_info': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/bag/.config/pub_model.py',
	#	   'official_abc': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/bag/model\\bag_model.abc',
	#	   'official_model': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/bag/model\\bag_model.mb',
	#	    'screen_grab': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/bag/output/model\\bag_model_v008.jpg'}
	publish_data = instance.data.get('publish_files').copy()

	
	"""

	for k in ('screen_grab', 'screen_grab'):

		METADATA['screengrab'] = publish_data.pop('screen_grab')
	if 'screen_grab' in publish_data:
		METADATA['cache_info'] = publish_data.pop('cache_info')
	"""
	METADATA['screengrab'] = publish_data.pop('screen_grab')
	METADATA['cache_info']  = publish_data.pop('cache_info')

	ARGS = {'entity_type': 'Asset',
            'entity':      assetname,
            'step':        instance.data("family"),
	        'project':     os.getenv('PROJECT_CODE'),
            'data':        METADATA}

	workfile  = qspub.register_workfile(category = 'workfile',
                                        workfile = p.sceneName(),
                                        **ARGS)

	files = {'release': [],
             'public': []}

	for category, path in publish_data.items():
		if 'official' in category:
			if 'dev' in path:
				category = 'release'
			else:
				category = 'public'

		child = qspub.register_workfile(category = category,
	                                    workfile = path,
	                                    parent_file = workfile,
	                                    **ARGS)
		files[category].append(child)

	publish_event = qspub.register_publish(workfile      = workfile,
                                           release_files = files['release'],
                                           public_files  = files['public'],
                                           message       = context.data("user_comment"),
                                           **ARGS)
	print "name", instance.data("name") # knutsen_model
	print "family", instance.data("family") # model