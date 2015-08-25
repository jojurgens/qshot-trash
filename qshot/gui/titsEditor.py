from qshot.qt import Qt, QtGui as qg, QtCore as qc

import qshot.api.cache as api_cache
import qshot.qgrid.data
import qshot.qgrid.columns
import qshot.qgrid.delegates
import qshot.qt.projexui.xmultitagedit as xmultitagedit
TAG_SEPARATOR = '#'
import qshot.qt.projexui.xmultitagedit as xmultitagedit

# ------------------------------------------------------------------------------
# QGRID ENTITIES CELL (uses tagEditor)

class Column(qshot.qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = {
		    'datatype': 'tags',
		    'nicename': '',
		    'cellClass': Cell, # defined below
		    'cellDelegateClass': Delegate,
		    'editable': True,
		    'singleClick': False, # aaaahhhrrrgggghhh
		    #'cellContextMenu': 123, # defined below,
		    #'showMenuOnDoubleClick': None,
		    'width': 80,
		    'cellDelegateArgs': {
		                'listGetter': None,
		                'allow_custom': True,
		                'whatsThisThing': 'Tags',
		                'after_delegate_setvalue': afterDelegateSetValue,
		                'listWidth': 80
		            }
		    #'copyable': False,
		    #'progressBar': None
		}
		super(Column, self).__init__(*args, **kwargs)


class Cell(qshot.qgrid.data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = [x.get('shortname') or x['code'] for x in self.value]
		self.value_display = ', '.join(names)


def afterDelegateSetValue(view, tags):
	return
	boxes = view.topLevelWidget().current_page().sidebar.boxes
	if 'tags' not in boxes:
		return
	box = boxes['tags']
	currentTags = box.listWidget.values
	currentTagsLen = len(currentTags)
	#if any([t not in currentTags for t in tags]):
	for t in tags:
		currentTags.append(t)
	currentTags = sorted(set(currentTags))
	if len(currentTags) != currentTagsLen:
		# this won't remove tags
		view.topLevelWidget().current_page().sidebar.boxes['tags'].load(currentTags)


class Delegate(qshot.qgrid.delegates.BaseDelegate):
	def createEditor(self, parent, option, index):
		import qshot.qgrid.editors
		self.eeditor = qshot.qgrid.editors.TagEditor(parent, index.internalPointer())
		return self.eeditor

	def setModelData(self, editor, model, index):
		#super(TagDelegate, self).setModelData(editor, model, index)
		qshot.qgrid.delegates_base.EditDelegate_mixin.setModelData(self, editor, model, index)
		import qshot.api.cache as api_cache
		item = index.internalPointer()
		tags = api_cache.Tags.get(item.sourceData_JUST_ONE()['entity_type'],
		                          item.sourceData_JUST_ONE()['project_id'],
		                          refresh=True)
		print tags