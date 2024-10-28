# pyright: reportUnusedImport=false
from __future__ import absolute_import
import sys as _sys

import qshot
if qshot._API2 and 'api2' not in __file__:
	from ...api2.find import *
	from ...api2.create import *
	from ...api2.update import *

else:
	from .find import *
	from .create import *
	from .update import *