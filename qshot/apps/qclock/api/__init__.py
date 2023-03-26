def _sqlite_check():
	"""Check if SqLite version is 3.32.0 or higher; raises exception if not."""
	from  distutils.version import LooseVersion
	import sqlite3
	if LooseVersion(sqlite3.sqlite_version) < LooseVersion('3.32.0'):
		raise RuntimeError('Need at least SqLite 3.32.0 - try with Python 3.11')


from .api import save_weekview_entries
from . import taskworks
from . import taskgroups
from .taskworks import get_project_icon