import datetime as dt
import qshot
from qshot.qt import Qt
from qshot import qgrid
import qshot.entities.deadjob.page as deadpage

class DeadJobModel(qgrid.TreeModel):
	pass

class DeadJobStore(qgrid.store.GroupingStore):
	pass