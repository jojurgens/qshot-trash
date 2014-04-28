from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG

if 1:
	def contextMenu(self, position):

		# -----------------------------------------------------
		def emit_signal(signal, *args):
			name = str(signal).split(' ')[2]
			try:
				self.__signal(u'emit %s(*%s)' % (name, args))
			except:
				self.__signal(u'emit %s(...)' % name)

			signal.emit(*args)
		# -----------------------------------------------------

		selected = self.getSelected()
		if not selected:
			return
		first = selected[0]

		if first.treeItemx.isGroupingRow:
			# Show default qGrid menu on grouping rows.
			# isGroupingRow is set by model on each TreeItem
			menu = self._setupViewContextMenu(self, '')

		elif first.columnConfig.cellContextMenu:
			# Clicked column has a custom contextmenu. This is set in the column config
			if QCONFIG.debug['reload_menu'] \
			   and first.columnConfig.__module__ == 'qshot.entities.task.page.task_cell':
				import qshot.entities.task.page.task_cell as cell
				code = first.columnConfig.code
				if code=='status':
					class_ = cell.TaskStatusMenu
				elif code=='usernames':
					class_ = cell.TaskUserMenu
				else:
					class_ = cell.task_menu.TaskSummaryMenu

				menu = class_(self, position, selected,
				              columnConfig=first.columnConfig)
			else:
				class_ = first.columnConfig.cellContextMenu
				menu = class_(self, position, selected,
				              columnConfig=first.columnConfig)

		elif self.CONTROLLER.config_page.get('classes', {}).get('contextMenu'):
			# Emtity type has custom menu class. Note that this is overridden by
			# the cell specific option above (first.columnConfig.cellContextMenu)
			# TODO: clean this up a lot better later
			menu = self.CONTROLLER.config_page['classes']['contextMenu'](self, position)


		elif self.classes.get('ViewContextMenu'): # DECREPATE - move to config_page
			# Hm, this does the same as self.CONTROLLER.config_page['classes']
			# Should allow passing each, but have controller clean it up
			if first and first.sourcedata.get('entity_type') == 'Shot':
				import qshot.entities.shot.page.shot_menu as shot_menu
				if QCONFIG.debug['reload_menu']:
					print 'reload(shot_menu)'
					reload(shot_menu) #r
				menu = shot_menu.GridContextMenu(self, position)

			elif first and first.sourcedata.get('entity_type') == 'Asset':
				import qshot.entities.asset.page.asset_menu as asset_menu
				if QCONFIG.debug['reload_menu']:
					print 'reload(asset_menu)'
					reload(asset_menu) #r
				menu = asset_menu.ViewContextMenu(self, position)

			elif first and first.sourcedata.get('entity_type') == 'Project':
				import qshot.entities.project.page.project_menu as project_menu
				if QCONFIG.debug['reload_menu']:
					print 'reload(project_menu)'
					reload(project_menu) #r
				menu = project_menu.ViewContextMenu(self, position)

			elif 'qshot.gui.menus.ViewContextMenu' in str(self.classes.get('ViewContextMenu')):
				import qshot.gui.menus
				if QCONFIG.debug['reload_menu']:
					print 'reload(qshot.gui.menus)'
					reload(qshot.gui.menus) #r
				menu = qshot.gui.menus.ViewContextMenu(self, position)

			elif self.classes.get('ViewContextMenu'):
				menu = self.classes['ViewContextMenu'](self, position)

			else:
				import qshot.qgrid.menus as qgrid_menu
				if QCONFIG.debug['reload_menu']:
					if QCONFIG.debug['reload_menu']:
						print 'reload(qshot.qgrid.menus)'
						reload(qgrid_menu) #r
				menu = qgrid_menu.ViewContextMenu(self, position)
##				if 'jj' in __file__:
##					import qshot.entities.shot.page.shot_menu as shot_menu
##					import qshot.gui.menus as gui_menu
##					if self.classes.get('ViewContextMenu') is shot_menu.ViewContextMenu:
##						reload(shot_menu)
##						menu = shot_menu.ViewContextMenu(self, position)
##					elif self.classes.get('ViewContextMenu') is gui_menu.ViewContextMenu:
##						reload(gui_menu)
##						menu = gui_menu.ViewContextMenu(self, position)
##
##					else:
##						menu = self.classes.get('ViewContextMenu')(self, position)
##				else:
##					menu = self.classes.get('ViewContextMenu')(self, position)

			#self.emit_signal(self.showingContextMenu, [menu])

		if not position:
			globalPosition = QtGui.QCursor.pos()
		else:
			globalPosition = self.viewport().mapToGlobal(position)

		# signals (passed up to parent)
		self.emit_signal(self.showingContextMenu, menu)

##		# signalsexecuted from view
##		if hasattr(menu, 'sig_emitDoubleClicked'):
##			menu.sig_emitDoubleClicked.connect(self.onDoubleClicked)

		menu.exec_(globalPosition)