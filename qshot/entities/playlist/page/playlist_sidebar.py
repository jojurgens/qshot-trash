# -*- coding: utf-8 -
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.config_tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2


class SideBarGui(sidebar.SideBarGui):
	def _boxConfig2018(self):
		bx18 = qshot.odict()

		bx18[c.sbrev_playlists] = {'boxClass': Box_PlayLists,
		                           'boxTitle': 'PlayLists'}

		#statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		#statuses = [(st.name, st.icon) for st in statuses]
		#self._boxConfig2018
		#bx18[c.sbrev_status] = {
		#    'boxClass': StatusBox,
		#    'boxCode': c.sbrev_status,
		#    'boxTitle': 'Status',
		#    'values': statuses,
		#    'boxSuper': 'ListFilterBox'
		#}
		self.setBoxDefaults(bx18)
		return bx18


class SideBar(sidebar.SideBar):
	page_type = 'VaginaMonokkel' # do we need this?
	_guiClass = SideBarGui
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(PlayItem)')

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		listWidget = self.boxes[c.sbrev_playlists].content
		isinstance(listWidget, PlayListWidget)
		playlist_ids = [x['id'] for x in listWidget.selectedEntities()]

		if playlist_ids:
			filters['conditions'] = self.makeCondition([['playlist_id', 'is', playlist_ids]])
		else:
			return []
		return filters

	def makeCondition(self, clauses):
		if clauses:
			return {
		        'operator': 'all',
		        'hello': '2fo22-'+str(self),
		        'conditions':  clauses}
		return {}


class StatusBox(sidebar_box2.ListFilterBox):

	def buildBox(self):
		super(StatusBox, self).buildBox()
		self.hidePurgedCheckbox = QtGui.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		statuses = [config_tasks.STATUSES.get(x.text()).code \
			        for x in self.listWidget.selectedItems()]
		if statuses:
			#23796 OMT OMIT
			for i, st in enumerate(statuses):
				if st == 'Omit':
					statuses[i] = 'omt'
			if statuses:
				return ['status','is', statuses]
			elif not statuses and hasattr(self, 'hidePurgedCheckbox')\
			   and self.hidePurgedCheckbox.isChecked():
				return ['status','is_not', ['purge','purged']]

##		tags = self.listWidget.selectedItems()
##		tags = [x.text() for x in tags]
##		if tags:
##			return {
##	            'operator': 'all',
##	            '_hello': '302ui202',
##	            'conditions': ['tagstr','is',tags]
##	        }
##		return {}

	def saveBoxSettings(self, caller=''): # version.Status
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).saveBoxSettings(caller='StatusBox.saveBoxSettings',
		                                       settings=settings)

	@qshot.swallow
	def applyBoxSettings(self): # version.Status
		super(StatusBox, self).applyBoxSettings()
		qshot.RAISE_HELL('applyBoxSettings')
		settings = self.boxSettings()
		if 'hide_purged' in settings:
			qth.setValue(self.hidePurgedCheckbox, settings['hide_purged'], True)


class PlayListWidget(sidebar_seqlist.SeqListWidget):
	sidebar_seqlist.SeqListWidget.fetchEntities # ide shortcut
	def fetchEntities(self, *swallow, **discard):# entListStep='', entListOrderBy='', show_omit=False):
		#self._log.debug('call reader.get_seqnames()')
		#if not self.config_page.get('projectname')\
		#   and not self.config_page.get('project'):
		#	self.data = []
		#	return []
		#entListStep = entListStep.lower() or self.entListStep
		#entListOrderBy = entListOrderBy.lower() or self.entListOrderBy
		import qshot.api as api
		self.data = api.find('Playlist',
		                     project_id = self.config_page['project']['id'],
		                     order_by = 'created_at',
		                     map_entity = False)
		#self.data = qr.get_seqnames(self.config_page['project'],
		#                                 task_status = entListStep,
		#                                 order_by = entListOrderBy,
		#                                 show_omit = show_omit,
		#                                 caller='SeqListWidget.fetch')
        #
		#if entListOrderBy in ('code','','name'):
		#	nicesort = h.natural_sort([x['code'] for x in self.data])
		#	seqs = dict((q['code'], q) for q in self.data)
		#	self.data = [seqs[q] for q in nicesort]
		return self.data

	def displayText(self, ent):
		try:
			return ent['name'] or ent['code']
		except:
			print('Fuckmonkey')
			return ent['code']

class Box_PlayLists(sidebar_seqlist.Box_SeqList):
	listWidgetClass = PlayListWidget