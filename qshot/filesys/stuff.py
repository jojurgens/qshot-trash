# A bunch of unsorted functions moved from other places

from qshot.qsix import basestring
from qshot import Path
from qshot.projectpaths import ProjectPaths, projectpaths_template_keys as ppk, SHOTDIRS


# qshot/commands.py
def open_projectdir(project, widget):
	import qshot.api.cache as cache
	import qshot.qt.widgets.dialogs as dialogs
	project = cache.ProjectCache.get(project)

	root = Path(project['path_root'])
	if not root:
		dialogs.showMessageBox2022(widget, 'error',
		                       'Someone hasn\'t done their job here!',
		                       ('No root folder has been registered'
		                        ' for this project'))
	elif root.exists():
		root.startfile()
	else:
		dialogs.showMessageBox2022(widget, 'error',
							  'Lost in space',
	                          ("The registered project root"
		                       " folder could not be found:\n%s"
		                       "\nIt may have been archived and the project path hasn't"
		                       " been updated in Qshot") % root)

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
	if isinstance(args[0], basestring):
		projectname = args[0]
		if len(args)==3 and isinstance(args[1], basestring) and isinstance(args[2], basestring):
			seqname, shotname = args[1:]
		elif len(args)==2 and isinstance(args[1], basestring):
			shotname = args[1]
			seqname = shotname.split('_')[0]
	else:
		projectname = args[0]['projectname']
		seqname = args[0]['seqname']
		shotname = args[0]['code']
	SHOTDIRS
	ppaths = ProjectPaths(projectname, seqname, shotname)
	return ppaths._ppget(ppk.SHOTDIR)


def _test_get_shotdir():
	def do_it(*args):
		result = get_shotdir(*args)
		assert result == 'N:/kutoppen2/FooTagE/q002.0/shots/q002.0_s001.0'
	do_it('kutoppen2', 'q002.0_s001.0')
	do_it('kutoppen2', 'q002.0', 'q002.0_s001.0')
	do_it('kutoppen2', 'q002.0', 'q002.0_s001.0')
if __name__=='__main__':
	_test_get_shotdir()