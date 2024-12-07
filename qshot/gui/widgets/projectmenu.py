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
if qshot.TYPE_CHECKING:
	from qshot.api import ProjectEntity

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
		# Get list of all Project entities
		self.projects = api.cache.ProjectCache()._all

		self.alphabetized_active = {}
		self.alphabetized_inactive = {}
		self.alphabetized_all = {}

		# Initialize departments if not already set
		if not self.__class__._departments:
			self.__class__._departments = project_departments()
		#{1: {'label': 'Drift', 'order': 4, 'value': 1},
		# 2: {'label': 'Drama', 'order': 1, 'value': 2},
		# 3: {'label': 'Xtnd', 'order': 2, 'value': 3},
		# 4: {'label': 'Games', 'order': 3, 'value': 4}}
		self._departments_by_key = {dep['value']: dep for dep in self._departments}
		projects_sorted = self._initialSort()

		today = dt.date.today()
		active, inactive, new, updated = [], [], [], []
		for p in self.projects:
			# Classify projects as active or inactive based on their status
			if p.status == 'Active':
				active.append(p)
			else:
				inactive.append(p)

			# Skip sorting by date if running with SqLite
			if '-sqlite' not in sys.argv and '-sqlite_file' not in sys.argv:
				if p.created_at and (today - p.created_at.date()).days <= _NEW_MAX_DAYS:
					new.append(p)
				elif p.updated_at and (today - p.updated_at.date()).days <= _UPDATED_MAX_DAYS:
					updated.append(p)

		# Sort new and updated projects by their creation or update date, in descending order
		self.new_projects = sorted(new, key=lambda x: (x.created_at), reverse=True)
		self.updated_projects = sorted(updated, key=lambda x: (x.updated_at), reverse=True)

		# Initialize ordered list with top-level projects and separators
		self.ordered = [
			(None, projects_sorted.pop('top1')),
			(None, None), # separator
			(None, projects_sorted.pop('top2')),
			(None, None), # separator
		]

		# Append new and updated projects to the ordered list if they exist
		if self.new_projects or self.updated_projects:
			if self.new_projects:
				self.ordered.append(('New Projects', self.new_projects))
			if self.updated_projects:
				self.ordered.append(('Updated Projects', self.updated_projects))
			self.ordered.append((None, None))  # Separator

		# Sort projects by department and append to the ordered list
		for dep in sorted(self._departments_by_key.values(), key=lambda x: x['order']):
			depname = dep['label']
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

		self.ordered.append((None, None))  # Separator

		# Append remaining unsorted projects to the ordered list
		for label in sorted(projects_sorted.keys()):
			if label not in ('Test Projects', 'Old Projects'):
				projects = projects_sorted[label]
				self.ordered.append((label, projects))

		self.ordered.append((None, None))  # Separator
		self.ordered.append(('Old Projects', projects_sorted.pop('Old Projects')))
		self.ordered.append(('Test Projects', projects_sorted.pop('Test Projects')))

		# Alphabetize and categorize active and inactive projects
		for projects, targetlist, split in (
			(active, self.alphabetized_active, False),
			(inactive, self.alphabetized_inactive, True)
			):
			for p in projects:
				name = (p.name or p.code or 'ZZZZ').upper()
				letter = (p.name or p.code or 'ZZZZ')[0].upper()
				if split:
					if name.startswith('SOLAN'):
						letter = 'So'
					elif letter == 'S':
						if name[1] in list('PQRSTUVWYYZ'):
							letter = 'St-Sz'
						else:
							letter = 'Sa-Sn'
					elif letter == 'K':
						if name[1] in list('NOPQRSTUVWXYZ'):
							letter = 'Kn-Kz'
						else:
							letter = 'Ka-Km'
				targetlist.setdefault(letter, [])
				targetlist[letter].append(p)

				self.alphabetized_all.setdefault(letter, [])
				self.alphabetized_all[letter].append(p)

	def _initialSort(self):
		"""
		Sorts the list of projects into predefined categories based on project attributes.

		This method categorizes projects into several predefined categories such as
		'top1', 'top2', 'Old Projects', 'Test Projects', and department-based categories.
		Projects are sorted based on attributes like `submenu`, `show_first_in_projectmenu`,
		and `show_in_main_projectmenu`. It also handles exceptions where sorting may fail,
		collecting those projects into an error list.

		Returns:
			dict: A dict where keys are category labels (e.g., 'top1', 'Drift') and
				  values are lists of projects sorted into those categories.
		"""
		# type: () -> dict[str, ProjectEntity]
		ERRORS = []
		projects_sorted = {
			'top1': [],
			'top2': [],
			'errors': [],
			'Old Projects': [],
			'Test Projects': [],
		}
		# Add departments as keys to the sorted projects dict
		projects_sorted.update({dep['label']: [] for dep in self._departments})

		# Iterate over each project to categorize them
		for p in self.projects:
			subMenu = getattr(p, 'submenu', '') or ''  # Get submenu attribute, default to empty string if not found

			# Reset submenu for specific categories
			if subMenu in ('Qore', 'Short Form', 'Xtnd'):
				subMenu = ''

			# Categorize project into Old Projects, Test Projects, or by submenu
			if subMenu == 'Old Projects':
				projects_sorted['Old Projects'].append(p)
			elif subMenu == 'Test Projects':
				projects_sorted['Test Projects'].append(p)
			elif subMenu:
				projects_sorted.setdefault(p.submenu, [])
				projects_sorted[p.submenu].append(p)
			elif getattr(p, 'show_first_in_projectmenu', False):
				# Projects flagged to appear first in the project menu
				projects_sorted['top1'].append(p)
			elif getattr(p, 'show_in_main_projectmenu', False) or os.getenv('QSHOT_SQLITE'):
				# Projects flagged to appear in the main project menu or when running with SqLite
				projects_sorted['top2'].append(p)
			else:
				# Default sorting into department categories or into the 'Drift' category if department lookup fails
				if (p.year or 1900) >= START_YEAR or (p.status or '').lower() == 'active':
					try:
						deptname = (
							self._departments_by_key.get(p.department, {})
							.get('label', 'Drift')  # Default to 'Drift' if department label is not found
						)
						projects_sorted[deptname].append(p)
					except:
						ERRORS.append(p)  # Capture projects that cause sorting errors

		if ERRORS:
			# Raise an alert if there were errors during sorting
			qshot.RAISE_HELL('ProjectMenu errors')

		return projects_sorted


	def active_inactive_sort(self, projects):
		"""Sort projects alphabetically by name or code"""
		projects = sorted(projects, key=lambda x: (x.name or x.code).lower())
		active = []
		inactive = []
		for p in projects:
			# Separate active and inactive projects
			if p.status == 'Active':
				active.append(p)
			else:
				inactive.append(p)
		return active + [None] + inactive

class ProjectMenu(QtGui.QMenu):
	"""
	A custom project menu that displays projects sorted into categories, with support
	for project selection, icons, and an omnibar search feature.

	Attributes:
		projectMenuChanged (pyqtSignal): Signal emitted when a project is selected.
		_projectTypes (dict): Dict of project types for determining icons.
	"""

	projectMenuChanged = QtCore.pyqtSignal(object)
	_projectTypes = project_types(as_dict=True)

	def __init__(self, parent, button=None, insertFirst=None, objectName='ProjectMenu'):
		"""
		Initializes the ProjectMenu with a parent widget, optional button, and initial
		projects to insert.

		Args:
			parent (QtGui.QWidget): The parent widget.
			button (QtGui.QPushButton, optional): A button that will trigger this menu.
			insertFirst (list, optional): Initial projects to insert into the menu.
			objectName (str, optional): The object name for the menu.
		"""
		LOG.debug('Build ProjectMenu')
		assert parent is not None
		super(ProjectMenu, self).__init__(parent)
		if qshot.DEBUGMODE: self.DICT = self.__dict__

		self.setObjectName(objectName)
		self.setTearOffEnabled(True)
		self.button = button
		self._icons = IconCache()

		# Set the menu to the button if the button is provided
		if button:
			self.button.setMenu(self)

		insertFirst = insertFirst or []
		self.projectlist = NicelySortedProjects()
		self.selectedProject = None

		# Build the omnibar for project search and add it to the menu
		self.omnibar = self._buildOmniBar()
		wac = QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		# Add initial projects to the menu if provided
		if insertFirst:
			self._addProjectActions(self, insertFirst)
			self.addSeparator()

		# Add ordered projects and submenus to the menu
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

		# Add alphabetized project lists to the menu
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
		"""
		Sets the selected project and updates the button text and icon.

		Args:
			project (ProjectEntity, dict or str): The project dict or project name.
			blockSignals (bool, optional): Whether to block signals during the update.
			setButtonText (bool, optional): Whether to update the button text.

		Returns:
			ProjectEntity: The selected project.
		"""
		if isinstance(project, dict):
			self.selectedProject = project
		else:
			self.selectedProject = self.findProject(project)

		if self.button and setButtonText:
			self.button.setText(_projectText(self.selectedProject)+' ')
			icon = self._getIcon(self.selectedProject)
			if icon:
				self.button.setIcon(icon)
			setProjectToolTip(self.button, project)
		return self.selectedProject

	def project(self):
		"""
		Returns the currently selected project."""
		return self.selectedProject

	def clearProject(self, blockSignals=True):
		"""
		Clears the currently selected project.

		Args:
			blockSignals (bool, optional): Whether to block signals during the update.
		"""
		self.selectedProject = None

	def findProject(self, project): # 3.0 only
		"""
		Finds a project by its name or ID.

		Args:
			project (str): The project name or ID.

		Returns:
			ProjectEntity: The found project, or a default project if not found.
		"""
		try:
			return api.cache.ProjectCache.get(project)
		except:
			# Return a default project if the given project doesn't exist,
			# has been renamed, or deleted. This usually happens during unittesting.
			import qshot.config
			return qshot.config.default_projects['default']

	def _addProjectActions(self, parent, projects, showYear=False, forceShowYear=False):
		# type: (QtGui.QMenu, list[ProjectEntity], bool, bool) -> None
		"""
		Adds project actions to the menu.

		Args:
			parent (QtGui.QMenu): The parent menu to which the actions will be added.
			projects (list[ProjectEntity]): The list of projects to add.
			showYear (bool, optional): Whether to show the project year. Default False.
			forceShowYear (bool, optional): Whether to force showing the project year. Default False.
		"""
		tm = time.time()

		# Inner function to add an action for a specific project
		def add_action(self, parent, prj):
			name = _projectText(prj)
			if prj['year'] and (forceShowYear or (showYear and prj['year'] != CURRENT_YEAR)):
				name += ' ({year})'.format(**prj)
			icon = self._getIcon(prj)

			callback = lambda x, p=prj, ic=icon: self._projectSelected(p, ic)
			ac = qth.makeAction(parent, name, callback, icon)
			ac._DATA = prj
			return ac

		# Add actions for each project or add a separator if the project is None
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
		"""
		Gets the icon for a project based on its type and department.
		Returns QIcon, or None if no icon is found.
		"""
		# move up to NicelySortedProjects
		if prj['code']=='qvisten_assets':
			return None

		try:
			icon = api.project.get_project_icon(prj)
			if icon in self._icons:
				return self._icons[icon]
			else:
				# Determine the icon based on the project department if no specific icon is found
				department = prj.get('department')
				if not icon:
					if department==2: # drama
						icon = qicons.Icon(self._projectTypes['Short Film']['icon'])
					elif department==2: # xtnd
						icon = qicons.Icon(self._projectTypes['Commercial']['icon'])
					elif department==1: # drift
						icon = qicons.Icon(self._projectTypes['Qvisten']['icon'])
					else:
						icon = qicons.Icon(self._projectTypes['Web/App']['icon'])
				icon = icon.QIcon
				self._icons[icon] = icon
				return icon
		except:
			qshot.report_exception()

	def _projectSelected(self, project, icon):
		# type: (ProjectEntity, QtGui.QIcon) -> None
		"""
		Handles the selection of a project from the menu, by calling `self.setProject`
		and emitting `self.projectMenuChanged`.
		"""
		LOG.debug('Selected %s' % _projectText(project))
		self.setProject(project)
		self.projectMenuChanged.emit(project)

	def _buildOmniBar(self):
		"""
		Builds the omnibar widget for searching and selecting projects
		"""
		# Similar code is used in other parts of the application (loginWidget, projectmenu)
		tm = time.time()
		self._omniBarLoader = _DataLoader()
		bar = omnibar.Omnibar(self, self._omniBarLoader, autoClose=False)
		bar._view.setMinimumWidth(250)
		bar._view.setMaximumHeight(600)

		# Connect the selection signal to the project selection handler
		def somethingSelected(slef, project):
			icon = slef._getIcon(project)
			slef._projectSelected(project, icon)
			slef.hide()

		bar.somethingSelected.connect(lambda x: somethingSelected(self, x))
		LOG.nag('Built OmniBar in {:.1f} seconds'.format(time.time()-tm))
		return bar

	def showEvent(self, e):
		"""
		Overrides the showEvent to set focus on the omnibar when the menu is shown.
		"""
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
			self.setToolTip('')
		else:
			self.setText(_projectText(project)+' ')
			icon = self.menu._getIcon(project)
			if icon:
				self.setIcon(icon)
			setProjectToolTip(self, project)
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

@qshot.catch_errors
def setProjectToolTip(widget, project):
	try:
		widget.setToolTip("""
		<table style=color:white>
			<tr><td><b>Year:</b></td>          <td>{year}</td></tr>
			<tr><td><b>Description:</b>        </td><td>{description}</td></tr>
			<tr><td><b>Database Id:</b></td>   <td>{id}</td></tr>
			<tr><td><b>24/7 Id:</b></td>       <td>{tb}</td></tr>
			<tr><td><b>Status:</b></td>        <td>{status}</td></tr>
			<tr><td><b>Project Type:</b></td>  <td>{project_type}</td></tr>
			<tr><td><b>Technique:</b></td>     <td>{technique}</td></tr>
			<tr><td><b>Tags:</b></td>          <td>{tag_str}</td></tr>
			<tr><td><b>Fps:</b>                </td><td>{fps}</td></tr>
			<tr><td><b>Resolution:</b>         </td><td>{resolution}</td></tr>
		</table>""".format(**project))
	except:
		widget.setToolTip('')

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
