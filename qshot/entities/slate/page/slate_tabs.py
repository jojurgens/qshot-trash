import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
from qshot.config import default_projects
import qshot.qt.spyder.icon_manager as ima
from qshot.qgrid2.controller import Controller
from qload import requests
import qshot.gui.pages.tabs as tabs


class SlateAssetsTab(tabs.PagePanel):
	def __init__(self, *args, **kwargs):
		tabs.PagePanel.__init__(self, *args, **kwargs)

	def loadPanel(self, parentPageData, secretArg=''):
		condition = {
			'conditions': [['code', 'is', parentPageData[0]['assetnames'].split(',')]],
			'operator': 'all'}
		self.content.pageGrid.LOADER.load17(condition)


class SlateShotsTab(tabs.PagePanel):
	def __init__(self, *args, **kwargs):
		tabs.PagePanel.__init__(self, *args, **kwargs)

	def loadPanel(self, parentPageData, secretArg=''):
		condition = {
			'conditions': [['code', 'is', parentPageData[0]['shotnames'].split(',')]],
			'operator': 'all'}
		self.content.pageGrid.LOADER.load17(condition)


class SlateTakesTab(tabs.PagePanel):
	def __init__(self, *args, **kwargs):
		tabs.PagePanel.__init__(self, *args, **kwargs)

	def loadPanel(self, parentPageData, secretArg=''):
		condition = {
			'conditions': [
				['shotname', 'is', parentPageData[0]['shotnames'].split(',')],
				['project_id', 'is', parentPageData[0]['project_id']] ],
			'operator': 'all'}
		self.content.pageGrid.LOADER.load17(condition)