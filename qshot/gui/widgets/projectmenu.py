# -*- coding: utf-8-*-

import time
from datetime import datetime
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
import qshot.qt.qthelpers as qth
from qshot.qt import qtwidgets2 as qtw
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader
import qshot.qt.omnibar.constants as constants
import qshot.api.project as api_project
from qshot import loggers


LOG = loggers.getLogger(__name__)

class ProjectMenu(QtGui.QMenu):
	projectMenuChanged = QtCore.pyqtSignal(object)

	def __init__(self, parent, button=None, insertFirst=None):
		LOG.nag('')
		assert parent is not None
		super(ProjectMenu, self).__init__(parent)
		import qshot.api.cache as api_cache # lazy import

		self.setObjectName('ProjectMenu')
		self.setTearOffEnabled(True)
		self.DICT = self.__dict__
		self.button = button
		self._projectX = None

		if button:
			self.button.setMenu(self)
		self.projects = {}

		#if not QtGui.qt5:
		self.omnibar = self._build_omnibar()
		wac = QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		if insertFirst:
			for prj in insertFirst:
				name = prj['name'] or prj['code']
				icon = self._getIcon(prj)
				callback = lambda x, p=prj, ic=icon: self._projectSelected(p, ic)
				ac = qth.makeAction(self, name, callback, icon)
				ac._DATA = prj

		project_cache = api_cache.ProjectCache()
		active_projects = [x for x in project_cache.active_projects
						   if x['code'] and 'delete' not in x['code']
						   and x['code'] not in ('z delete','delete','kill')]

		main_projects = [
			x for x in active_projects
			if (x['project_type'] or '').lower() not in ('commercial', 'design')
		]
		commercials = [
			x for x in active_projects
			if (x['project_type'] or '').lower() in ('commercial', 'design')
		]

		more_projects = project_cache._get_more_projects_hack()
		last_year = project_cache._get_projects_from_lastyear()
		test_projects = project_cache._get_testprojects()
		show_first = project_cache._get_first_projects()

		self.addSeparator()
		self._addProjectActions(self, main_projects, show_first) # dbconfig
		self.addSeparator()

		submenu_commercials = QtGui.QMenu(self)
		submenu_commercials.setTearOffEnabled(True)
		submenu_commercials.setTitle('Commercials')
		self.addMenu(submenu_commercials)
		self._addProjectActions(submenu_commercials, commercials)

		submenu_lastYear = QtGui.QMenu(self)
		submenu_lastYear.setTearOffEnabled(True)
		submenu_lastYear.setTitle('%s-%s' % (datetime.now().year-1,
											 datetime.now().year))
		self.addMenu(submenu_lastYear)
		self._addProjectActions(submenu_lastYear, last_year)
		self.addSeparator()

		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTearOffEnabled(True)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		import qshot.sm
		self._addProjectActions(submenu_old_projects, more_projects)

		testProjectsMenu = QtGui.QMenu(self)
		testProjectsMenu.setTearOffEnabled(True)
		testProjectsMenu.setTitle('Tests')
		self.addMenu(testProjectsMenu)
		self._addProjectActions(testProjectsMenu, test_projects,
								['qshot_test_project', 'big_buck_bunny'])

	def setProject(self, project, blockSignals=True, setButtonText=True):
		if isinstance(project, dict):
			self._projectX = project
		else:
			self._projectX = self.findProject(project)

		LOG.nag(self._projectX['code'])
		if self.button and setButtonText:
			self.button.setText(_projectText(self._projectX)+' ')
			icon = self._getIcon(self._projectX)
			if icon:
				self.button.setIcon(icon.getQIcon())
		return self._projectX

	def project(self):
		return self._projectX

	def clearProject(self, blockSignals=True):
		self._projectX = None

	def findProject(self, project): # 3.0 only
		try:
			import qshot.api.cache as api_cache # lazy import
			return api_cache.ProjectCache().get(project)
		except:
			# probably unittesting and given project doesnt exist. Or it's been
			# renamed or deleted. Doesn't matter
			import qshot.config
			return qshot.config.default_projects['default']

	def _addProjectActions(self, parent, projects, show_first=None):
		def add_action(self, parent, prj):
			name = _projectText(prj)
			if 'year' in prj:
				name += ' (%s)' % prj['year']
			icon = self._getIcon(prj)

			callback = lambda x, p=prj, ic=icon: self._projectSelected(p, ic)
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

	def _getIcon(self, prj):
		icon = api_project.get_project_icon(prj)
		return icon

	def _projectSelected(self, project, icon):
		LOG.debug('Selected %s' % _projectText(project))
		self.setProject(project)
		#if self.button:
		#	name = project['name'].replace('&','&&')
		#	self.button.setText(name+'  ')
		#	if icon:
		#		self.button.setIcon(icon.getQIcon())
		#if isinstance(self.button, ProjectMenuButton2):
		#	# Compatibility hack. cant remember how eaxactly this works, but we'll be
		#	# getting rid of older versions soon, so don't worry 2018-02-14
		#	qshot.RAISE_HELL('Compatibility hack')
		#	self._projectX = project
		self.projectMenuChanged.emit(project)

	def _build_omnibar(self):
		LOG.nag('')
		import qshot.qt.omnibar.omnibar as omnibar
		import qshot.qt.omnibar.loader as loader

		self._omniBarLoader = _DataLoader()
		omnibar = omnibar.Omnibar(self, self._omniBarLoader, autoClose=False)
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(600)

		def somethingSelected(slef, project):
			icon = slef._getIcon(project)
			slef._projectSelected(project, icon)
			slef.hide()

		omnibar.somethingSelected.connect(lambda x: somethingSelected(self, x))
		return omnibar



class _DataLoader(loader.LoaderThread):
	"""Thread to populate the initial entity list"""
	def __init__(self, root='', mask=None, func=None, parent=None):
		super(_DataLoader, self).__init__(func, parent)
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


class ProjectMenuButton2(qtw.PushButton):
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
		self.menu.projectMenuChanged.connect(self.setProject)

	def setProject(self, project, blockSignals=False):
		LOG.debug(str(project))
		project = self.menu.setProject(project, blockSignals=True, setButtonText=False)
		if not project:
			self.setText(self._defaultText)
			self.setIcon(QtGui.QIcon())
		else:
			self.setText(_projectText(project)+' ')
			icon = self.menu._getIcon(project)
			if icon:
				self.setIcon(icon.getQIcon())

		if not blockSignals:
			self.changed.emit(project)
		return project

	def clearProject(self, blockSignals=False):
		LOG.debug('')
		self.menu.clearProject()
		self.setText(self._defaultText)
		self.setIcon(QtGui.QIcon())
		if not blockSignals:
			self.changed.emit({})

	def project(self):
		project = self.menu.project()
		if _projectText(project) != self.text().strip():
			qshot.RAISE_HELL('projectmenu mismatch')
		return project

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.menu.project()
ProjectMenuButton = ProjectMenuButton2

def _projectText(project):
	##_HACK_NAME_OVERRIDES = {
	##	'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
	##	'pelle2': u'Pelle Politibil 2: på Sporet',
	##	'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
	##	'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}
	name = project['name'] or project['code']
	return name.replace('&','&&')



def _demo():
	# The `changed` signal is triggered when the user selects a project
	def callback(label, button, project):
		if project:
			label.setText('Selected ' + _projectText(project))
			assert button.getValue()['id'] == project['id']
		else:
			label.setText('<no project>')

	qapp = QtGui.QApplication([])
	with qtw.Widget() as mainWidget:
		with qtw.VBoxLayout(mainWidget):
			button = ProjectMenuButton2(mainWidget)
			button.changed.connect(lambda prj: callback(label, button, prj))
			#layout.addWidget(button)
			label = qtw.Label(mainWidget)
			#layout.addWidget(label)

			# To set a project programatically, call `button.setProject()` with the project
			# code (not the same as project name; check Qshot if unsure)
			button.setProject({'code': 'kardemommeby',
							   'id': 1008,
							   'name': 'Karde & Momme',})

			qtw.PushButton('Clear',
						   clicked = button.clearProject)
		mainWidget.show()
	qapp.exec_()
if __name__=='__main__':
	_demo()
