# -*- coding: utf-8 -*-

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

import qshot.gui.pages.sidebar as sidebar

class SideBar(sidebar.SideBar):
	page_type = 'Playlist'

	def add_items(self):
		self.boxes['playlist'] = PlayListBox(self, 'playlist',
		                                 objectName = self._WIDGETNAMEX+'/box/playlist',
		                                 values = ['a','b','c'],
		                                 height = 130)
		self.accordion_widget.addItem(
		    'playlist', 'PlayLists', self.boxes['playlist'], False)

	def get_filters(self, called_from=''):
		return []


class PlayListBox(sidebar.Box):
	pass