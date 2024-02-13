# -*- coding: utf-8-*-
import os, sys, time
import datetime as dt
import qshot
from qshot import api
from qshot import icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
import qshot.qt.qthelpers as qth
from qshot.qt import qtwidgets2 as qtw
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader
import qshot.qt.omnibar.constants as constants
from qshot import loggers
from qshot.config.projects import project_departments, project_types

LOG = loggers.getLogger(__name__)
START_YEAR = 2023
CURRENT_YEAR = dt.date.today().year

_NEW_MAX_DAYS = 14
_UPDATED_MAX_DAYS = 2

class IconCache(qshot.sdict):
	_shared_state = {}
	def __init__(self):
		self.__dict__ = self._shared_state

class NicelySortedProjects(object):
	_departments = None

	def __init__(self):
		from qshot.api import cache as api_cache # lazy import
		self.projects = api_cache.ProjectCache._all
		self.alphabetized_active = {}
		self.alphabetized_inactive = {}
		self.alphabetized_all = {}

		if not self.__class__._departments:
			self.__class__._departments = project_departments()
		self._departments_by_key = {dep['value']: dep for dep in self._departments}
		projects_sorted = self._initialSort()

		today = dt.date.today()
		active, inactive, new, updated = [], [], [], []
		for p in self.projects:
			if p.status=='Active':
				active.append(p)
			else:
				inactive.append(p)
			if '-sqlite' not in sys.argv and '-sqlite_file' not in sys.argv:
				# cant sort by date. Deal with it later...
				if p.created_at and (today - p.created_at.date()).days <= _NEW_MAX_DAYS:
					new.append(p)
				elif p.updated_at and (today - p.updated_at.date()).days <= _UPDATED_MAX_DAYS:
					updated.append(p)
		self.new_projects = sorted(new, key=lambda x: (x.created_at), reverse=True)
		self.updated_projects = sorted(updated, key=lambda x: (x.updated_at), reverse=True)

		self.ordered = [
			(None, projects_sorted.pop('top1')),
			(None, None), # separator
			(None, projects_sorted.pop('top2')),
			(None, None), # separator
		]
		if self.new_projects or self.updated_projects:
			if self.new_projects:
				self.ordered.append(('New Projects', self.new_projects))
			if self.updated_projects:
				self.ordered.append(('Updated Projects', self.updated_projects))
			self.ordered.append((None, None)) # separator

		for dep in sorted(self._departments_by_key.values(), key=lambda x: x['order']):
			depname = dep['label']#
			if depname in ('Xtnd', ):
				xtnd_projects = projects_sorted.pop(depname)
				active_projects   = sorted(
					[p for p in xtnd_projects if p.status=='Active'],
					key=lambda x: (x.name or x.code)
				)
				inactive_projects = sorted(
					[p for p in xtnd_projects if p.status!='Active'],
					key=lambda x: (x.name or x.code)
				)

				self.ordered.append((depname + ' Active Projects', active_projects))
				self.ordered.append((depname + ' Inactive (2023)', inactive_projects))

			elif depname in projects_sorted:
				projects = projects_sorted.pop(depname)
				projects2 = self.active_inactive_sort(projects)
				self.ordered.append((depname, projects2))

		self.ordered.append((None, None)) # separator

		for label in sorted(projects_sorted.keys()):
			if label not in ('Test Projects', 'Old Projects'):
				projects = projects_sorted[label]
				self.ordered.append((label, projects))

		self.ordered.append((None, None)) # separator
		self.ordered.append(('Old Projects', projects_sorted.pop('Old Projects')))
		self.ordered.append(('Test Projects', projects_sorted.pop('Test Projects')))

		for projects, targetlist, split in (
			(active, self.alphabetized_active, False),
			(inactive, self.alphabetized_inactive, True)
			):
			for p in projects:
				name   = (p.name or p.code or 'ZZZZ').upper()
				letter = (p.name or p.code or 'ZZZZ')[0].upper()
				if split:
					if name.startswith('SOLAN'):
						letter = 'So'
					elif letter=='S':
						if name[1] in list('PQRSTUVWYYZ'):
							letter = 'St-Sz'
						else:
							letter = 'Sa-Sn'
					elif letter=='K':
						if name[1] in list('NOPQRSTUVWXYZ'):
							letter = 'Kn-Kz'
						else:
							letter = 'Ka-Km'
				targetlist.setdefault(letter, [])
				targetlist[letter].append(p)

				self.alphabetized_all.setdefault(letter, [])
				self.alphabetized_all[letter].append(p)

	def _initialSort(self):
		ERRORS = []
		projects_sorted = {
			'top1': [],
			'top2': [],
			'errors': [],
			'Old Projects': [],
			'Test Projects': [],
		}
		projects_sorted.update({dep['label']: [] for dep in self._departments})

		for p in self.projects:
			subMenu = getattr(p, 'submenu', '') or ''

			if subMenu in ('Qore', 'Short Form', 'Xtnd'):
				subMenu = ''

			if subMenu == 'Old Projects':
				projects_sorted['Old Projects'].append(p)
			elif subMenu == 'Test Projects':
				projects_sorted['Test Projects'].append(p)
			elif subMenu:
				projects_sorted.setdefault(p.submenu, [])
				projects_sorted[p.submenu].append(p)
			elif getattr(p, 'show_first_in_projectmenu', False):
				projects_sorted['top1'].append(p)

			elif getattr(p, 'show_in_main_projectmenu', False) or os.getenv('QSHOT_SQLITE'):
				projects_sorted['top2'].append(p)

			else:
				if (p.year or 1900) >= START_YEAR or (p.status or '').lower() == 'active':
					try:
						deptname = (
							self._departments_by_key.get(p.department, {})
							.get('label', 'Drift')
						)
						projects_sorted[deptname].append(p)
					except:
						ERRORS.append(p)
		if ERRORS:
			qshot.RAISE_HELL('ProjectMenu errors')

		return projects_sorted

	def active_inactive_sort(self, projects):
		projects = sorted(projects, key=lambda x: (x.name or x.code).lower())
		active = []
		inactive = []
		for p in projects:
			if p.status == 'Active':
				active.append(p)
			else:
				inactive.append(p)
		return active + [None] + inactive


FUNKY_PROJECTCACHE2 = True
class ProjectMenu(QtGui.QMenu):
	projectMenuChanged = QtCore.pyqtSignal(object)
	_projectTypes = project_types(as_dict=True)

	def __init__(self, parent, button=None, insertFirst=None, objectName='ProjectMenu'):
		LOG.debug('Build ProjectMenu')
		assert parent is not None
		super(ProjectMenu, self).__init__(parent)
		if qshot.DEBUGMODE: self.DICT = self.__dict__

		self.setObjectName(objectName)
		self.setTearOffEnabled(True)
		self.button = button
		self._icons = IconCache()

		if button:
			self.button.setMenu(self)

		insertFirst = insertFirst or []
		self.projectlist = NicelySortedProjects()
		self.selectedProject = None

		self.omnibar = self._buildOmniBar()
		wac = QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		if insertFirst:
			self._addProjectActions(self, insertFirst)
			self.addSeparator()


		for label, projects in self.projectlist.ordered:
			if label in ('alphabetized', 'error'):
				continue
			if not label and not projects:
				self.addSeparator()
			elif not label:
				self._addProjectActions(self, projects, showYear=False)
			elif projects:
				subMenu = ProjectSubMenu(
					self, label, projects, self.button, showYear=True
				)
				self.addMenu(subMenu)
				subMenu.projectMenuChanged.connect(self._projectSelected)
		self.addSeparator()

		for label, alphabetized in (
			('All',        self.projectlist.alphabetized_all),
			('All Active', self.projectlist.alphabetized_active)
			):
			bolle = QtGui.QMenu(label, self)
			self.addMenu(bolle)
			for letter in sorted(alphabetized.keys()):
				projects = alphabetized[letter]
				letterSubMenu = ProjectSubMenu(
					bolle, letter, projects, self.button, showYear=True
				)
				letterSubMenu.projectMenuChanged.connect(self._projectSelected)
				bolle.addMenu(letterSubMenu)


	def setProject(self, project, blockSignals=True, setButtonText=True):
		if isinstance(project, dict):
			self.selectedProject = project
		else:
			self.selectedProject = self.findProject(project)

		if self.button and setButtonText:
			self.button.setText(_projectText(self.selectedProject)+' ')
			icon = self._getIcon(self.selectedProject)
			if icon:
				self.button.setIcon(icon)
		return self.selectedProject

	def project(self):
		return self.selectedProject

	def clearProject(self, blockSignals=True):
		self.selectedProject = None

	def findProject(self, project): # 3.0 only
		try:
			from qshot.api import cache as api_cache # lazy import
			return api_cache.ProjectCache.get(project)
		except:
			# probably unittesting and given project doesnt exist. Or it's been
			# renamed or deleted. Doesn't matter
			import qshot.config
			return qshot.config.default_projects['default']

	def _addProjectActions(self, parent, projects, showYear=False, forceShowYear=False):
		# type: (QtGui.QMenu, list[qshot.api.ProjectEntity], bool, bool) -> None
		tm = time.time()
		def add_action(self, parent, prj):
			name = _projectText(prj)
			if prj['year'] and (forceShowYear or (showYear and prj['year'] != CURRENT_YEAR)):
				name += ' ({year})'.format(**prj)
			icon = self._getIcon(prj)

			callback = lambda x, p=prj, ic=icon: self._projectSelected(p, ic)
			ac = qth.makeAction(parent, name, callback, icon)
			ac._DATA = prj
			return ac
		for prj in projects:
			if not prj:
				parent.addSeparator()
			else:
				add_action(self, parent, prj)
		LOG.info(
			"Added {} actions to menu '{}' in {:.1f} seconds"
			.format(len(projects), parent.title(), time.time()-tm)
		)

	def _getIcon(self, prj):
		# move up to NicelySortedProjects
		if prj['code']=='qvisten_assets':
			return None

		try:
			icon =  api.project.get_project_icon(prj)
			if icon in self._icons:
				return self._icons[icon]
			else:
				if not icon:
					if prj['department']==2: # drama
						icon = qicons.Icon(self._projectTypes['Short Film']['icon'])
					elif prj['department']==2: # xtnd
						icon = qicons.Icon(self._projectTypes['Commercial']['icon'])
					elif prj['department']==1: # drift
						icon = qicons.Icon(self._projectTypes['Qvisten']['icon'])
					else:
						icon = qicons.Icon(self._projectTypes['Web/App']['icon'])
				icon = icon.QIcon
				self._icons[icon] = icon
				return icon
		except:
			qshot.report_exception()

	def _projectSelected(self, project, icon):
		LOG.debug('Selected %s' % _projectText(project))
		self.setProject(project)
		self.projectMenuChanged.emit(project)

	def _buildOmniBar(self):
		# Same code in qshot.gui.widgets.loginWidget, qshot.gui.widgets.projectmenu
		tm = time.time()
		self._omniBarLoader = _DataLoader()
		bar = omnibar.Omnibar(self, self._omniBarLoader, autoClose=False)
		bar._view.setMinimumWidth(250)
		bar._view.setMaximumHeight(600)

		def somethingSelected(slef, project):
			icon = slef._getIcon(project)
			slef._projectSelected(project, icon)
			slef.hide()

		bar.somethingSelected.connect(lambda x: somethingSelected(self, x))
		LOG.nag('Built OmniBar in {:.1f} seconds'.format(time.time()-tm))
		return bar

	def showEvent(self, e):
		self.omnibar.setFocus()
		super(ProjectMenu, self).showEvent(e)



class ProjectSubMenu(ProjectMenu):
	projectMenuChanged = QtCore.pyqtSignal(object, object)

	def __init__(self, parent, title, projects, button, showYear=False, forceShowYear=False):
		QtGui.QMenu.__init__(self, parent)
		self.setTearOffEnabled(True)
		self.setTitle(title)
		self._projects = projects
		self._showYear = showYear
		self._forceShowYear = forceShowYear
		self._built = False
		self._icons = IconCache()
		self.button = button

	def showEvent(self, event):
		if not self._built:
			self._addProjectActions(
				self, self._projects, self._showYear, self._forceShowYear
			)
			self._built = True

	def _projectSelected(self, project, icon):
		self.projectMenuChanged.emit(project, icon)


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
		entities = api.ProjectCache.all()

		# bug 37839 - _completer.activated passes string, not data
		self._DATA_HACK = entities

		for ent in entities:
			subject = (ent['name'] or ent['code'])
			item = QtGui.QStandardItem(subject)
			item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(ent, constants.DATA_ROLE)
			item.setData(
				'{project_type}/{technique} - {year}'.format(**ent), constants.LONG_NAME_ROLE
			)
			self._model.appendRow(item)
		LOG.nag('OmniBar QThread got %i projects in %s' % (len(entities), time.time()-tm))


class ProjectMenuButton(qtw.PushButton):
	changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, defaultText='Select Project', insertFirst=None):
		assert parent is not None
		super(ProjectMenuButton, self).__init__(parent)
		self.setObjectName('ProjectMenuButton')
		self.setText(defaultText)
		self._defaultText = defaultText
		tm = time.time()
		self.menu = ProjectMenu(self, self, insertFirst)
		LOG.nag('ProjectMenuButton: Built menu in {:1f} seconds'.format(time.time()-tm))

		self.setMenu(self.menu)
		self.menu.projectMenuChanged.connect(self.setProject)

	def setProject(self, project, blockSignals=False):
		LOG.nag('Set project: %s' % project)
		project = self.menu.setProject(project, blockSignals=True, setButtonText=False)
		if not project:
			self.setText(self._defaultText)
			self.setIcon(QtGui.QIcon())
		else:
			self.setText(_projectText(project)+' ')
			icon = self.menu._getIcon(project)
			if icon:
				self.setIcon(icon)

		if not blockSignals:
			self.changed.emit(project)
		return project

	def clearProject(self, blockSignals=False):
		LOG.nag('')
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
	api.find('Project', code='foo')

	tm = time.time()
	qapp = QtGui.QApplication([])
	with qtw.Widget() as mainWidget:
		with qtw.VBoxLayout(mainWidget):
			button = ProjectMenuButton(mainWidget)
			button.changed.connect(lambda prj: callback(label, button, prj))
			label = qtw.Label(mainWidget)

			# To set a project programatically, call `button.setProject()` with the
			# project code (not the same as project name; check Qshot if unsure)
			button.setProject(
				{'code': 'kardemommeby', 'id': 1008, 'name': 'Karde & Momme'}
			)
			qtw.PushButton('Clear', clicked = button.clearProject)
		mainWidget.show()
	print('Built ProjectMenu in {:.1f} seconds'.format(time.time()-tm))
	qapp.exec_()
if __name__=='__main__':
	_demo()
