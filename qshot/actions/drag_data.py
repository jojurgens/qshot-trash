from __future__ import print_function

import pprint
import qshot
from qshot import api, Path
import qshot.projectpaths.assetpath2 as ap2
from qshot import filesys
from qshot.config.tasks.step import get_steps_all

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

        DATA = {'entities': [{'code': u'boyGenericA',
                       'entity_type': 'Asset',
                       'files': {'model': {'dev': 'N:/heltsuper/feature/asset/Char/boyGenericA/model/dev/boyGenericA_model.ma',
                                           'pub': 'N:/heltsuper/feature/asset/Char/boyGenericA/model/boyGenericA_model.mb'},
                                 'rig': {'dev': 'N:/heltsuper/feature/asset/Char/boyGenericA/rig/dev/boyGenericA_rig.ma',
                                         'pub': 'N:/heltsuper/feature/asset/Char/boyGenericA/rig/boyGenericA_rig.mb'},
								...},
                       'id': 11060,
                       'subtype': u'Extra',
                       'type': u'Char'}],
         'entity_type': 'Asset',
         'ids': '11060',
         'names': u'boyGenericA',
         'project': {'code': u'heltsuper', 'entity_type': 'Project', 'id': 1007
                     'path_root': u'N:/heltsuper/feature',
                     'path_unc': u'//qfile02.qvisten.no/heltsuper/feature'},
         'qshot_dragndrop': True,
         'steps': [{'code': 'model',
                    'icon': 'C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/icons/qshot/step/model.png',
                    'name': 'Model'},
                   {'code': 'rig',
                    'icon': 'C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/icons/qshot/step/rig.png',
                    'name': 'Rig'},
					...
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
	steps =  get_steps_all()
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
					#paths.default_assetfiles([e], step)
			#entry['files'] = paths.get_default_paths([e], serializable=1)
		entity_data.append(entry)

	steplist = []
	for step in steps:#entity_data[0]['files'].keys():
		"""{'assfx': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/assfx/dev/backpackBukkene_assfx.ma',
           'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/assfx/backpackBukkene_assfx.mb'},
		   'cloth': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/cloth/dev/backpackBukkene_cloth.ma',
					 'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/cloth/backpackBukkene_cloth.mb'},
		   'design': {'dev': [], 'publish': {}},
		   'groom': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/groom/dev/backpackBukkene_groom.ma',
					 'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/groom/backpackBukkene_groom.mb'},
		   'look': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/look/dev/backpackBukkene_look.ma',
					'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/look/backpackBukkene_look.mb'},
		   'model': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/model/dev/backpackBukkene_model.ma',
					 'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/model/backpackBukkene_model.mb'},
		   'rig': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/rig/dev/backpackBukkene_rig.ma',
				   'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/rig/backpackBukkene_rig.mb'},
		   'setdress': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/setdress/dev/backpackBukkene_setdress.ma',
						'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/setdress/backpackBukkene_setdress.mb'},
		   'shapes': {'dev': 'N:/bukkene/feature/asset/Prop/backpackBukkene/shapes/dev/backpackBukkene_shapes.ma',
					  'pub': 'N:/bukkene/feature/asset/Prop/backpackBukkene/shapes/backpackBukkene_shapes.mb'}}"""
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
	#text = json.dumps(data, indent=4, sort_keys=True)
	dragnDropFile = Path().tempfile(prefix='qshotDragDrop-', suffix='.py')
	text = PYFILE_TEMPLATE.format(pprint.pformat(data))
	dragnDropFile.write(text)
	LOG.debug('Saved drag data to '+dragnDropFile)
	return str(dragnDropFile)

