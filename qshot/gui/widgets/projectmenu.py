# -*- coding: utf-8-*-

import time
import qshot
from qshot.qt import QtGui,QtCore,Qt
from qshot.loggers import register_logger, get_logname
import qshot.icons2 as qicons
import qshot.api.cache as api_cache
import qshot.entities.project.find as project_find
import qshot.qt.qthelpers as qth
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader
import qshot.qt.omnibar.constants as constants
import qshot.config as CONFIG

_LOGNAME = get_logname(__file__)
_HACK_NAME_OVERRIDES = {
    'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
    'pelle2': u'Pelle Politibil 2: på Sporet',
    'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
    'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}

class ProjectMenu(QtGui.QMenu):
	project_menu_changed = QtCore.pyqtSignal(dict)
	__debug = register_logger(_LOGNAME+'.ProjectMenu').debug



	def __init__(self, parent, button=None):
		assert parent is not None
		super(ProjectMenu, self).__init__(parent)
		self.setObjectName('ProjectMenu')
		self.setTearOffEnabled(True)
		self.DICT = self.__dict__
		self.button = button
		self.projects = {}
		self._project = None

		self.omnibar = self._build_omnibar()
		wac=QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		project_cache = project_find.CachedQueries()
		projects1 = project_cache.active_projects
		testprojects = project_cache.get_testprojects()

		main_projects =  [x for x in projects1
		                  if x['code'] and 'delete' not in x['code']]
		more_projects = []
		show_last = []
		self.addSeparator()

		self.add_project_actions(self, main_projects,
		                         show_first=['kutoppen','solan3','sabeltann','pode'])
		self.addSeparator()

		if more_projects:
			submenu_in_production = QtGui.QMenu(self)
			submenu_in_production.setTearOffEnabled(True)
			submenu_in_production.setTitle('In Production')
			self.addMenu(submenu_in_production)
			self.add_project_actions(submenu_in_production, more_projects)

		old_projects = project_cache.get_more_projects_hack()
		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTearOffEnabled(True)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		self.add_project_actions(submenu_old_projects, old_projects,
		                         ['knutsen','solan','solan2','hakkebakke','odd'])

		testprojects = project_cache.get_testprojects()
		submenu_testprojects = QtGui.QMenu(self)
		submenu_testprojects.setTearOffEnabled(True)
		submenu_testprojects.setTitle('Test Projects')
		self.addMenu(submenu_testprojects)
		self.add_project_actions(submenu_testprojects, testprojects)

		for x in sorted(show_last, key=lambda x: x['code']):
			self.add_project_actions(self, [x])

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9735')


	def project(self): # 3.0 only
		return self._project

	def findProject(self, projectname): # 3.0 only
		try:
			return api_cache.ProjectCache().get(projectname)
		except:
			# probably unittesting and given project doesnt exist. Or it's been
			# renamed or deleted. Doesn't matter
			import qshot.config
			return qshot.config.default_projects['default']

	def add_project_actions(self, parent, projects, show_first=None):

		def add_action(self, parent, prj):
			name = prj['name'] or prj['code']
			name = _HACK_NAME_OVERRIDES.get(name, name)
			name = name.replace('&', '&&')
			icon = self._get_icon(prj)

			if QtCore.PYSIDE:
				# Dear lord, how can there be a difference between PyQt and PySide on
				# something as basic as the clicked signal?
				callback = lambda p=prj, ic=icon: self._on_project_selected(p, ic)
			else:
				callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)

			ac = qth.makeAction(parent, name, callback, icon)
			ac._DATA = prj
			return ac

		if show_first:
			for prj in projects:
				if prj['code'] in show_first:
					ac = add_action(self, parent, prj)
			parent.addSeparator()

			for prj in projects:
				if prj['code'] not in show_first:
					ac = add_action(self, parent, prj)
		else:
			for prj in projects:
				ac = add_action(self, parent, prj)


		self.projects.update(dict((e['id'], e) for e in projects))

	def _get_icon(self, prj):
		from qshot.gui.datatypes.project import get_icon
		prj = self.projects.get(prj['id'], prj)
		icon = prj['project_type'] and get_icon('project_type', prj['project_type']) or None
		if prj.get('status')=='Test':
			icon = get_icon('status', 'test')
		return icon

	def _on_project_selected(self, project, icon):
		if self.button:
			name = project['name'].replace('&','&&')
			self.button.setText(name+'  ')
			if icon:
				self.button.setIcon(icon.getQIcon())
		if isinstance(self.button, ProjectMenuButton2):
			# Compatibility hack. cant remember how eaxactly this works, but we'll be
			# getting rid of older versions soon, so don't worry 2018-02-14
			self._project = project
		self.project_menu_changed.emit(project)

	def set_project(self, project, blockSignals=True, setButtonText=True):
		self._project = project
		if self.button and setButtonText:
			name = project['name']
			name = _HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

			self.button.setText(name+' ')
			icon = self._get_icon(project)
			if icon:
				self.button.setIcon(icon.getQIcon())


	def _build_omnibar(self):
		import qshot.qt.omnibar.omnibar as omnibar
		import qshot.qt.omnibar.loader as loader
		import qshot.qt.omnibar.constants as constants

		self._omniBarLoader = DataLoader()
		omnibar = omnibar.Omnibar(self, self._omniBarLoader, autoClose=False)
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(600)

		def shitSelected(slef, project):
			icon = slef._get_icon(project)
			slef._on_project_selected(project, icon)
			slef.hide()

		omnibar.somethingSelected.connect(lambda x: shitSelected(self, x))
		return omnibar





class DataLoader(loader.LoaderThread):
	"""Thread to populate the initial file list"""
	def __init__(self, root='', mask=None, func=None, parent=None):
		super(DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		tm = time.time()
		from qshot.sql.helpers import execute
		querystr = ("SELECT id, code, name, project_type, agency, client, "
	                "year, technique, status FROM Project")
		if qshot.LOCATION=='animando':
			querystr += " WHERE tag_str='animando'"
		assets = execute(querystr, scoped_session=True)
		# bug 37839 - _completer.activated passes string, not data
		self._DATA_HACK = assets

		for ass in assets:
			subject = (ass['name'] or ass['code'])
			item = QtGui.QStandardItem(subject)
			content = str(ass['year']) or ''
			item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(ass, constants.DATA_ROLE)

			item.setData('{project_type}/{technique} - {year}'.format(**ass),
		                 constants.LONG_NAME_ROLE)
##					item.setData('%i <b>%s</b>: %s' % (ass['id'], content, ass['technique']),
##					            constants.LONG_NAME_ROLE)
##					item.setData(self._func, constants.COMMAND_ROLE)

			self._model.appendRow(item)
##				print 'OmniBar QThread got %i in %s' % (len(assets), time.time()-tm)


class ProjectMenuButton(QtGui.QPushButton):
	changed = QtCore.pyqtSignal(dict)
	useGetValue = True
	def __init__(self, parent):
		super(ProjectMenuButton, self).__init__(parent)
		self.menu = ProjectMenu(self, self)
		self.setMenu(self.menu)
		self.menu.project_menu_changed.connect(self.changed)

	def setProject(self, project):
		return self.menu.set_project(project)

	def project(self):
		return self.menu.project()

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.menu.project()


class ProjectMenuButton2(QtGui.QPushButton):
	"""Same as above, but uses signal from ProjectMenu to change button text"""
	changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, defaultText='Select Project'):
		assert parent is not None
		super(ProjectMenuButton2, self).__init__(parent)
		self.setObjectName('ProjectMenuButton2')
		self.setText(defaultText)
		self._defaultText = defaultText

		self.menu = ProjectMenu(self, self)
		self.setMenu(self.menu)
		self.menu.project_menu_changed.connect(self.setProject)

	def setProject(self, project, blockSignals=False):
		self.menu.set_project(project, blockSignals=True, setButtonText=False)
		if not project:
			self.setText(self._defaultText)
			self.setIcon(QtGui.QIcon())
		else:
			name = project['name']
			name = _HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

			self.setText(name+' ')
			icon = self.menu._get_icon(project)
			if icon:
				self.setIcon(icon.getQIcon())

		if not blockSignals:
			#self.onChanged(project)
			self.changed.emit(project)
		return project

	def clearProject(self, blockSignals=False):
		self.setProject(None)
		#self.menu.set_project(None, blockSignals=True, setButtonText=False)
		#if not blockSignals:
		#	self.changed.emit({})

	def project(self):
		return self.menu.project()

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.menu.project()

##	def onChanged(self, project):
##		# This is getting called twice in some way
##		self.setText(project.get('name', project['code']))
##		self.changed.emit(project)


def _demo():
	qapp = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	button = ProjectMenuButton2(mainWidget)
	layout.addWidget(button)
	label = QtGui.QLabel('knerten_01 preselected')
	layout.addWidget(label)

	# To set a project programatically, call `button.setProject()` with the project
	# code (not the same as project name; check Qshot if unsure)
	button.setProject({'code': 'solan3',
	                   'id': 1000,
	                   'name': 'Solan og Ludvig 3',},)

	# The `changed` signal is triggered when the user selects a project
	def callback(project):
		if project:
			label.setText(project['name']+' selected')
			assert button.getValue()['id'] == project['id']
		else:
			label.setText('<no project>')

	button.changed.connect(callback)
	clearButton = QtGui.QPushButton('x')
	clearButton.clicked.connect(button.clearProject)
	layout.addWidget(clearButton)
	# Use button.project() to find out what is currently selected.
	#project = button.project()

	mainWidget.show()
	qapp.exec_()


# projectmenu.py,  line 322
#   _demo()
# projectmenu.py,  line 318, in _demo
#   qapp.exec_()
# projectmenu.py,  line 111, in <lambda>
#   callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)
# projectmenu.py,  line 151, in _on_project_selected
#   self.project_menu_changed.emit(project)
# projectmenu.py,  line 289, in onChanged
#   self.changed.emit(project)
# projectmenu.py,  line 311, in callback
#   assert button.getValue()['id'] == project['id']
#


if __name__=='__main__':
	_demo()