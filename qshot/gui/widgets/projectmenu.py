# -*- coding: utf-8-*-

import time
from qshot.qt import QtGui,QtCore,Qt
from qshot.loggers import register_logger, get_logname
import qshot.api.cache as api_cache
import qshot.qt.qthelpers as qth
from qshot.gui.datatypes.project import get_icon
_LOGNAME = get_logname(__file__)

class ProjectMenu(QtGui.QMenu):
	changed = QtCore.pyqtSignal(dict)
	project_menu_changed = QtCore.pyqtSignal(dict)
	__debug = register_logger(_LOGNAME+'.ProjectButtonMenu').debug


	_HACK_NAME_OVERRIDES = {
	    'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
	    'pelle2': u'Pelle Politibil 2: på Sporet',
	    'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
	    'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}

	def __init__(self, parent=None, button=None):
		super(ProjectMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.DICT = self.__dict__
		self.button = button
		self._project = None
		if button:
			self.button.setMenu(self)
		self.projects = {}

		self.omnibar = self._build_omnibar()
		wac=QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		project_cache = api_cache.ProjectCache()
		projects1 = project_cache.active_projects
		projects2 = project_cache._more_projects_hack

		main_projects = []
		more_projects = []
		show_last = []
		for p in projects1:
			if p['code'] in ('knutsen',
			                 'rulletrappen',
			                 #'kongsberg_uae',
			                 #'kongsberg_dc',
			                 'hakkebakke',
			                 #'solan2_animatic35',
			                 #'solan2_animatic4',
			                 'solan2'):
				main_projects.append(p)
			else:
				more_projects.append(p)

##		for p in projects2:
##			if p['code'] in ('rulletrappen',
##			                 'solan',
##			                 'hakkebakke_pilot'):
##				show_last.append(p)

		self.addSeparator()

		self._add_project_actions(self, main_projects)
		self.addSeparator()

		submenu_in_production = QtGui.QMenu(self)
		submenu_in_production.setTearOffEnabled(True)
		submenu_in_production.setTitle('In Production')
		self.addMenu(submenu_in_production)
		self._add_project_actions(submenu_in_production, more_projects)

		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTearOffEnabled(True)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		self._add_project_actions(submenu_old_projects,
		                         [p for p in projects2 if p and p['status'] != 'Test'])

		for x in sorted(show_last, key=lambda x: x['code']):
			self._add_project_actions(self, [x])

	def setProject(self, project,  blockSignals=True):
		if isinstance(project, basestring):
			self._project = self.findProject(project)
		else:
			self._project = project

		name = self._project['name']
		name = self._HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

		self.button.setText(name+' ')
		icon = self._get_icon(self._project)
		if icon:
			self.button.setIcon(icon.getQIcon())
		return self._project

	def project(self):
		return self._project

	def findProject(self, projectname):
		return api_cache.ProjectCache().get(projectname)

	def _add_project_actions(self, parent, projects):
		for prj in projects:
			name = prj['name'] or prj['code']
			name = self._HACK_NAME_OVERRIDES.get(name, name)
			name = name.replace('&', '&&')
			icon = self._get_icon(prj)

			if QtCore.PYSIDE:
				# Dear lord, how can there be a difference between PyQt and PySide on
				# something as basic as the clicked signal?
				callback = lambda p=prj, ic=icon: self._on_project_selected(p, ic)
			else:
				callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)

			ac = qth.makeAction(parent, name, callback, icon)
##			if name in ('knutsen','solan2'):
##				project_subMenu = QtGui.QMenu(self)
##				project_subMenu.setTearOffEnabled(True)
##				project_subMenu.setTitle(name + 'Pages')


			ac._DATA = prj
		self.projects.update(dict((e['id'], e) for e in projects))

	def _get_icon(self, prj):
		prj = self.projects.get(prj['id'], prj)
		icon = prj['project_type'] and get_icon('project_type', prj['project_type']) or None
		if prj.get('status')=='Test':
			icon = get_icon('status', 'test')
		return icon

	def _on_project_selected(self, project, icon):
		name = project['name'].replace('&','&&')
		self.button.setText(name+'  ')
		if icon:
			self.button.setIcon(icon.getQIcon())
		self.changed.emit(project)
		self.project_menu_changed.emit(project)


	def _build_omnibar(self):
		import qshot.qt.omnibar.omnibar as omnibar
		import qshot.qt.omnibar.loader as loader
		import qshot.qt.omnibar.constants as constants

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
				assets = execute(("SELECT id, code, name, project_type, agency, client, "
				                  "year, technique, status FROM Project"),
				                 scoped_session=True)
				for ass in assets:
					subject = (ass['name'] or ass['code'])
					item = QtGui.QStandardItem(subject)
					content = str(ass['year']) or ''
					item.setData(subject.lower(), constants.FILTER_ROLE)
					item.setData(ass, constants.DATA_ROLE)
					item.setData('{project_type}/{technique} - {year}'.format(**ass),
					             constants.LONG_NAME_ROLE)
					#item.setData('%i <b>%s</b>: %s' % (ass['id'], content, ass['technique']),
					#             constants.LONG_NAME_ROLE)
					#item.setData(self._func, constants.COMMAND_ROLE)

					self._model.appendRow(item)
				#print 'OmniBar QThread got %i in %s' % (len(assets), time.time()-tm)

		loader = DataLoader()
		omnibar = omnibar.Omnibar(self, loader)
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(600)

		def shitSelected(slef, project):
			icon = slef._get_icon(project)
			slef._on_project_selected(project, icon)
			slef.hide()

		omnibar.somethingSelected.connect(lambda x: shitSelected(self, x))
		return omnibar


class ProjectMenuButton(QtGui.QPushButton):
	changed = QtCore.pyqtSignal(dict)
	def __init__(self, parent=None):
		super(ProjectMenuButton, self).__init__(parent)
		self.menu = ProjectMenu(self, self)
		self.menu.changed.connect(self.changed)
		self.menu.changed.connect(self.changed)

	def setProject(self, project):
		return self.menu.setProject(project)

	def project(self):
		return self.menu.project()

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.project


def _demo():
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	button = ProjectMenuButton(mainWidget)
	layout.addWidget(button)
	label = QtGui.QLabel('knerten_01 preselected')
	layout.addWidget(label)

	# To set a project programaically, call `button.setProject()` with the project
	# code (not the same as project name; check Qshot if unsure)
	button.setProject('knerten_01')

	# The `changed` signal is triggered when the user selects a project
	def callback(project):
		label.setText(project['name']+' selected')
	button.changed.connect(callback)

	# Use button.project() to find out what is currently selected.
	project = button.project()

	mainWidget.show()
	app.exec_()


if __name__=='__main__':
	_demo()