# -*- coding: utf-8-*-

import time
from qshot.qt import QtGui, QtCore, Qt
from qshot.loggers2 import getLogger, getLogName
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader
import qshot.qt.omnibar.constants as constants
import qshot.api.project as api_project
from qshot.loggers2 import getLogger, getLogName


LOG = getLogger(getLogName(__file__))

_LOGNAME = getLogName(__file__)
_HACK_NAME_OVERRIDES = {
    'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
    'pelle2': u'Pelle Politibil 2: på Sporet',
    'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
    'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}
SHOW_OLD_PROJECTS = ['elias',
                     'hakkebakke',
                     'knerten4',
                     'knerten_03',
                     'knutsen',
                     'kurt',
                     'kutoppen',
                     'odd',
                     'olsenbanden_2017',
                     'pelle1',
                     'pelle2',
                     'rulletrappen',
                     'tatanka',
                     'solan',
                     'solan2',
                     'solan3',
                     'solan3',
                     'qvisten_archive'
                     ]

class ProjectMenu(QtGui.QMenu):
	#changed = QtCore.pyqtSignal(object)
	project_menu_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, button=None, insertFirst=None):
		LOG.debug('')
		assert parent is not None
		super(ProjectMenu, self).__init__(parent)
		import qshot.api.cache as api_cache # lazy import

		self.setObjectName('ProjectMenu')
		self.setTearOffEnabled(True)
		self.DICT = self.__dict__
		self.button = button
		self._project = None

		if button:
			self.button.setMenu(self)
		self.projects = {}
		self._project = None

		#if not QtGui.qt5:
		self.omnibar = self._build_omnibar()
		wac = QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		if insertFirst:
			for prj in insertFirst:
				name = prj['name'] or prj['code']
				icon = self._get_icon(prj)
				callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)
				ac = qth.makeAction(self, name, callback, icon)
				ac._DATA = prj

		project_cache = api_cache.ProjectCache()
		main_projects = project_cache.active_projects
		main_projects = [x for x in main_projects
						 if x['code'] and 'delete' not in x['code']
		                 and x['code'] not in ('z delete','delete','kill')]
		more_projects = project_cache._get_more_projects_hack(extra_projects=SHOW_OLD_PROJECTS)
		test_projects = project_cache._get_testprojects()

		self.addSeparator()
		self._add_project_actions(self, main_projects,
		                          show_first=['knutsen2', 'knerten5', 'reven', 'kutoppen2']) # dbconfig
		self.addSeparator()

		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTearOffEnabled(True)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		self._add_project_actions(submenu_old_projects, more_projects)
		##                         ['knutsen','solan','solan2','hakkebakke','odd'])

		testProjectsMenu = QtGui.QMenu(self)
		testProjectsMenu.setTearOffEnabled(True)
		testProjectsMenu.setTitle('Tests')
		self.addMenu(testProjectsMenu)
		self._add_project_actions(testProjectsMenu, test_projects)

	def setProject(self, project,  blockSignals=True):
		if isinstance(project, basestring):
			self._project = self.findProject(project)
		else:
			self._project = project
		LOG.nag(self._project['code'])

		name = self._project['name'] or self._project['code']
		name = _HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

		self.button.setText(name+' ')
		icon = self._get_icon(self._project)
		if icon:
			self.button.setIcon(icon.getQIcon())
		return self._project

	def project(self): # 3.0 only
		return self._project

	def findProject(self, projectname): # 3.0 only
		try:
			import qshot.api.cache as api_cache # lazy import
			return api_cache.ProjectCache().get(projectname)
		except:
			# probably unittesting and given project doesnt exist. Or it's been
			# renamed or deleted. Doesn't matter
			import qshot.config
			return qshot.config.default_projects['default']

	def _add_project_actions(self, parent, projects, show_first=None):

		def add_action(self, parent, prj):
			name = prj['name'] or prj['code']
			name = _HACK_NAME_OVERRIDES.get(name, name)
			name = name.replace('&', '&&')
			icon = self._get_icon(prj)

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
		icon = api_project.get_project_icon(prj['code'])
		if not icon:
			prj = self.projects.get(prj['id'], prj)
			icon = qicons.getProjectIcon('project_type', prj['project_type'])
		return icon

	def _on_project_selected(self, project, icon):
		LOG.debug(str(project))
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
		LOG.debug(str(project))
		self._project = project
		if self.button and setButtonText:
			name = project['name']
			name = _HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

			self.button.setText(name+' ')
			icon = self._get_icon(project)
			if icon:
				self.button.setIcon(icon.getQIcon())

	def _build_omnibar(self):
		LOG.nag('')
		import qshot.qt.omnibar.omnibar as omnibar
		import qshot.qt.omnibar.loader as loader

		self._omniBarLoader = DataLoader()
		omnibar = omnibar.Omnibar(self, self._omniBarLoader, autoClose=False)
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(600)

		def somethingSelected(slef, project):
			icon = slef._get_icon(project)
			slef._on_project_selected(project, icon)
			slef.hide()

		omnibar.somethingSelected.connect(lambda x: somethingSelected(self, x))
		return omnibar



class DataLoader(loader.LoaderThread):
	"""Thread to populate the initial entity list"""
	def __init__(self, root='', mask=None, func=None, parent=None):
		super(DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		tm = time.time()
		from qshot import api
		entities = api.execute_query(("SELECT id, code, name, project_type, agency, client, "
		                              "year, technique, status FROM Project"),
		                             query_name = 'q::ProjectMenu DataLoader',
		                             scoped_session=True)

		# bug 37839 - _completer.activated passes string, not data
		self._DATA_HACK = entities

		for ent in entities:
			subject = (ent['name'] or ent['code'])
			item = QtGui.QStandardItem(subject)
			content = str(ent['year']) or ''
			item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(ent, constants.DATA_ROLE)
			item.setData('{project_type}/{technique} - {year}'.format(**ent),
		                 constants.LONG_NAME_ROLE)
			#item.setData('%i <b>%s</b>: %s' % (ent['id'], content, ent['technique']),
			#             constants.LONG_NAME_ROLE)
			#item.setData(self._func, constants.COMMAND_ROLE)

			self._model.appendRow(item)
		LOG.debug('OmniBar QThread got %i in %s' % (len(entities), time.time()-tm))


class ProjectMenuButton(QtGui.QPushButton):
	changed = QtCore.pyqtSignal(dict)
	useGetValue = True
	def __init__(self, parent, insertFirst=None):
		super(ProjectMenuButton, self).__init__(parent)
		self.setText('Select Project')

		self.menu = ProjectMenu(self, self, insertFirst)
		self.menu.project_menu_changed.connect(self.changed)

	def setProject(self, project):
		LOG.debug(str(project))
		return self.menu.setProject(project)

	def project(self):
		return self.menu.project()

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.menu.project()


class ProjectMenuButton2(QtGui.QPushButton):
	"""Same as above, but uses signal from ProjectMenu to change button text"""
	changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, defaultText='Select Project', insertFirst=None):
		assert parent is not None
		super(ProjectMenuButton2, self).__init__(parent)
		LOG.debug('')
		self.setObjectName('ProjectMenuButton2')
		self.setText(defaultText)
		self._defaultText = defaultText

		self.menu = ProjectMenu(self, self, insertFirst)
		self.setMenu(self.menu)
		self.menu.project_menu_changed.connect(self.setProject)

	def setProject(self, project, blockSignals=False):
		LOG.debug(str(project))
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
		LOG.debug('')
		self.setProject(None)

	def project(self):
		return self.menu.project()

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.menu.project()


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
if __name__=='__main__':
	_demo()
