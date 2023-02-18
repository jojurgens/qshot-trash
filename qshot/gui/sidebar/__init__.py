from __future__ import absolute_import
from qshot.qsix import basestring
import qshot as _qshot
import qshot.qt.widgets.stateful as _stateful

class _SideBarGui_base(_stateful.StatefulScrollArea):
	"""Put the init for this Qt class in another file, to make code refresh work"""
	# FIXME: StatefulScrollArea appears to fail in PyQt5 (Deadline)

	def __init__(self, parent, daddy=None, settings=_qshot.NULL,
	             boxConfig=None, objectName2018='', config_page=None, app=None):
		from .sidebar import SideBar
		assert isinstance(daddy, SideBar)
		assert isinstance(boxConfig, (_qshot.odict, dict))
		assert isinstance(objectName2018, basestring)
		super(_SideBarGui_base, self).__init__(parent, objectName2018, config_page)

		if settings is _qshot.NULL:
			_qshot.RAISE_HELL('app prefs not passed to sidebar gui')

		# Dirty hack: We're accessing some methods on the parent SideBar class.
		# Should of course use signals, but that's boring
		self.DADDY = daddy
		self.sideBarGuiSavedPrefs = settings # type: dict

		self.config_page = config_page
		self._boxConfig = boxConfig
		self.boxes = {}
		self.accordions = daddy.accordions #  oh dear lord
		self.SEARCH_FIELD_UGLY_HACK = daddy.SEARCH_FIELD_UGLY_HACK # ibid


# TODO TODO TODOODELIDOO
"""
ListFilterBox should take dicts as well as strings

Can we speciy db column. Sometime we want multiple boxes or same column -
sidebar_filters.ComboFilterBox__getCondition
No, wait, it's boxCode - whick makes no sense whatsoever
"""