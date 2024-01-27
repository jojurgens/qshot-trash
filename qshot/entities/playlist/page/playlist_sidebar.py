# -*- coding: utf-8 -
import datetime as dt
from qshot import loggers

import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
# nope:
##if qshot.DEBUGMODE:
##	import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
##else:
##	import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist

class SideBar(sidebar.SideBar):
	page_type = 'VaginaMonokkel'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(PlayItem)')

	def _boxConfig2018(self):
		bx18 = qshot.odict()

		bx18['editPlayLists'] = {'boxClass': EditPlaylistBox,
							   'boxTitle': 'Edit/Create'}
		bx18[c.sbrev_playlists] = {'boxClass': Box_PlayLists,
		                           'boxTitle': 'PlayLists'}
		self.setBoxDefaults(bx18)
		return bx18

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
			return {}
		return filters

	def makeCondition(self, clauses):
		if clauses:
			return {
		        'operator': 'all',
		        'hello': '2fo22-'+str(self),
		        'conditions':  clauses}
		return {}


class PlayListWidget(sidebar_seqlist.SeqListWidget):
	sidebar_seqlist.SeqListWidget.fetchEntities # ide shortcut

	def fetchEntities(self, *swallow, **discard):
		import qshot.api as api
		self.data = api._gui_find('Playlist',
		                          project_id = self.config_page['project']['id'],
		                          qq_order_by = ['created_at'],
		                          map_entity = False)
		self.data.execute()
		self.data._raw.reverse()
		return self.data

	def displayText(self, ent):
		return ent['name'] or ent['code']
		#try:
		#	return '{1} {0}'.format(ent['name'] or ent['code']),
		#	                         ent['entity_type'])
		#except:
		#	return 'anal '+ent.get('name', ent['code'])


class Box_PlayLists(sidebar_seqlist.Box_SeqList):
	listWidgetClass = PlayListWidget

class EditPlaylistBox(sidebar_box2.Box2):

	def buildBox(self):
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.mainLayout.setContentsMargins(5, 10, 5, 10) # l t r b
			self.setLayout(self.mainLayout)

			qtw.PushButton(' Create PlayList ',
							  ##styleSheet='QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: #4479BA;\n    color:  white;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = lambda: self.signal_command_from_box.emit('createPlaylist', {}),
							  )
			with qtw.HBoxLayout():
				qtw.PushButton(' Rename Playlist ',
							   styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							   clicked = lambda x: self.signal_command_from_box.emit('renamePlaylist', {}),
							  )
				qtw.PushButton(' Delete Playlist ',
							  styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = lambda x: self.signal_command_from_box.emit('deletePlaylist', {}),
							  )

	def hasFilters(self):
		return False

	def getBoxFilters(self):
		return {}

	def getGuiValues(self):
		return {}