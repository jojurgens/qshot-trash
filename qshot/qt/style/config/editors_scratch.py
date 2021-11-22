import qshot
if qshot._QGRID==2:
	from  qshot.qgrid2.delegates.delegates_base import *
else:
	from  qshot.qgrid3.delegates.delegates_base import *

if 1:
	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		'''Get background color and text color.

		Returns the appropiate row colors for alternating, selected and hovered
		rows automatically.

		Custom colors are specified as instances of ``qgrid.color.Color``. This handles
		alternating row colors and hover colors automatically. Custom colors can be set in two places:

		 * In the column config (``qgrid.columns.Column`` or subclasses), using
		   the ``.backgroundColor`` and ``.textColor`` attributes. This is used
		   when setting defaults for the whole column.

		 * In the data cell (``qgrid.data.Cell`` or subclasses), using
		   the ``.backgroundColor`` and ``.textColor`` attributes. This is used
		   when setting colors on a cell by cell basis.

		TODO: Callables, rules
		'''
		if TIMING:
			tm_total = time.time()
		if self.gridColors2016['colors_updated_by_gui']:
			self.cachedColors()
		if not self._cachedColors:
			# the contents of this is lost when running qshot.lib.refresh
			self.cachedColors()
		COLORS = self._cachedColors
		COLORS2 = self._cachedColors2

		if DISABLE_SHIT:
			return COLORS['fontColor'], COLORS['rowLightRefactor'].qbrush

		self.__colorWhere = 0

		self._getColors2019_uglyHackCode(columnConfig, COLORS)


		if columnConfig.textColor:
			if 'textColor_qcolor' not in columnConfig:
				columnConfig.textColor_qcolor = columnConfig.textColor.qcolor
			fontColor = columnConfig.textColor_qcolor
		else:
			fontColor = COLORS['fontColor']
		#fontColor = COLORS['fontColor']
		#DISABLE_FUCKERS
		#if columnConfig.code in ('xsheet_created','audio_created')\
	#   and cell.value and cell.value > dt.date(2015, 3, 1):
		#	fontColor = QtGui.QColor(246,255,0) # temp hack 2015-04-30
		#elif cell.get('textColor'):
		#	fontColor = cell['textColor'].qcolor
		#elif 'Shot>' in columnConfig.code:
		#	fontColor = COLORS['textDimmed']
		#else:
		#	fontColor = COLORS['fontColor']

		#DISABLE_FUCKERS:
		#if cell._rowSourceData.get('entity_type')=='Note'\
		#   and 'new_value' not in cell._rowSourceData: # EventLog
		#	if cell._rowSourceData['closed']:
		#		# closed notes textColor hack
		#		fontColor = QtGui.QColor(133,133,133)
		#	elif columnConfig['code']=='subject':
		#		fontColor = QtGui.QColor(240,240,240)
	#
		#if isinstance(cell, dict):
		#	# version_latest error wtf
		#	return fontColor, QtGui.QBrush(QtGui.QColor('red'))


# Well, this was a surprise: Checking hover and selected is actually a bit heavy.
# 200 000 calls: 2.3 seconds
# But checking if mouse is over grid is even more expensive. We could cache
# mousePos and viewPort rect on View, I guess
##		tm1 = time.time()
##		viewRect = self._viewport.rect()
##		mousePos = self._parent.mapFromGlobal(QtGui.QCursor().pos())
##		mouseHovering = viewRect.contains(mousePos)
##		TIMING_COLOR['mouseHovering'][1] += time.time()-tm1
##		TIMING_COLOR['mouseHovering'][0] += 1
##		tm1 = time.time()

		if TIMING:
			tm1 = time.time()
		HOVER = self.delegateConfig['hoverRows']\
		    and (option.state & QtGui.QStyle.State_MouseOver)
		#	and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)
		SELECTED = option.state & QtGui.QStyle.State_Selected
		if TIMING:
			TIMING_COLOR['option.state'][1] += time.time()-tm1
			TIMING_COLOR['option.state'][0] += 1
			tm1 = time.time()

		#if cell.foregroundColor:
		#	raise Exception("return fontColor, cell.foregroundColor.qbrush")

		# selected
		#elif self.delegateConfig.get('verticalHighlight') == columnConfig.code:
		#	backgroundColor = COLORS['rowVerticalSelect']#.qbrush
	#
		#	if index.row()%2==0:
		#		backgroundColor = COLORS['rowVerticalSelectDark']
		#	self.__colorWhere = 1

		if SELECTED and self.delegateConfig['highlightSelectedRow']:
			if index.row() % 2==0:
				backgroundColor = COLORS['rowSelectedDark']
				if HOVER:
					backgroundColor = COLORS['rowSelectedDark_hover']
			else:
				backgroundColor = COLORS['rowSelected']
				if HOVER:
					backgroundColor = COLORS['rowSelected_hover']

			self.__colorWhere = 2
			if TIMING:
				TIMING_COLOR['highlightSelectedRow'][0] += 1
				TIMING_COLOR['highlightSelectedRow'][1] += time.time()-tm1


		elif HOVER:
			# todo: id HtmlBoxDelegate
##			if 1:#'HtmlBoxDelegate' in str(self):
##				backgroundColor = COLORS['rowHover']
##				if TIMING:
##					TIMING_COLOR['HtmlBoxDelegate-QColor-hover'][1] += time.time()-tm1
##					TIMING_COLOR['HtmlBoxDelegate-QColor-hover'][0] += 1
##				return fontColor, backgroundColor
##			else:
			if index.row() % 2==0:
				backgroundColor = COLORS['rowHover']
			else:
				backgroundColor = COLORS['rowHover']
			self.__colorWhere = 8
			if TIMING:
				TIMING_COLOR['hover'][1] += time.time()-tm1
				TIMING_COLOR['hover'][0] += 1

		#elif cell['backgroundColor']:
		#	# user specified color
		#	color = cell['backgroundColor']
		#	self.__colorWhere = 4
		#
		#	if (option.state & QtGui.QStyle.State_MouseOver):
		#		# mouseover; increase saturation and brightness
		#		color = color.mouseOver
		#		self.__colorWhere = 5
		#
		#	elif index.row()%2==0:
		#		# odd row; increase brightness
		#		color = color.alternateRow
		#		self.__colorWhere = 6
		#	TIMING_COLOR['cell.backgroundColor'][0] += 1
		#	TIMING_COLOR['cell.backgroundColor'][1] += time.time()-tm1

		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
			   and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = COLORS['rowDarkRefactor']
					self.__colorWhere = 9
				else:
					# no alternating colors in boxView
					backgroundColor = COLORS['rowLightRefactor']
					self.__colorWhere = 10
				if TIMING:
					TIMING_COLOR['default backgroundColor'][1] += time.time()-tm1
					TIMING_COLOR['default backgroundColor'][0] += 1
			else:
				backgroundColor = COLORS['rowLightRefactor']
				self.__colorWhere = 11

		if TIMING:
			TIMING['BaseDelegate.getColors'][0] += 1
			TIMING['BaseDelegate.getColors'][1] += time.time()-tm1
			TIMING['BaseDelegate.getColors-total'][1] += time.time()-tm_total
			TIMING['BaseDelegate.getColors-total'][0] += 1

##		if qsconfig.HIGHLIGHT_ACTIVE_CELL:
##			tm1 = time.time()
##			#view = self.parent()
##			#if hasattr(view, 'ACTIVE_ITEM'):
##			#	HIHIHIJHIHIHI = self.parent().ACTIVE_ITEM == [index.row(), index.column()]
##	#
##			#	if HIHIHIJHIHIHI:
##			#		if columnConfig.code.startswith('task:'):
##			#			backgroundColor = QtGui.QBrush(QtGui.QColor(28, 130, 123))
##			#			return fontColor, backgroundColor
##			self.__class__.__name__ != 'HtmlBoxDelegate'
##			TIMING_COLOR['HIGHLIGHT_ACTIVE_CELL'][1] += time.time()-tm1
##			TIMING_COLOR['HIGHLIGHT_ACTIVE_CELL'][0] += 1

		#print backgroundColor.rgb
		return fontColor, backgroundColor.qbrush