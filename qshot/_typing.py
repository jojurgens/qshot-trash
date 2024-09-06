import qshot

if __name__=='__main__' or qshot.TYPE_CHECKING:
	if __name__=='__main__':
		import time
		tm = time.time()
		from qshot.qt.QtGui import QApplication
		qapp = QApplication([])

	from typing import (
		Union, List, Dict, Tuple, Any, Callable, Optional, Type, TypeVar, Generic,
		  Iterable, Iterator, Sequence, Mapping, Set, NoReturn, cast
	)
	from sqlalchemy.sql.elements import UnaryExpression, BinaryExpression, BooleanClauseList
	from sqlalchemy.orm.attributes import InstrumentedAttribute
	import sqlalchemy.engine.row

	from qshot import TYPE_CHECKING
	import qshot.api
	from qshot import api
	from qshot.api._all import *
	from qshot.api.typehint_helpers import * # imports * from qshot.sql.model, qshot.api
	from qshot.gui.main import QshotWindow
	from qshot.entities._all import *
	from qshot.gui.pages._all import *

	from qshot.qt.QtGui import *
	from qshot.qt.QtCore import *
	from qshot.qt import QtGui, QtWidgets, QtCore

	from qshot.lib.qpath import Qpath, Path
	from qshot.lib.qpath.file_sequence import FileSequence


	from qshot.apps.qclock.app import QClock
	from qshot.apps.qclock import datatypes
	from qshot.apps.qclock.datatypes import *

	import datetime as dt
	import qshot.icons2 as qicons


	if __name__=='__main__':
		print('Imported all in %s seconds' % (time.time()-tm))
		qapp.quit()
		qapp.exec_()
