# -*- coding: utf-8-*-
from qshot.qsix import basestring
import time
import datetime as dt
import qshot
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
import qshot.qt.qthelpers as qth
from qshot.qt import qtwidgets2 as qtw
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader
import qshot.qt.omnibar.constants as constants
from qshot import loggers


LOG = loggers.getLogger(__name__)

FUNKY_PROJECTCACHE2 = True
class ProjectMenu(QtGui.QMenu):
	projectMenuChanged = QtCore.pyqtSignal(object)

	def __init__(self, parent, button=None, insertFirst=None):
		LOG.nag('')
		assert parent is not None
		super(ProjectMenu, self).__init__(parent)
		import qshot.api.cache as api_cache # lazy import

		self.setObjectName('ProjectMenu')
		self.setTearOffEnabled(True)
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		self.button = button
		self.selectedProject = None
		self.projectCache = api.ProjectCache2()
		insertFirst = insertFirst or []

		if button:
			self.button.setMenu(self)
		self.projects = {}

		#if not QtGui.qt5:
		self.omnibar = self._buildOmniBar()
		wac = QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

##		insertFirst = []
##
##		if insertFirst:
##			for prj in insertFirst:
##				name = prj['name'] or prj['code']
##				icon = self._getIcon(prj)
##				callback = lambda x, p=prj, ic=icon: self._projectSelected(p, ic)
##				ac = qth.makeAction(self, name, callback, icon)
##				ac._DATA = prj

		projectcache = api_cache.ProjectCache2()
##		allProjects = {}
		topMenu = []
		topMenuFirst = []
		withCustomSubmenu = {}
		lastYear = []
		oldProjects = []
		testProjects = []
		thisYear = dt.datetime.now().year
		remaining = []
		for p in projectcache._all:
			year = (p.year or 0)
			if getattr(p, 'submenu', None):
				if p.submenu == 'Old Projects':
					oldProjects.append(p)
				elif p.submenu=='Test Projects':
					testProjects.append(p)
				withCustomSubmenu.setdefault(p.submenu, [])
				withCustomSubmenu[p.submenu].append(p)
			elif getattr(p, 'show_first_in_projectmenu', False):
				topMenuFirst.append(p)
			elif p in projectcache.active_projects:
				if str(p['project_type']).lower() in ('commercial', 'design'):
					lastYear.append(p)
				else:
					topMenu.append(p)
			elif year >= thisYear-1:
				lastYear.append(p)
			else:
				remaining.append(p)


		sortProjects = lambda projects: \
			sorted(projects, key=lambda x: (x.name or x.code).lower())

		TOPlEVELpROJECTS = sortProjects(topMenuFirst) + [''] + sortProjects(topMenu)
		self._addProjectActions(self, TOPlEVELpROJECTS, showYear=False)
		self.addSeparator()

		def makeMenu(label, projects, showYear=True):
			subMenu = QtGui.QMenu(self)
			subMenu.setTearOffEnabled(True)
			subMenu.setTitle(label)
			self.addMenu(subMenu)
			self._addProjectActions(subMenu, sortProjects(projects), showYear)

		makeMenu('Short Form', withCustomSubmenu.pop('Short Form', []))
		makeMenu('%s-%s' % (thisYear-1, thisYear),
		         sortProjects(lastYear))

		self.addSeparator()
		for label, projects in withCustomSubmenu.items():
			makeMenu(label, projects, showYear=True)

		self.addSeparator()
		#makeMenu('Old Projects', oldProjects)
		#makeMenu('Test', testProjects)
		# makeMenu('Everything Else', remaining) haha, no way!

	def setProject(self, project, blockSignals=True, setButtonText=True):
		if isinstance(project, dict):
			self.selectedProject = project
		else:
			self.selectedProject = self.findProject(project)

		LOG.nag(self.selectedProject['code'])
		if self.button and setButtonText:
			self.button.setText(_projectText(self.selectedProject)+' ')
			icon = self._getIcon(self.selectedProject)
			if icon:
				self.button.setIcon(icon.getQIcon())
		return self.selectedProject

	def project(self):
		return self.selectedProject

	def clearProject(self, blockSignals=True):
		self.selectedProject = None

	def findProject(self, project): # 3.0 only
		try:
			import qshot.api.cache as api_cache # lazy import
			return api_cache.ProjectCache().get(project)
		except:
			# probably unittesting and given project doesnt exist. Or it's been
			# renamed or deleted. Doesn't matter
			import qshot.config
			return qshot.config.default_projects['default']

	def _addProjectActions(self, parent, projects, showYear=True):
		#projects = sorted(projects, key=lambda pr: (pr.name or pr.code).lower())
		#if showFirst and not isinstance(showFirst[0], basestring):
		#	showFirst = [pr.code for pr in showFirst]

		def add_action(self, parent, prj):
			name = _projectText(prj)
			if showYear and prj.year:
				name += ' (%s)' % prj['year']
			icon = self._getIcon(prj)

			callback = lambda x, p=prj, ic=icon: self._projectSelected(p, ic)
			ac = qth.makeAction(parent, name, callback, icon)
			ac._DATA = prj
			return ac
		for prj in projects:
			if not prj:
				parent.addSeparator()
			else:
				ac = add_action(self, parent, prj)

	def _getIcon(self, prj):
		icon = api.project.get_project_icon(prj)
		return icon

	def _projectSelected(self, project, icon):
		LOG.debug('Selected %s' % _projectText(project))
		self.setProject(project)
		self.projectMenuChanged.emit(project)

	def _buildOmniBar(self):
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

	def showEvent(self, e):
		self.omnibar.setFocus()
		super(ProjectMenu, self).showEvent(e)


class _DataLoader(loader.LoaderThread):
	"""Thread to populate the initial entity list"""

	def __init__(self, root='', mask=None, func=None, parent=None):
		super(_DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask

	def setModel(self, model):
		self._model = model

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		tm = time.time()
		entities = api.ProjectCache2.all()

		# bug 37839 - _completer.activated passes string, not data
		self._DATA_HACK = entities

		for ent in entities:
			subject = (ent['name'] or ent['code'])
			item = QtGui.QStandardItem(subject)
			item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(ent, constants.DATA_ROLE)
			item.setData('{project_type}/{technique} - {year}'.format(**ent),
		                 constants.LONG_NAME_ROLE)

			self._model.appendRow(item)
		LOG.debug('OmniBar QThread got %i in %s' % (len(entities), time.time()-tm))


class ProjectMenuButton(qtw.PushButton):
	changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, defaultText='Select Project', insertFirst=None):
		assert parent is not None
		super(ProjectMenuButton, self).__init__(parent)
		LOG.debug('')
		self.setObjectName('ProjectMenuButton')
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

def _projectText(project):
	name = project['name'] or project['code']
	return name.replace('&','&&')
ProjectMenuButton2 = ProjectMenuButton # QLaunch expects this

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
			button = ProjectMenuButton(mainWidget)
			button.changed.connect(lambda prj: callback(label, button, prj))
			label = qtw.Label(mainWidget)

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
