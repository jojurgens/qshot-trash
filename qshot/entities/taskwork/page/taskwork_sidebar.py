import qshot
from qshot import odict, loggers, api
from qshot.qt import QtGui
from qshot.api import Keywords as op
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_datebox2 as sidebar_datebox2
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.apps.qproject.gui.pages.taskgroup.taskgroup_sidebar as taskgroup_sidebar


class SideBar(sidebar.SideBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		bx18 = odict()


		bx18['date'] = {
		    'boxClass': TaskWorkDateBox,
		    'boxTitle': 'Date',
		    'what': 'date'
		}
		bx18['username'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Users',
			'dataGetter': lambda **xx: self._getUsers(),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['projectname'] = {
		    'boxClass': taskgroup_sidebar.ProkofievBox,
		    'boxTitle': 'Project',
			'dataGetter': lambda **xx: self._getProjects(),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['taskgroup_name'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Activities',
			'dataGetter': lambda **xx: self._getTaskgroupNames(),
		    'boxSuper': 'ListFilterBox',
			'height': 250
		}

		bx18['step'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Steps',
			'dataGetter': lambda **xx: self._getSteps(),
		    'boxSuper': 'ListFilterBox',
			'boxCollapse': True,
			'height': 150
		}
		if qshot.USERNAME=='jo.jurgens':
			bx18['debug'] = {
				'boxClass': sidebar_box_projex.XTreeFilterBox,
				'boxTitle': 'Fuckups',
				'dataGetter': lambda **xx: self._getDebug(),
				'boxSuper': 'ListFilterBox',
				'boxCollapse': True,
				'height': 150
			}
		return bx18

	def _afterSideBarBuild(self):
		# Projex boxes will be populated lazily, but not ready for that yet
		self.hideZero = QtGui.QCheckBox('Hide empty entries')
		self.hideZero.setChecked(True)
		self.hideZero.clicked.connect(lambda *x: self.sidebar_filters_changed.emit())
		self.gui.mainLayout.insertWidget(2, self.hideZero)

		self.noActivity = QtGui.QCheckBox('Missing Activity')
		self.noActivity.setChecked(False)
		self.noActivity.clicked.connect(lambda *x: self.sidebar_filters_changed.emit())
		self.gui.mainLayout.insertWidget(3, self.noActivity)

		for box in self.gui.boxes.values():
			if hasattr(box, '_populateXListFilterBox'):
				box._populateXListFilterBox()

	def _getSteps(self):
		stepconfigs = config_tasks.get_steps_all()
		all_steps = api.execute_query('SELECT step FROM TaskWork')
		steps = []
		for st in sorted(set([st['step'] for st in all_steps if st['step']])):
			conf = stepconfigs.get(st)
			if conf:
				steps.append(conf)
		return steps

	def _getUsers(self):
		users = api.execute_query('SELECT username FROM TaskWork WHERE retired=0')
		return sorted(set([x['username'] for x in users if x['username']]))

	def _getDebug(self):
		poofers = api.execute_query("SELECT debug FROM TaskWork WHERE retired=0 AND debug>''")
		return sorted(set([x['debug'] for x in poofers if x['debug']]))

	def _getTaskgroupNames(self):
		from qshot.sql.helpers import _sq_exe
		foo = _sq_exe(
			'SELECT taskgroup_name FROM TaskWork'
			' WHERE retired=0 AND taskgroup_name > ""'
			' GROUP BY taskgroup_name'
			' ORDER BY taskgroup_name'
		)
		return [x['taskgroup_name'] for x in foo]

	def _getProjects(self):
		projects = api.execute_query(
			'SELECT projectname FROM TaskWork'
			' WHERE retired=0'
		)
		return sorted(set([x['projectname'] for x in projects if x['projectname']]))

	def getSidebarFilters(self, caller=''):
		cond = super(SideBar, self).getSidebarFilters(caller)
		if not cond:
			cond = {'conditions': {op.conditions: [], op.operator: op.all_ }} # stoopid

		if self.hideZero.isChecked():
			cond['conditions']['conditions'].append({
				op.conditions: [
					['hours', 'larger', 0],
					['hours', 'is_not', None],
				],
				'operator': op.all_,
			})

		if self.noActivity.isChecked():
			cond['conditions']['conditions'].append(
				{op.conditions: [['taskgroup_id', 'is', None]], op.operator: op.all_}
			)
		return cond

	def applySidebarSettings(self, *args, **kwargs):
		super(SideBar, self).applySidebarSettings(*args, **kwargs)

		## Applying DateBox prefs on build is broken. Other perfs are applied on populate. Fix it here for now...
		#from qshot.gui.sidebar.sidebar_datebox2 import DateBox2
		#self.sideBarPrefs
		#dateBox = self.boxes.date # type: DateBox2
		#dateBox._appPrefsPassToBox

	def setBoxDefaults(self, bx18):
		return super(SideBar, self).setBoxDefaults(bx18)

	def appPrefs_sidebarGetState(self, *args, **kwargs):
		return super(SideBar, self).appPrefs_sidebarGetState(*args, **kwargs)

	def _appPrefs_save(self, *args, **kwargs):
		return super(SideBar, self)._appPrefs_save(*args, **kwargs)



class TaskWorkDateBox(sidebar_datebox2.DateBox2):
	_filterColumn = 'date'
	def buildBox(self):
		super(TaskWorkDateBox, self).buildBox()
		self.gui.w_before_after.setMaximumWidth(70)
