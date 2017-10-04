from qshot.qt import QtCore, QtGui, Qt, blockAppSignals
COLORS = {'light': {
    'grey':               QtGui.QColor(70,70,70),
    'text':               QtGui.QColor(20,20,20),
    #'remainingTextColor': QtGui.QColor(180,180,180),
    #'overdueTextColor':   QtGui.QColor(250,70,70),
    'daysRemainingPen':   QtGui.QPen(QtGui.QColor(120,120,120)),
    'overduePen':         QtGui.QPen(QtGui.QColor(80,80,80)),
    #'darkGreenPen':       QtGui.QPen(QtGui.QColor('darkgreen'))}
},
'dark': {
    'grey':               QtGui.QColor(180,180,180),
    'text':               QtGui.QColor(220,220,220),
    'remainingTextColor': QtGui.QColor(180,180,180),
    'overdueTextColor':   QtGui.QColor(250,70,70),
    'daysRemainingPen':   QtGui.QPen(QtGui.QColor(180,180,180)),
    'overduePen':         QtGui.QPen(QtGui.QColor(180,180,180)),
    'darkGreenPen':       QtGui.QPen(QtGui.QColor('darkgreen'))}
}

if 1:
	import pprint
	import qshot
	from qshot.qt import QtCore, QtGui, Qt, blockAppSignals
	from qshot.entities.task.page import BOXNAMES


	def saveSidebarSettings_2019(self, caller=''): # SideBar # used by task
		"""Save filterBox order and collapse state"""
		self._debug('')
		# save accordion collapse state
		collapse_state = {}
		for code, accordion in self.accordions.items():
			collapse_state[code] = accordion.isCollapsed()

		# save accordionItem order
		boxOrder = []
		for i in range(self.gui.accordion_widget.widget().layout().count()-1):
			itemAt = self.gui.accordion_widget.itemAt(i)
			#if hasattr(itemAt, '_code'):
			boxOrder.append(self.gui.accordion_widget.itemAt(i)._code)
			#else:
			#	print 'ERROR accordion save'

		guiFilters = self.getSidebarFilters('saveSidebarSettings_2019')
		settings =  {'gui': {'boxCollapse': collapse_state,
		                     'boxOrder': boxOrder},
		             'conditions': guiFilters.pop('conditions'),
		             'guiFilters': guiFilters}
		#if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
		#	save[BOXNAMES.text_search] = self.SEARCH_FIELD_UGLY_HACK.text()
	#
		#for code, box in self.boxes.items():
		#	guiValues = box.getGuiValues2019()
		#	guiValues.pop('items',0)
		#	save[code] = guiValues
		#	#else:
		#	#	box.saveBoxSettings('saveSidebarSettings_2019')
		#	##except Exception as err:
		#	##	print 'sidebar.saveSettings() ERROR: ' + repr(err)

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self.objectName(), settings)

		_printSettings('saveSidebarSettings_2019', settings)

		#print 'project', save['guiFilters'][BOXNAMES.projects]
		#print 'users  ',   save['guiFilters'][BOXNAMES.users]
		#print 'status ', save['guiFilters'][BOXNAMES.status]
		return qsettings, settings

	#@blockAppSignals
	def restoreSidebarSettings_2019(self, caller=''):
		QtGui.QApplication.instance().blockSignals(True)

		#qsettings = QtCore.QSettings(*qshot.__id__)
		settings = self.sidebarSettings()
		_printSettings('restoreSidebarSettings_2019', settings)

		self.gui.show_what.setShowType(settings['guiFilters'], blockSignals=False)
		self.gui.show_what.setUserTasksOnly(settings['guiFilters'], blockSignals=True)

		#self.show_what.show_my_tasks.setChecked(
		#    settings['guiFilters'].get(BOXNAMES.user_tasks_only) or False)
		#if settings['guiFilters'][BOXNAMES.shot_only]:
		#	self.show_what

		self._loadFilterBoxes(settings['guiFilters'],
		                      caller='restoreSidebarSettings_2019',
		                      #blockSignals=True,
		                      restoringSettings=True)

		QtGui.QApplication.instance().blockSignals(False)
		self.FILTERS_CHANGED('restoreSidebarSettings_2019')

	def _printSettings(name, settings):
		return
		print '+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+==+'
		print name
		for k,v in settings['guiFilters'].items():
			if v:
				print k.ljust(18,'.')+str(v)
		print '+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+==+'