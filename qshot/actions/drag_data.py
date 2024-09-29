from __future__ import print_function

import pprint
import qshot
from qshot import api, Path
from qshot import filesys
from qshot.config.tasks.step import get_steps, get_steps_all

from qshot import loggers
LOG = loggers.getLogger(__name__)

PYFILE_TEMPLATE = """
DATA = {}


def onMayaDroppedPythonFile(objectUnderMouse):
    from qscripts.apps.maya import qload_commands
    reload(qload_commands)
    print("onMayaDroppedPythonFile('%s')" % objectUnderMouse)
    qload_commands.handleDrop(DATA, objectUnderMouse)
"""




def getMayaDragData(entities):
	"""
	Builds a Python file with data that can be drag and dropped into Maya.

	The file contains the relevant entity data and paths to dev and published
	versions of all standard Maya files. This file is eval'ed when the user
	drops it on Maya's viewport. It calls this function with the Qshot data,
	and the name of the object under the mouse cursor - if any.

	The Python file that is dropped into maya looks someting like this (abbreviated)... ::


        from qscripts.apps.maya import qload_commands

        DATA = {
            'entities': [
                {
                    'code': 'baker',
                    'entity_type': 'Asset',
                    'files': {
                        'model': {
                            'dev': 'N:/kardemommeby/feature/asset/char/baker/model/dev/baker_model.ma',
                            'pub': 'N:/kardemommeby/feature/asset/char/baker/model/baker_model.mb'
                        },
                        'rig': {
                            'dev': 'N:/kardemommeby/feature/asset/char/baker/rig/dev/baker_rig.ma',
                            'pub': 'N:/kardemommeby/feature/asset/char/baker/rig/baker_rig.mb'
                        }
                        # ...
                    },
                    'id': 9868,
                    'subtype': '',
                    'type': 'Char',
                }
            ],
            'entity_type': 'Asset',
            'ids': '9868',
            'names': 'baker',
            'project': {
                'code': 'kardemommeby',
                'entity_type': 'Project',
                'fps': 24,
                'id': 1008,
                'name': 'Kardemommeby',
                'path_root': 'N:/kardemommeby/feature',
                'path_unc': '//storage01.qvisten.no/feature/kardemommeby/feature',
            },
            'qshot_dragndrop': True,
            'steps': [{
                    'code': 'design',
                    'icon': 'c:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot-beta/resources/icons/qshot/step/design.png',
                    'name': 'Design',
                }, {
                    'code': 'model',
                    'icon': 'c:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot-beta/resources/icons/qshot/step/model.png',
                    'name': 'Model',
                }
                # ...
            ],
        }

        def onMayaDroppedPythonFile(objectUnderMouse):
            qload_commands.handleDrop(DATA, objectUnderMouse)


	"""
	# I tried to do this by hooking into ``OpenMayaUI.MExternalDropCallback``,
	# but that doesn't work well enough. It cannot get hold of custom MimeData,
	# and when dragging text, the callback only gets called the moment the
	# mouse cursor enters the viewPort, whereas we want the drop callback to
	# be executed when the user releases the mouse button.
	LOG.info('Create drop data for %s' % ', '.join([e['code'] for e in entities]))
	entity_data = []
	steps =  {st.code: st for st in get_steps('Asset', entities[0]['project']['code'])}
	for e in entities:
		if e['entity_type']=='Asset':
			entry = qshot._entity_hash(e, include_projectname=False,
									   extra_columns = ['type', 'subtype'])
			import qload.paths as paths
			from qshot.filesys import paths
			entry['files'] = {}
			for step in steps:
				if step!='design':
					entry['files'][str(step)] = {
						'dev': paths.path_from_entity(e, step, default_devfile=True).str,
						'pub': paths.path_from_entity(e, step, default_pubfile=True).str,
					}
		entity_data.append(entry)

	steplist = []
	for step in steps:
		entry = steps.get(step)
		if entry:
			steplist.append((entry.weight, step, entry.name, str(entry.icon)))
		else:
			steplist.append((666, step, step.capitalize(), ''))
	steps = [{'code': x[1], 'name': x[2], 'icon': x[3]} for x in sorted(steplist)]

	data = {
		'qshot_dragndrop': True,
		'entity_type': 'Asset',
		'project': qshot._entity_hash(entities[0]['project'],
									  extra_columns = ['path_root', 'path_unc', 'fps'],
									  include_projectname=False),
		'names': (', '.join([x['code'] for x in entities])),
		'entities': entity_data,
		'steps': steps,
		'ids': (', '.join([str(x['id']) for x in entities]))
		}
	dragnDropFile = Path().tempfile(prefix='qshotDragDrop-', suffix='.py')
	text = PYFILE_TEMPLATE.format(pprint.pformat(data))
	dragnDropFile.write(text)
	LOG.debug('Saved drag data to '+dragnDropFile)
	return str(dragnDropFile)


