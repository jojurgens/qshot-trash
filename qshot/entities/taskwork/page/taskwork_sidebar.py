import qshot
from qshot import odict, loggers, api
from qshot.qt import QtGui
import qshot.config.tasks as config_tasks
import qshot.qt.qtwidgets2 as qtw
import qshot.gui.sidebar.sidebar as sidebar
#if qshot.DEBUGMODE: # not ready for this yet - at keast STep box doesnt work with new sidebar_box_projex2
##from qshot.gui.sidebar.sidebar_box_projex2 import XTreeFilterBox2 as XTreeFilterBox
from qshot.gui.sidebar.sidebar_box_projex import XTreeFilterBox
import qshot.entities.taskwork.page.taskwork_sidebar_boxes as boxes
import qshot.gui.widgets.statusWidgets as status_widgets

MEGANICE_REFACTOR = False
DATEBOX_BETA = qshot.USERNAME in [
	'jo.jurgens', 'raymond.kreppene',
	'marte.brekken', 'erlend.sakshaug',
	'martin.andersson', 'karl.erlandsen',
	'randi.vedeld'
]

class SideBar(sidebar.SideBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskWork)')


	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self._boxFilters = {
			'department': None,
			'start_date': None,
			'end_date': None,
		}

	def _boxConfig2018(self):
		bx18 = odict()

		bx18['date'] = {
			'boxClass': boxes.TaskWorkDateBox,
			'boxTitle': 'Date (beta)',
			'what': 'dateBeta',
			'boxCollapse': True,
			'hello': '1322ww3'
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

		from qshot.config.projects import project_departments
		departments = project_departments()

		lay = QtGui.QHBoxLayout()
		lay.setContentsMargins(15, 10, 25, 10)
		self.mainLayout.insertLayout(0, lay)

		label = QtGui.QLabel('Department')
		label.setMaximumWidth(80)
		lay.addWidget(label)

		self.departmentCombo = QtGui.QComboBox()
		lay.addWidget(self.departmentCombo)
		self.departmentCombo.addItem('')
		for dept in departments:
			self.departmentCombo.addItem(dept['label'], dept['value'])
		self.departmentCombo.currentIndexChanged.connect(self._onDepartmentChanged)

		self.hideZero = qtw.CheckBox(
			self.gui, 'Hide empty entries',
			checked = True,
			clicked = lambda *x: self.sidebar_filters_changed.emit(),
		)
		self.gui.mainLayout.insertWidget(0, self.hideZero)
		self.gui.mainLayout.insertWidget(3, QtGui.QLabel(''))

		for box in self.gui.boxes.values():
			if hasattr(box, '_populateXListFilterBox'):
				box._populateXListFilterBox()

	def _onDepartmentChanged(self, *x):
		for box in (
				self.boxes['user_id'],
				self.boxes['projectname'],
				self.boxes['taskgroup_name']
			):
			box.listWidget.clear()
			box.populate(department=self._getSelectedDepartment())

	def _getSelectedDepartment(self):
		if self.departmentCombo.currentIndex() > 0:
			return self.departmentCombo.itemData(self.departmentCombo.currentIndex())
		return None

	#def populateBoxes(self, forceRefresh=False):
	#	getterArgs = {}
	#	if getattr(self, 'getterArgs', None) != getterArgs or forceRefresh:
	#		for box in self.boxes.values():
	#			if hasattr(box, '_populateXListFilterBox'):
	#				isinstance(box, sidebar_box_projex.XTreeFilterBox)
	#				box._populateXListFilterBox(**getterArgs)
	#			elif hasattr(box, 'populate'):
	#				box.populate(department=self._getSelectedDepartment())
	#	self.getterArgs = getterArgs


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

		boxFilters = {
			'department': None,
			'start_date': None,
			'end_date': None,
		}

		if MEGANICE_REFACTOR:
			department = self.departmentCombo.itemData(self.departmentCombo.currentIndex())
			if department:
				cond['PROJECT_DEPARTMENT'] = department
			if department != self._boxFilters['department']:
				boxFilters['department'] = department

			dates = self.boxes['date'].getGuiValues()
			if dates['enabled']:
				if dates['before_after'] == 'On/After':
					boxFilters['start_date'] = dates['start_date']
					if dates['end_date_enable']:
						boxFilters['end_date'] = dates['end_date']
					else:
						boxFilters['end_date'] = None
				elif dates['before_after'] == 'Before':
					boxFilters['start_date'] = None
					boxFilters['end_date'] = dates['start_date']
				elif dates['before_after'] == 'On':
					boxFilters['start_date'] = dates['start_date']
					boxFilters['end_date'] = dates['start_date']
			else:
				boxFilters['start_date'] = None
				boxFilters['end_date'] = None

			if boxFilters != self._boxFilters:
				#print('boxFilters:', boxFilters)
				self._boxFilters = boxFilters

				#self.boxes['projectname'].loadWithFilters(**boxFilters)
				#self.boxes['user_id'].loadWithFilters(**boxFilters)
				#self.boxes['user_id'].loadWithFilters(**boxFilters)

		return cond

	def applySidebarSettings(self, *args, **kwargs):
		super(SideBar, self).applySidebarSettings(*args, **kwargs)

	def setBoxDefaults(self, bx18):
		return super(SideBar, self).setBoxDefaults(bx18)

	def appPrefs_sidebarGetState(self, *args, **kwargs):
		return super(SideBar, self).appPrefs_sidebarGetState(*args, **kwargs)

	def _appPrefs_save(self, *args, **kwargs):
		return super(SideBar, self)._appPrefs_save(*args, **kwargs)


