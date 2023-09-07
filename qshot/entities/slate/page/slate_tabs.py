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
				['slate_id', 'is', parentPageData[0]['id']]],
			'operator': 'all'}
		self.content.pageGrid.LOADER.load17(condition)