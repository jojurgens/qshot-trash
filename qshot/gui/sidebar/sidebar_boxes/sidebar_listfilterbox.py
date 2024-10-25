# Extracted from qshot.gui.sidebar.sidebar_box2, October 2024
# Mostly  unchanged since 2018

from qshot.qt import QtGui, Qt, QtCore
from qshot.qsix import basestring, unicode, range2
q = QtGui

import qshot
from qshot import api
from qshot import icons2 as qicons
from qshot import loggers
import qshot.qgrid.methods as qgrid_methods
import qshot.qt.qtwidgets2 as qtw
import qshot.gui.sidebar.sidebar_filters as sbf
import qshot.qt.style

from ..sidebar_box2 import Box2
_PREFSLOG = loggers.getLogger('qshot.SETTINGS_GET.sidebar_box')


class ListFilterBox(Box2):
	"""
	A QFrame with a listwidget.
	"""
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(
		    self,
		    parent,
		    what = '',
		    values = None,
		    height = None,
		    boxObjectName = '',
		    setHeightFromItemCount = True,
		    setHeightFromItemCount_heightFactorDamnit = 16,
		    maximumHeight = None,
		    appPrefsPassToBox = None,
		    config_page = None,
			iconMode = False,
			iconSize = None,
			gridSize = None,
			gridSpacing = None,
		    **kwargs
		):
		if not boxObjectName:
			qshot.RAISE_HELL('not boxObjectName %s' % self)
		if 'objectName' in kwargs:
			print('objectName/boxObjectName')
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		#TODO: The `what` argument decides which db column to populate list with
		assert parent is not None
		for k in ('what','boxObjectName'):
			assert isinstance(locals()[k], basestring), TypeError(k)

		if not what:
			if 'code' in kwargs:
				what = kwargs.pop('code')
			else:
				raise qshot.exc.ArgumentError('what')

		self.values = values
		self.dirty = False
		self.what = what
		self.unknownArgs = kwargs

		Box2.__init__(
			self,
			parent = parent, # super
			config_page = config_page,
			boxObjectName = boxObjectName,
			appPrefsPassToBox = appPrefsPassToBox
		)

		self._log = loggers.getLogger(
			'qshot.gui.SIDEBAR.ListFilterBox.%s' % self.__class__.__name__
		)
		self._log.debug('ListFilterBox/%s.__init__' % self.__class__.__name__)

		if setHeightFromItemCount:
			height = len(values) * 17
			if maximumHeight and height>maximumHeight:
				height = maximumHeight
		elif maximumHeight:
			if height is None:
				height = maximumHeight
			else:
				qshot.RAISE_HELL('Only use maximumHeight when setHeightFromItemCount is True')

		if height:
			if height < 70:
				height = 70
			self.listWidget.setMinimumHeight(height)
			self.listWidget.setMaximumHeight(height)

		if iconMode:
			self.listWidget.setViewMode(QtGui.QListWidget.IconMode)
			for setter, value in (
					(self.listWidget.setIconSize, iconSize),
					(self.listWidget.setGridSize, gridSize),
				):
				if value:
					if isinstance(value, int):
						setter(QtCore.QSize(value, value))
					elif isinstance(value, tuple):
						setter(QtCore.QSize(*value))
					elif isinstance(value, QtCore.QSize):
						setter(value)
					else:
						raise TypeError('iconSize/gridSize')
			if gridSpacing:
				self.listWidget.setSpacing(gridSpacing)

	# same as Box2
	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		return sbf.ComboFilterBox__getCondition(
			self, caller, ignore=ignore, returnEmpty=returnEmpty
		)

	def getGuiValues(self):
		##self._log.nag2('')
		if not self.what:
			raise RuntimeError('self.what not set on '+str(self))
		filter_operator = getattr(self, '_filter_operator', 'is')

		if hasattr(self, 'getSelected_2019'):
			# Refactor so that getGuiValues uses get_selected() instead of
			# selectedText(), since the latter just returns the gui display value,
			# which may be wrong - for example for status
			values = self.getSelected_2019()
		else:
			values = self.selectedText()

		return {
			self.what: {
				'code': self.what,
				'enabled': True,
				'negate': False,
				'operator': filter_operator,
				'value': values,
			}
		}

	def set_box_dirty(self, state=None):
		self._log.debug('')
		if state is None:
			self.dirty = len(self.listWidget.selectedItems())>0
		else:
			self.dirty = state

	def hasFilters(self):
		return len(self.listWidget.selectedItems())>0

	def selectedText(self):
		return [x.text() for x in self.listWidget.selectedItems()]

	def buildBox(self):
		super(ListFilterBox, self).buildBox()
		self._buildListWidget()

	def _buildListWidget(self):
		self.listWidget = _ListFilterWidget(self, self.what, self.values)
		self.listWidget.signal_selectionChanged.connect(
			lambda: self.signal_boxChanged_2018.emit()
		)
		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)

	def loadListFilterBox(self, values):
		#qshot.RAISE_HELL('Well, hello there')
		self._log.debug('')
		self.listWidget.loadListFilterWidget(values)

	def clearSelection(self, blockSignals):
		self._log.debug('')
		self.listWidget.blockSignals(blockSignals)
		self.listWidget.clearSelection()
		self.listWidget.blockSignals(False)
		self.set_box_dirty(False)

	def _getSettingsData(self):
		_PREFSLOG.nag('Get prefs on %s' % self)
		selected = [x.data(0) for x in self.listWidget.selectedItems()]
		settings = {'listWidgetSelection': selected}
		return settings

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		_PREFSLOG.nag2('')
		settings = settings or self._appPrefsPassToBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		if not settings:
			_PREFSLOG.nag2('No settings saved')
			return
		try:
			_PREFSLOG.nag2(unicode(settings))
			if settings['listWidgetSelection']:
				self.listWidget.selectByValue(
					0, settings['listWidgetSelection'], blockSignals=True
				)
				self.set_box_dirty(True)
			else:
				self.listWidget.clearSelection(blockSignals=True)
		except Exception as err:
			_PREFSLOG.exception(err)
			if qshot.DEV2022:
				self.app18.raise_exception(err)

		if not blockSignals:
			self.signal_boxfilters_changed.emit()


class _ListFilterWidget(QtGui.QListWidget):
	"""This class is just total shit. It is used for the list display in ListFilterBox"""
	signal_selectionChanged = QtCore.pyqtSignal(str)
	_log = loggers.getLogger('qshot.gui.SIDEBAR._ListFilterWidget')

	def __init__(self, parent, what, values):
		super(_ListFilterWidget, self).__init__(parent)
		self._log.debug('')
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.scrollBarWidgets
		self.setMovement(QtGui.QListWidget.Static);
		self.setResizeMode(QtGui.QListWidget.Adjust)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

		self.loadListFilterWidget(values)

	def loadListFilterWidget(self, values):
		self._log.debug('loadListFilterWidget %i values' % len(values))
		self.clear()
		self.values = values
		if not values:
			return
		for entry in values:
			if entry in (None, ''):
				name = 'unknown'
				iconpath = None
			elif isinstance(entry, basestring):
				name = entry
				iconpath = None
			elif isinstance(entry, dict):
				name = entry.get('name', entry.get('code'))
				iconpath = entry.get('icon')
			else:
				name, iconpath = entry

			item = QtGui.QListWidgetItem(self)
			item.setText(name)
			if isinstance(entry,dict):
				item.DADADATA = entry

			if iconpath:
				icon = QtGui.QIcon()
				icon.addPixmap(QtGui.QPixmap(iconpath))
				item.setIcon(icon)

	def load(self, values):
		qshot.RAISE_HELL('Well, hello there')
		self.loadListFilterWidget(values)

	def selectedShitBang(self):
		if 'render' not in str(self.parent()):
			qshot.RAISE_HELL('Well, hello there')
		return [x.DADADATA for x in self.selectedItems()]

	def clearSelection(self, blockSignals=False):
		blocked = self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		super(_ListFilterWidget, self).clearSelection()
		self.blockSignals(blocked)

	def selectionChanged(self, selected, deselected):
		# type: (QtCore.QItemSelection,  QtCore.QItemSelection) -> None
		"""
		Called when the selection is changed. The previous selection (which may be empty),
		is specified by `deselected`, and the new selection by `selected`.
		"""
		##self._log.nag('')
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == QtCore.Qt.ShiftModifier:
			# qt4/5 - Shift selection caused crashing in PySide at some point.
			self.model().layoutChanged.emit()
			self.signal_selectionChanged.emit(self.what)
			return
		else:
			if self.BLOCK_YOU_FUCKER:
				return
			self.blockSignals(True)
			self.BLOCK_YOU_FUCKER = True
			shitBang = self.selectedIndexes()
			current_selection = sorted([x.text() for x in self.selectedItems()])

			if len(current_selection)==1 and current_selection!=self.previous_selection:
				self.clearSelection()
				self.selectionModel().select(shitBang[0], QtGui.QItemSelectionModel.Select)

		# qt4/5 - Emitting layoutChanged caused crashing in PySide at some point.
		self.model().layoutChanged.emit()

		self.blockSignals(False)
		self.BLOCK_YOU_FUCKER = False
		self.previous_selection = sorted([x.text() for x in self.selectedItems()])
		self.signal_selectionChanged.emit(self.what)

	def selectByValue(
		    self, column, values,
		    blockSignals=True, emitSignals=False, clearSelection=False
		):
		if clearSelection:
			self.clearSelection(blockSignals=True)
		indexes = []
		model = self.model()
		for rownum in range2(model.rowCount()):
			index = model.index(rownum, 0)
			if index.data() in values:
				indexes.append(index)
		self._log.debug(u'%i indexes - values=%s' % (len(indexes), unicode(values)))

		qgrid_methods.selectIndexes(self, indexes, blockSignals=True)
		if emitSignals:
			self.signal_selectionChanged.emit(self.what)


class TagFilterBox(ListFilterBox):
	#def __init__(self, *args, **kwargs):
	#	super(TagFilterBox, self).__init__(*args, **kwargs)

	def _buildListWidget(self):
		self.listWidget = _TagListFilterWidget(self, self.what, self.values)
		self.listWidget.signal_selectionChanged.connect(
			lambda: self.signal_boxChanged_2018.emit()
		)
		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5, 15, 5, 5)

		self.listWidget.setStyleSheet(qshot.qt.style.STYLESHEET.tagListWidget)
		self.listWidget.setViewMode(QtGui.QListWidget.IconMode)
		self.listWidget.setSpacing(4)
		with qtw.VBoxLayout(parentLayout=self.mainLayout):
			with qtw.HBoxLayout():
				self.nadaCheckBox = qtw.CheckBox(
					self, 'Show Untagged',
					objectName='noTagsCheckbox',
					clicked=lambda *x: self.signal_boxChanged_2018.emit()
				)

				with qtw.HBoxLayout(spacing=0, margin=0):
					self.equalNotEqualButton = qtw.PushButton(
						self, 'Show Selected', flat=True,
						width=100, height=20,
						icon=qicons.view.equal.QIcon,
						clicked=self._toggleOperation
					)
					self.equalNotEqualButton._equal = True
				if self.unknownArgs.get('showNadaBox') is False:
					self.nadaCheckBox.hide()

			with qtw.HBoxLayout() as lay:
				qtw.Label("Match:")
				self.operatorAll = qtw.RadioButton(
					self, 'All',
					objectName='operatorAll',
					checked=True,
					clicked=lambda *x: self.signal_boxChanged_2018.emit()
				)
				self.operatorAny = qtw.RadioButton(
					self, 'Any',
					objectName='operatorAll',
					clicked=lambda *x: self.signal_boxChanged_2018.emit()
				)
				spacer = QtGui.QSpacerItem(
					1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum
				)
				lay.addItem(spacer)

	def _toggleOperation(self):
		state = not self.equalNotEqualButton._equal
		self.equalNotEqualButton._equal = state
		if state:
			self.equalNotEqualButton.setIcon(qicons.view.equal.QIcon)
			self.equalNotEqualButton.setText('Show Selected')
		else:
			self.equalNotEqualButton.setIcon(qicons.view.equal_not.QIcon)
			self.equalNotEqualButton.setText('Hide Selected')
		self.signal_boxChanged_2018.emit()

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		eq = 'is' if  self.equalNotEqualButton._equal else 'is_not'
		operator = 'all' if self.operatorAll.isChecked() else 'any'

		if self.operatorAll.isChecked():
			if self.equalNotEqualButton._equal:
				# Searching for shots with ALL selected tags
				eq = api.Operators.IS
			else:
				# Searching for shots with NONE of the selected tags
				eq = api.Operators.IS_NOT
		else:
			if self.equalNotEqualButton._equal:
				# Searching for shots with ALL selected tags
				eq = api.Operators._IN
			else:
				# Searching for shots with none of the selected tags
				# Actually the same as IS_NOT, but whatev, anywho
				eq = api.Operators._NOT_IN

		if self.nadaCheckBox.isChecked():
			return {
	            'operator': 'all',
	            '_hello': '3w9u3e8u3e',
	            'conditions': [[self.what, eq, '']]
	        }
		else:
			tags = [x.text() for x in self.listWidget.selectedItems()]
			if tags:
				return {
					'operator': operator,
					'_hello': '302ui202',
					'conditions': [[self.what, eq, tags]]
				}
			return {}

	def getGuiValues(self):
		return super(TagFilterBox, self).getGuiValues

	def appPrefs_boxApplyState(self, *args, **kwargs):  # breakpoint
		ListFilterBox.appPrefs_boxApplyState(self, *args, **kwargs)


class _TagListFilterWidget(_ListFilterWidget):
	def __init__(self, *args, **kwargs):
		from qshot.qt.style.stylesheet import tag_colors
		self.tagColors = tag_colors.TagColors()
		super(_TagListFilterWidget, self).__init__(*args, **kwargs)

		self.setItemDelegate(TagListDelegate(self.tagColors))

	def loadListFilterWidget(self, values):
		self._log.debug('loadListFilterWidget %i values' % len(values))
		self.clear()
		self.values = values
		if not values:
			return
		for entry in values:
			if entry in (None, ''):
				name = 'unknown'
				iconpath = None
			elif isinstance(entry, basestring):
				name = entry
				iconpath = None
			elif isinstance(entry, dict):
				name = entry.get('name', entry.get('code'))
				iconpath = entry.get('icon')
			else:
				name, iconpath = entry

			item = QtGui.QListWidgetItem(self)
			item.setText(name)

			properties = self.tagColors.get_properties(name)
			if properties:
				textColor = self.tagColors.get_qcolor('color', properties)
				backgroundColor = self.tagColors.get_qcolor('background-color', properties)
				if textColor:
					item.setForeground(textColor)
				if backgroundColor:
					item.setData(QtCore.Qt.BackgroundRole, backgroundColor)

				##if properties.get('font-size'):
				##	item.setFontSize(properties['font-size'])
				##if properties.get('font-weight'):
				##	item.setFontWeight(properties['font-weight'])
			if isinstance(entry, dict):
				item.DADADATA = entry

			if iconpath:
				icon = QtGui.QIcon()
				icon.addPixmap(QtGui.QPixmap(iconpath))
				item.setIcon(icon)



class TagListDelegate(QtGui.QItemDelegate):
	def __init__(self, tagColors, parent=None):
		super(TagListDelegate, self).__init__(parent)
		self.tagColors = tagColors

	def paint(self, painter, option, index):
		# Get item data
		name = index.data()
		properties = self.tagColors.get_properties(name)

		# Save painter state
		painter.save()

		if 'background-color' in properties:
			background_color = self.tagColors.get_qcolor('background-color', properties)
		else:
			background_color = option.palette.color(QtGui.QPalette.Button)

		isSelected = option.state & QtGui.QStyle.State_Selected
		if isSelected:
			if 'background-color' in properties:

				""" failed attempts
##				#selectionColor = QtGui.QColor('white')
####				hsv = background_color.toHsl()
####				increased_saturation = min(hsv.saturation() + 50, 255)  # Increase saturation, max 255
####				increased_value = min(hsv.value() + 100, 240)  # Increase brightness, max 255
####				background_color.setHsv(hsv.hue(), increased_saturation, increased_value)
####				background_color = background_color.toRgb()
##				hsv = background_color.toHsl()
##				increased_saturation = min(hsv.saturation() * 1.2, 255)  # Scale saturation by 1.2, cap at 255
##				increased_lightness = min(hsv.lightness() * 1.2, 255)  # Scale lightness by 1.2, cap at 255
##				background_color.setHsl(hsv.hue(), int(increased_saturation), int(increased_lightness))
##				background_color = background_color.toRgb()
				"""
				hsl = background_color.toHsl()
				if hsl.lightness() > 200:  # If lightness is above medium, make it darker
					new_lightness = max(hsl.lightness() * 0.8, 0)  # Decrease lightness, cap at 0
				else:  # If lightness is below medium, make it brighter
					new_lightness = min(hsl.lightness() * 1.2, 255)  # Increase lightness, cap at 255

				increased_saturation = min(hsl.saturation() * 1.2, 255)  # Scale saturation by 1.2
				background_color.setHsl(hsl.hue(), int(increased_saturation), int(new_lightness))
				background_color = background_color.toRgb()

				""" failed attempts
####				selectionColor = QtGui.QColor(
####					255 - background_color.red(),
####					255 - background_color.green(),
####					255 - background_color.blue()
####				)
####				hsl = selectionColor.toHsl()
####				selectionColor.setHsl(hsl.hue(), 255, hsl.lightness())  # Maximize saturation, keep the lightness the same
####				selectionColor = selectionColor.toRgb()
##				selectionColor = QtGui.QColor(255, 0, 0)  # Bright red
##
##				# Check if the background color is fairly yellow (hue between 40 and 60 in HSL)
##				hsl = background_color.toHsl()
##				if 40 <= hsl.hue() <= 60:# <= 60 and hsl.saturation() > 100 and hsl.lightness() > 100:
##					selectionColor = QtGui.QColor(0, 0, 255)  # Set to bright blue
##
####					selectionColor = selectionColor.toRgb()
				"""
				selectionColor = QtGui.QColor(255, 0, 0)  # Red

				# Check if the background color is very red (hue between 0 and 10 or 350 and 360 in HSL)
				hsl = background_color.toHsl()
				if 0 <= hsl.hue() <= 10 or 350 <= hsl.hue() <= 360:
					selectionColor = QtGui.QColor(255, 255, 0)  # Set to yellow

				selectionColor = selectionColor.toRgb()


			else:
				selectionColor = QtCore.Qt.lightGray
			painter.fillRect(option.rect, background_color)
			pen = QtGui.QPen(selectionColor)
			painter.setPen(pen)
			painter.drawRect(option.rect.adjusted(0, 0, -1, -1))
		else:
			painter.fillRect(option.rect, background_color)

		""" failed attempts
		if option.state & QtGui.QStyle.State_Selected:
			# Draw border with complementary color if background-color is defined
			if 'background-color' in properties:
				# Calculate complementary color of background
				comp_color = QtGui.QColor(
					255 - background_color.red(),
					255 - background_color.green(),
					255 - background_color.blue()
				)
				comp_color = QtGui.QColor('white')
				pen = QtGui.QPen(comp_color)



				## Increase saturation and brightness
				#hsv = background_color.toHsv()
				#increased_saturation = min(hsv.saturation() + 50, 255)  # Increase saturation, max 255
				#increased_value = min(hsv.value() + 50, 255)  # Increase brightness, max 255
				#background_color.setHsv(hsv.hue(), increased_saturation, increased_value)
			else:
				pen = QtGui.QPen(QtCore.Qt.lightGray)  # Default border color
				background_color = background_color.lighter(175)
			painter.setPen(pen)
			painter.drawRect(option.rect.adjusted(0, 0, -1, -1))  # Adjusted to fit the item correctly
		"""

		# Set text color
		if properties and 'color' in properties:
			text_color = QtGui.QColor(properties['color'])
		else:
			text_color = option.palette.color(QtGui.QPalette.Text)
		painter.setPen(QtGui.QPen(text_color))

		# Draw text
		text = index.data(QtCore.Qt.DisplayRole)
		painter.drawText(
			option.rect.adjusted(4, 1, 2, 0), # ltrb
			QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter, text
		)

		# Restore painter state
		painter.restore()

	def sizeHint(self, option, index):
		# Increase the size of the items
		hint = super(TagListDelegate, self).sizeHint(option, index)
		return QtCore.QSize(hint.width()+2, hint.height()+2)  # Adjust the height as needed
