__all__ = ['CentralTabWidget']

import qshot
from qshot.qt.widgets.stateful2 import StatefulTabWidget
import qshot.config.debug2
from qshot.apps.qclock.config import columnkeys as _


if qshot._NAVIGATION_HELPER:
	from .page_layout import PageLayout  # noqa
	from .entity_page import EntityPage  # noqa
	assert qshot._CENTER_TABWIDGET       # noqa

class CentralTabWidget(StatefulTabWidget):
	_centralTabRefactor2024 = True

	def __init__(self, parent, app, objectName, parentSplitter, config):
		super(CentralTabWidget, self).__init__(parent, app, objectName, parentSplitter)
		self.config = config
		self.BALLZ = [] # type: list[EntityPage]

	def addTab(self, widget, label, secret=''):
		if not secret:
			qshot.RAISE_HELL('sedpi0wied')
		print('POOP: Adding tab', widget.objectName(), label)
		super(CentralTabWidget, self).addTab(widget, label)

	def _addPrimaryTab(self, widget):
		if qshot._NAVIGATION_HELPER:
			PageLayout.insertGrid # noqa
		page = widget.parent().parent().page

		self.addTab(widget, self.config[0]['label'], 'hey!')
		self.setTabIcon(0, self.config[0]['icon'])

		# SPAGHETTI HORROR:
		self.BALLZ.append(page)
		page.widget.signal_pageBuilt.connect(self.pageAdded)
##		self.pageAdded(page)

	def _addSecondaryTab(self, widget):
		# This is meant to be a LazyWidget that is only built when user selects
		# the secondary tab, but that makes everything hellishly complicated,
		# so we'll skip that part until the rest of this crap works.
		# See ya here in 2027!
		if qshot._NAVIGATION_HELPER:
			PageLayout.insertDetailsTab # noqa
		self.addTab(widget, self.config[1]['label'], 'hey!')
		try:
			self.setTabIcon(0, self.config[1]['icon'].QIcon)
		except:
			pass

		widget.lazyWidgetBuilt.connect(self._lazyWidgetBuilt)

	def _lazyWidgetBuilt(self, widget):
		self.BALLZ.append(widget.page)
		widget.page.widget.signal_pageBuilt.connect(self.pageAdded)
		self.pageAdded(widget.page)

	def _subTabBuilt(self, parentPage, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		if tabName in ('TaskWork>TaskWorkDay', 'TaskWork>TaskWork'):
			self.pageAdded(tabWidget.content)


	def pageAdded(self, page):
		grid = page.pageGrid

		page.widget._editedHoursTempSignal.connect(
			lambda *x: self._editedHoursTempHack(*x)
		)
		page.widget.signal_subTabBuilt.connect(
			lambda args: self._subTabBuilt(**args)
		)
		grid.signal_gridSelectionChanged.connect(
			lambda *x: self._afterGridSelectionChanged(page, *x)
		)

		# type: (qshot.gui.pages.entity_page.Page) -> None
		page.widget.signal_go_to_project            .connect(lambda *x: self._handleSignal(page, 'page.signal_go_to_project',             *x))
		page.widget.signal_command                  .connect(lambda *x: self._handleSignal(page, 'page.signal_command',                   *x))
		page.widget.signal_showDialog               .connect(lambda *x: self._handleSignal(page, 'page.signal_showDialog',                *x))
		page.widget.signal_data_loaded              .connect(lambda *x: self._handleSignal(page, 'page.signal_data_loaded',               *x))
		#page.widget.signal_gridSelectionChanged     .connect(lambda *x: self._handleSignal(page, 'page,signal_gridSelectionChanged',      *x))
		#page.widget.signal_afterGridSelectionChanged.connect(lambda *x: self._handleSignal(page, 'page.signal_afterGridSelectionChanged', *x))
		grid.signal_doubleClick              .connect(lambda *x: self._handleSignal(page, 'grid.signal_doubleClick',               *x))
		grid.signal_afterGridSelectionChanged.connect(lambda *x: self._handleSignal(page, 'grid.signal_afterGridSelectionChanged', *x))
		grid.signal_mouseReleased            .connect(lambda *x: self._handleSignal(page, 'grid.signal_mouseReleased',             *x))
		grid.signal_modelDataEdited          .connect(lambda *x: self._handleSignal(page, 'grid.signal_modelDataEdited',           *x))
		grid.signal_injectedColumn           .connect(lambda *x: self._handleSignal(page, 'grid.signal_injectedColumn',            *x))
		grid.signal_delayedLoad              .connect(lambda *x: self._handleSignal(page, 'grid.signal_delayedLoad',               *x))
		grid.signal_groupingChanged          .connect(lambda *x: self._handleSignal(page, 'grid.signal_groupingChanged',           *x))
		grid.finishedLoadingAllSignal        .connect(lambda *x: self._handleSignal(page, 'grid.finishedLoadingAllSignal',         *x))
		grid._dataSavedSignalFromPageGrid    .connect(lambda *x: self._handleSignal(page, 'grid._dataSavedSignalFromPageGrid',     *x))

	def _handleSignal(self, page, what, *args):
		#print('GOT SIGNAL:', what, page.objectName(), args)
		if what=='grid.finishedLoadingAllSignal':
			if page is self.BALLZ[0] and len(self.BALLZ) > 1:
				for secondaryPage in self.BALLZ[1:]:
					secondaryPage._on_sidebar_filters_changed(
						filters = page.pageGrid.LOADER._currentFilters,
						caller='TaskWorkPivotPanel._loadSameAsMainPanel'
					)

	def _afterGridSelectionChanged(self, currentPage, *args):
		for otherPage in self.BALLZ:
			if otherPage is not currentPage:
				# Gotta deal with difference between TaskWork and TaskWorkPivot pages
				if otherPage.page_type=='TaskWork' and currentPage.page_type=='TaskWorkPivot':
					selectedTaskWoerkIds = []
					for row in currentPage.selectedEntities():
						selectedTaskWoerkIds.extend([
							day['id'] for day in row[_.tpiv_dates].values() if day['id']
						])
					otherPage.pageGrid._slectRowsById(
						selectedTaskWoerkIds,
						emitSelectionChanged=False # dont think it works anyway
					)
					otherPage.afterGridSelectionChangedSlot({
						'page': otherPage,
						'selectedRowsData': otherPage.selectedEntities()
					})

	def _editedHoursTempHack(self, currentPage, changes):
		self
