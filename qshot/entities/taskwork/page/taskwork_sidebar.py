import qshot
from qshot import odict, loggers, api
from qshot.qt import QtGui
from qshot.api import Keywords as op
import qshot.config.tasks as config_tasks
import qshot.qt.qtwidgets2 as qtw
import qshot.gui.sidebar.sidebar as sidebar
#if qshot.DEBUGMODE: # not ready for this yet...
#	from qshot.gui.sidebar.sidebar_box_projex2 import XTreeFilterBox2 as XTreeFilterBox
from qshot.gui.sidebar.sidebar_box_projex import XTreeFilterBox
import qshot.entities.taskwork.page.taskwork_sidebar_boxes as boxes
import qshot.gui.widgets.statusWidgets as status_widgets
import qshot.apps.qclock.config as clockconfig


class SideBar(sidebar.SideBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		bx18 = odict()


		bx18['date'] = {
		    'boxClass': boxes.TaskWorkDateBox,
		    'boxTitle': 'Date',
		    'what': 'date',
			'hello': 'ergt32g'
		}

		bx18[qshot.constants.sbv_status] = {
			'boxClass': status_widgets.StatusFilterBox,
		    'boxTitle': 'Approval',
			'maximumHeight': 220,
			'boxSuper': 'ListFilterBox',
			'entity_type': self.page_type,
			'project': self.config_page.project,
			'boxCollapse': False,
			'hello': '2233w3jd02i'
		}

		if not self.config_page.get('hoursPage'):
			# Onlys howing user filter box when on the Admin page.
			# Normal users don't have this option
			bx18['user_id'] = {
				'boxClass': boxes.UserBox,
				'boxTitle': 'Users',
				'boxSuper': 'ListFilterBox',
				'height': 175,
				'boxCollapse': False,
				'hello': 'fqw3ry3245'
			}

		bx18['projectname'] = {
		    'boxClass': boxes.ProjectBox,
		    'boxTitle': 'Project',
		    'boxSuper': 'ListFilterBox',
			'height': 175,
			'boxCollapse': True,
			'hello': '2y534'
		}

		bx18['taskgroup_name'] = {
		    'boxClass': boxes.TaskgGroupBox,
		    'boxTitle': 'Activities',
		    'boxSuper': 'ListFilterBox',
			'height': 250,
			'boxCollapse': True,
			'hello': '5sdfwsadfy'
		}

		bx18['step'] = {
		    'boxClass': XTreeFilterBox,
		    'boxTitle': 'Steps',
			'dataGetter': lambda **xx: self._getSteps(),
		    'boxSuper': 'ListFilterBox',
			'boxCollapse': True,
			'height': 150,
			'hello': '352g4thy3'
		}

		if qshot.USERNAME=='jo.jurgens':
			bx18['debug_status'] = {
				'boxClass': XTreeFilterBox,
				'boxTitle': 'Fuckups',
				'dataGetter': lambda **xx: self._getDebug(),
				'boxSuper': 'ListFilterBox',
				'boxCollapse': True,
				'height': 150,
				'hello': '3r2rgt34'
			}
		return bx18

	def _afterSideBarBuild(self):
		# Projex boxes will be populated lazily, but not ready for that yet
		self.hideZero = QtGui.QCheckBox('Hide empty entries')
		self.hideZero.setChecked(True)
		self.hideZero.clicked.connect(lambda *x: self.sidebar_filters_changed.emit())
		self.gui.mainLayout.insertWidget(0, self.hideZero)

		self.noActivity = QtGui.QCheckBox('Missing Activity')
		self.noActivity.setChecked(False)
		self.noActivity.clicked.connect(lambda *x: self.sidebar_filters_changed.emit())
		self.gui.mainLayout.insertWidget(1, self.noActivity)
		self.gui.mainLayout.insertWidget(2, QtGui.QLabel(''))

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


	def _getDebug(self):
		poofers = api.execute_query(
			"SELECT status FROM TaskWork"
			" WHERE retired=0 and status > '' and status != ('synced')"
		)
		return sorted(set([x['status'] for x in poofers]))

	def getSidebarFilters(self, caller=''):
		cond1 = super(SideBar, self).getSidebarFilters(caller)
		text_search = cond1.pop('text_search', None)

		def find_operator_level(cond):
			# stiupid deeply nested conditions. needs to be cleaned up, bit now now
			if isinstance(cond, list):
				return {
					'conditions': cond,
					'operator': 'all'
				}
			if 'operator' in cond:
				return cond
			elif 'conditions' in cond:
				return find_operator_level(cond['conditions'])
			else:
				return cond
		cond = find_operator_level(cond1)

		# Setting user restictions on this query should be done upstairs maybe,
		# but this will have to do...
		if not cond:
			cond = {'conditions': [], 'operator': 'all'}
		if text_search:
			cond['text_search'] = text_search

		if self.config_page.get('hoursPage'):
			cond['conditions'].append(
				['user_id', 'is', qshot.LoggedInUser.id]
			)
		elif self.hideZero.isChecked():
			cond['conditions'].extend([
				['hours', 'larger', 0],
				['hours', 'is_not', None],
			])

		if self.noActivity.isChecked():
			cond['conditions'].append(
				{'conditions': [['taskgroup_id', 'is', None]], 'operator': 'all'}
			)

		return cond

	def applySidebarSettings(self, *args, **kwargs):
		super(SideBar, self).applySidebarSettings(*args, **kwargs)

	def setBoxDefaults(self, bx18):
		return super(SideBar, self).setBoxDefaults(bx18)

	def appPrefs_sidebarGetState(self, *args, **kwargs):
		return super(SideBar, self).appPrefs_sidebarGetState(*args, **kwargs)

	def _appPrefs_save(self, *args, **kwargs):
		return super(SideBar, self)._appPrefs_save(*args, **kwargs)



