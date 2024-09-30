"""
Misc commands called from gui. Unlike actions; these are not dependent on the gui

This kind'a overlaps with qshot.actions - really not certain how to (and if)
separate actions that rely on the gui, straightforward commands and more comple  stuff.
I any case, there *may* be Frode/Ray scrips that still use this, so leave it as is.

Maybe the logic should be that commands are straightforward functions that
do just one thing, whereas actions are more complex, do more and support
threading, gui callbacks and so on.
"""
from qshot.qsix import basestring, reload
import os
import subprocess
import qshot
import _qshot_bootstrap
from qshot import constants as c
from qshot import Path
import qshot.config.environment as qenv


def get_asset_thumbnail(projectname, assetname, errors='warn'):
	"""
	Returns the path to an asset's Qshot thumbnail.::

	  >>> get_asset_thumbnail('fullgass', 'solan')
      'S:/pipeline/qshot_storage2/thumbnails/fullgass/Asset/13749/thumbnail_320.png'
	"""
	from qshot.sql.model import Asset

	asset = Asset.find_by(projectname=projectname,
	                      code=assetname)
	if not asset:
		error = 'Found no matching asset (%s/%s)' % (projectname, assetname)
		if errors == 'strict':
			raise qshot.exc.QueryError(error)
		elif errors=='warn':
			print(error)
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

	    >>> statuses = get_task_statuses('fullgass', 'model')
	    >>> statuses[:3]
	    [<Status wtg>, <Status hand>, <Status rdy>]
	    >>> statuses[0].code, statuses[0].name
	    ('wtg', 'Not Ready')
	    >>> statuses[0].icon
	    Icon('c:/qvisten_pipeline/qshot/qshot-master/resources/icons/qshot/status/waiting_to_start.png')
	"""
	import qshot.config.tasks as config_tasks
	return config_tasks.get_statuses('Task', projectname, step)

def get_asset_steps(projectname):
	"""
	    >>> get_asset_steps('fullgass')
	    [design, model, proxy, texture, shading, rig, sim, setdress]
	    >>> design = get_asset_steps('fullgass')[0]
	    >>> design.name
	    'Design'
	    >>> design.icon
	    Icon('c:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot-dev/resources/icons/qshot/step/design.png')
	    >>> design.code
	    'design'
	    >>> design.weight
	"""
	import qshot.config.tasks as config_tasks
	return config_tasks.get_steps('Asset', projectname)

def find_asset(projectname, assetname, data_only=True):
	"""Deprecated"""
	import qshot.api as api
	asset = api._fnd('Asset', projectname=projectname, code=assetname)

	if data_only:
		return asset.execute(True)
	else:
		return asset.records[0]

def get_asset_tasks(projectname, assetname, data_only=True):
	"""Deprecated"""
	asset = find_asset(projectname, assetname, False)
	if data_only:
		return [t.extract() for t in asset.tasks]
	return asset.tasks


# ------------------------------------------------------------------------------


def export_webpage(what, entities, **kwargs):
	"""
	Export data to a webpage. Supports exporting of shot galleries and shot lists.
	This is pretty old and not really used anymore."""
	entity_type = entities[0]['entity_type']
	import qshot.apps.export_data.export_html_tables as html_tables

	if what == c.EXPORT_GALLERY_HTML:
		html_tables.shot_gallery_table(entities)

	elif entity_type in ('Shot','Sequence') and what == c.EXPORT_ENTITYLIST_HTML:
		html_tables.shotlist_table(entities)

	elif entity_type == 'Asset' and what == c.EXPORT_ENTITYLIST_HTML:
		html_tables.assetlist_table(entities)

	elif what.startswith(c.EXPORT_FREDSFUNKYFLYER):
		if not isinstance(entities[0], basestring):
			projectname = entities[0]['projectname']
			if entities[0]['entity_type']=='Shot':
				entities = set([x['seqname'] for x in entities])
			else:
				entities = [x['code'] for x in entities]

			command = ('{python} {pyfile} {projectname} {seqnames} {operation} {step}'
		           .format(python = qenv.PYTHON2,
		                   pyfile = Path(qshot.ROOT, 'apps/export_data/_deprecated/freds_funky_flyer/funky_fred.py'),
		                   seqnames = ','.join(entities),
						   projectname = projectname,
		                   **kwargs))
		print(command)
		subprocess.Popen(command)
	else:
		raise Exception('Unsupported entity type')

def export_edl(entities):
	import qshot.editorial.export_edl as export_edl
	return export_edl.export_edl(entities)

def snapshot_history(path=''):
	import qload.gui.publishevents_panel as pubpanel
	reload(pubpanel)
	if _qshot_bootstrap._IS_MAYA:
		import pymel.all as p
		path = p.sceneName().parent
		return pubpanel.standalone_maya(path)
	else:
		return pubpanel.standalone(path)


if __name__=='__main__':
	# STATUS/STEP
	"""Each status and step is an object that includes the display name, the code
	(used by qshot interally) and an Icon object. The Icon object represents the
	path to the icon, and holds cached QPixmap and QImage instances of the
	object, so that y ou dont have to create them over and over again."""
	print('STATUSES')
	for st in get_task_statuses('knutsen'):
		print('%s %s %s' % (st.code, st.name, st.icon))

	print('STEPS')
	for st in get_asset_steps('knutsen'):
		print('%s %s %s' % (st.code, st.name, st.icon))

	"""
	# using an icon

	qapp = QtGui.QApplication()
	button = Qtgu.QPushButton()
	status_dict = dict((s.code,s) for s in statuses)
	button.setIcon(status_dict['ip'].icon.QIcon)
	"""

	tits = get_asset_tasks('knutsen', 'ludvigsen')
	tits
