"""
Misc commands called from gui. Unlike actions; these are not dependent on the gui

This kind'a overlaps with qshot.actions - really not certain how to (and if)
separate actions that rely on the gui, straightforward commands and more comple  stuff.
I any case, there *may* be Frode/Ray scrips that still use this, so leave it as is.

Maybe the logic should be that commands are straightforward functions that
do just one thing, whereas actions are more complex, do more and support
threading, gui callbacks and so on.
"""
import subprocess
import qshot
from qshot import constants as c
from qshot import Path
import qshot.projectpaths.projectpaths as prp

##def resolve_args(entity_type, *args):
##	if len(args)==1:
##		if isinstance(args, (int,long)):
##			from qshot.api import find
##			entity
##		projectname = args[0]['projectname']
##		seqname = args[0]['seqname']
##		shotname = args[0]['code']


def get_shotdir(*args, **swallow):
	"""
	You can call the function in several ways: ::

	  # projectname and shotname
	  get_shotdir('bunny', 'seq1_shot1')
	  get_shotdir('bunny', 'seq1', 'seq1_shot1')

	  # Qshot entity dict or database row data
	  get_shotdir({'code': 'seq1_shot1',
	               'projectname': 'bunny' ...}))

	  # Qshot entity
	  get_shotdir(<ShotEntity>)

	  # SqlAlchemy object
	  get_shotdir(<Shot>)

	Note that if you do not specify sequence name, it must be possible to
	extract the sequence name from the shotname through splitting by underscores
	and using the first chunk. So *seq01_shot01* will work, while *seq_01_shot_02*
	won't.

	If ``db`` is True, the shot data will be fetched from the database.
	If a custom shot folder is defined there, this will be returned instead of
	the default folder. If a custom shot has been defined, *but* ``db` is False,
	``get_shotdir`` will simply return the default folder, even though this is wrong.
	"""

	# a bunch of argument magic
	projectname, seqname, shotname = '','',''
##	if db not in (None,False,True,1,0):
##		args = [db] + list(args)
##		db = None
	if len(args)==1:
		projectname = args[0]['projectname']
		seqname = args[0]['seqname']
		shotname = args[0]['code']

	elif isinstance(args[0], basestring):
		projectname = args[0]
		if len(args)==3 and isinstance(args[1], basestring) and isinstance(args[2], basestring):
			seqname, shotname = args[1:]
		elif len(args)==2 and isinstance(args[1], basestring):
			shotname = args[1]
			seqname = shotname.split('_')[0]

	import time
	tm = time.time()
	projectpaths = prp.ProjectPaths(projectname, seqname, shotname)
	#print 'projectpaths',round(time.time()-tm, 3)
	return projectpaths.get('shotdir')


if __name__=='__main__':
	def _test_get_shotdir(*args):
		result = get_shotdir(*args)
		assert result == 'N:/Odd/footage/q002.0/shots/q002.0_s001.0'
	_test_get_shotdir('odd', 'q002.0_s001.0')
	_test_get_shotdir('odd', 'q002.0', 'q002.0_s001.0')
	_test_get_shotdir('odd', 'q002.0', 'q002.0_s001.0')


def get_versiondir(version, *x, **xx):
	return Path(version['path_root'], version['path_base']).parent

	#s3 = get_shotdir('knutsen', 'q002.0_s001.0', projectpaths=pp)
	#s4 = get_shotdir('knutsen', 'q002.0', 'q002.0_s001.0', projectpaths=pp)



def get_asset_thumbnail(projectname, assetname, errors='warn'):
	"""
	Returns the path to an asset's Qshot thumbnail.::

	  >>> get_asset_thumbnail('knutsen', 'amanda')
	  'S:/pipeline/qshot_storage2/thumbnails/knutsen/Asset/4217/thumbnail_320.png'
	"""
	from qshot.sql.model import Asset

	asset = Asset.find_by(projectname=projectname,
	                      code=assetname)
	if not asset:
		error = 'Found no matching asset (%s/%s)' % (projectname, assetname)
		if errors == 'strict':
			raise qshot.exc.QueryError(message)
		elif errors=='warn':
			print error
		return None
	if asset[0].thumbnail:
		return asset[0].thumbnail['thumbnail_path']
	return ''

def get_task_statuses(projectname, step=''):
	"""
	Get a list of statuses for given step, as they've been configured on
	given project.

	The list is ordered by production order (eg Waiting, In Progress, Final).
	Each entry is a ``qshot.Status`` object containing the display name, the code
	(used by qshot interally) and an Icon object. ::

	  >>> statuses = get_task_statuses('knutsen', 'model')
	  >>> statuses
	  [Status(code='wtg', id=0),
	   Status(code='rdy', id=1},
	   Status(code='ip', id=6}
	  ...
	  >>> statuses[0].code, statuses[0].name
	  ('wtg', 'Not Ready')
	  ...
	  >>> statuses[0].icon
	  Icon('C:/qvisten_pipeline/qshot-dev/icons/qshot/status/waiting_to_start.png')
	"""
	import qshot.config.tasks as config_tasks
	return config_tasks.get_statuses('Task', projectname, step)

def get_asset_steps(projectname):
	import qshot.config.tasks as config_tasks
	return config_tasks.get_steps('Asset', 'knutsen')

def find_asset(projectname, assetname, data_only=True):
	import qshot.api as api
	asset = api.find('Asset', projectname=projectname, code=assetname)

	if data_only:
		return asset.execute(True)
	else:
		return asset.records[0]

def get_asset_tasks(projectname, assetname, data_only=True):
	asset = find_asset(projectname, assetname, False)
	if data_only:
		return [t.extract() for t in asset.tasks]
	return asset.tasks


# ------------------------------------------------------------------------------


def export_webpage(what, entities, **kwargs):
	entity_type = entities[0]['entity_type']
	import qshot.apps.export_data as export_data

	if what == c.EXPORT_GALLERY_HTML:
		export_data.print_shot_gallery(entities)

	elif entity_type in ('Shot','Sequence') and what == c.EXPORT_ENTITYLIST_HTML:
		export_data.print_shotlist(entities)

	elif entity_type == 'Asset' and what == c.EXPORT_ENTITYLIST_HTML:
		export_data.print_assetlist(entities)

	elif what.startswith(c.EXPORT_FREDSFUNKYFLYER):
		if not isinstance(entities[0], basestring):
			if entities[0]['entity_type']=='Shot':
				entities = set([x['seqname'] for x in entities])
			else:
				entities = [x['code'] for x in entities]
		#export_data.funky_fred(kwargs['operation'], kwargs['step'], entities)
		command = ('{python} {pyfile} {seqnames} {operation} {step}'
		           .format(python = qshot._PYTHON,
		                   pyfile = Path(qshot.ROOT, 'apps/export_data/freds_funky_flyer.py'),
		                   seqnames = ','.join(entities),
		                   **kwargs))
		print(command)
		subprocess.Popen(command)
	else:
		raise Exception('Unsupported entity type')


def export_excel(what, headers, data, callback=None):
	import qshot.apps.export_data.export_excel as export_excel
	rowdata_new = []
	for row in data:
		for i, col in enumerate(row):
			if len(col)>2 and col[0] == '"' and col[-1]=='"':
				row[i] = col[1:-1]
	result = export_excel.write_excel(headers, data)
	if callback:
		callback(result)

def export_edl(entities):
	import qshot.editorial.export_edl as export_edl
	return export_edl.export_edl(entities)

# scan versiions gui kind'a broken in 3.0. Fix later
##def scan_versions_gui(parent, project, shots, steps):
##	import qshot.apps.footage.scan_footage as scan
##	gui = scan.BatchGuiApp(ap p=None, widget=parent, project=project,
##	                       what=



def snapshot_history(path=''):
	import qshot.apps.published.publishevents_panel as pubpanel
	reload(pubpanel)
	if qshot.core._IS_MAYA:
		import pymel.all as p
		path = p.sceneName().parent
		return pubpanel.standalone_maya(path)
	else:
		return pubpanel.standalone(path)

def open_projectdir(project, widget):
	import qshot.api.cache as cache
	import qshot.qt.widgets.dialogs as dialogs
	project = cache.ProjectCache.get(project)

	root = Path(project['path_root'])
	if not root:
		dialogs.showMessageBox(widget, 'error',
		                       'Someone hasn\'t done their job here!',
		                       ('No root folder has been registered'
		                        ' for this project'))
	elif root.exists():
		root.startfile()
	else:
		dialogs.showMessageBox(widget, 'error', 'Lost in space',
	                          ("The registered project root"
		                       " folder could not be found:\n%s"
		                       "\nIt may have been archived and the project path hasn't"
		                       " been updated in Qshot") % root)

if __name__=='__main__':
	# STATUS/STEP
	"""Each status and step is an object that includes the display name, the code
	(used by qshot interally) and an Icon object. The Icon object represents the
	path to the icon, and holds cached QPixmap and QImage instances of the
	object, so that y ou dont have to create them over and over again."""
	print 'STATUSES'
	for st in get_task_statuses('knutsen'):
		print st.code, st.name, st.icon

	print 'STEPS'
	for st in get_asset_steps('knutsen'):
		print st.code, st.name, st.icon

	"""
	# using an icon

	qapp = QtGui.QApplication()
	button = Qtgu.QPushButton()
	status_dict = dict((s.code,s) for s in statuses)
	button.setIcon(status_dict['ip'].icon.QIcon)
	"""


if __name__=='__main__':
	tits = get_asset_tasks('knutsen', 'ludvigsen')
	tits
