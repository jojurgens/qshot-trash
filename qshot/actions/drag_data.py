import pprint
import qshot
from qshot import api, Path
import qshot.projectpaths.assetpath2 as ap2
from qshot.config.tasks.step import get_steps_all


PYFILE_TEMPLATE = """
from qscripts.apps.maya import qload_commands
reload(qload_commands)

DATA = {}


def onMayaDroppedPythonFile(objectUnderMouse):
    print("onMayaDroppedPythonFile('%s')" % objectUnderMouse)
    qload_commands.handleDrop(DATA, objectUnderMouse)
"""

def getMayaDragData(entities):
	# I could be wrong, but it seems that Maya has no way of accessing
	# custom data. For example, MExternalDropCallback.formats() shows
	# ['qgrid_dragdrop/qshot_version', 'qgrid_dragdrop/dragSource'...]
	# but there seems to be no way to access this. So we have to set the
	# text value to json list of dragged entities
	# https://help.autodesk.com/view/MAYAUL/2022/ENU/?guid=Maya_SDK_cpp_ref_class_m_external_drop_data_html
	entity_data = []
	for e in entities:
		if e['entity_type']=='Asset':
			entry = qshot._entity_hash(e, include_projectname=False,
									   extra_columns = ['type', 'subtype'])
			entry['files'] = ap2.default_files_so_fucking_deprecated(e, serializable=1)
		entity_data.append(entry)

	steps =  get_steps_all()
	steplist = []
	for step in entity_data[0]['files'].keys():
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
	return str(dragnDropFile)

