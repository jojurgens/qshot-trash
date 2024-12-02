def _sqlite_check(strict=True):
	"""Check if SqLite version is 3.32.0 or higher; raises exception if not."""
	from  distutils.version import LooseVersion
	import sqlite3
	if LooseVersion(sqlite3.sqlite_version) < LooseVersion('3.32.0'):
		if strict:
			raise RuntimeError('Need at least SqLite 3.32.0 - try with Python 3.11')
		else:
			return False
	return True


# Python you so stupid
import qshot
if qshot.__version__.startswith("3.11"):
	if qshot.Path(qshot.PACKAGE_ROOT, r'qshot\apps\qclock\api\queries\__init__.pyc').exists():
		qshot.Path(qshot.PACKAGE_ROOT, r'qshot\apps\qclock\api\queries\__init__.pyc').remove()


from . import taskworks
from . import taskgroups
from .taskworks import get_project_icon