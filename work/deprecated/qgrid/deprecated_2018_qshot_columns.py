


class _SeqColorDelegate(qgrid_delegates.BaseDelegate):

	def paint(self, painter, option, index, cellDataX=None):
		option.state &= ~QtGui.QStyle.State_HasFocus # remove stipled border on selected cell
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		item = index.internalPointer()
		cellDataX = cellDataX or index.internalPointer().itemData[index.column()]
		if item.isGroupingRow: # This must be at beginning of all sizeHint methods
			return self.paintGroupRow(painter, option, index, cellDataX)

		painter.save()
		self.paintBackground(painter, option, index, colConfigX)

		value = rowDataX['code']
		fontColor, backgroundColor = self.getColors2019(painter, option, index, cellDataX)

		self.paintText2019(painter, option, index, colConfigX, rowDataX,
		                   cellDataX, fontColor)
		self.drawGrid(painter, option, index, colConfigX) # blur
		option.state &= ~QtGui.QStyle.State_HasFocus
		painter.restore()


	def getColors2019(self, painter, option, index, cellDataX=None, alternatingRowColors=-1, hover=-1):
		cellDataX = cellDataX or index.internalPointer().itemData[index.column()]
		import qshot.qt.color as color
		import qshot.sm.gui.shotform_config.shotform_cnf_solan3 as config_solan3

		seqname = cellDataX['value']
		if seqname in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[seqname]
			color = color.Color2(color.namedColors[colorName])
			self.LIGHTNESS = color.qcolor.lightness()
			if color.qcolor.lightness() > 100:
				fontColor =  QtGui.QColor(22,22,22)
			else:
				fontColor =  QtGui.QColor(222,222,222)

			return fontColor, color.qbrush
		else:
			return super(_SeqColorDelegate, self).getColors2019(painter, option, index, cellDataX)



class _SeqColorDelegate_BoldAgainstWhite(qgrid_delegates.BaseDelegate):

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		painter.save()
		value = rowDataX['code']

		if cellDataX['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, cellDataX)

		self.paintBackground(painter, option, index, colConfigX)

		font = QtGui.QFont()
		font.setBold(True)
		font.setPointSize(12)
		painter.setFont(font)

		import qshot.qt.color as color
		import qshot.sm.gui.shotform_config.shotform_cnf_solan3 as config_solan3

		if value in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[value]
			fontColor =  color.Color2(color.namedColors[colorName]).qcolor
		else:
			fontColor =  QtGui.QColor('grey')

		backgroundColor = QtGui.QColor('white')
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
		                 r.y() + 2,
		                 r.width() - 6,
		                 r.height() - 2,
		                 Qt.AlignLeft | Qt.AlignTop,
		                 value)
		painter.restore()

	def getColors2019(self, *args, **kwargs):
		return QtGui.QColor('red'),QtGui.QColor('white')


class __ListOfThings(qgrid_data.Cell):

	def setCellData(self):
		tm = time.time()
		super(ListOfThings, self).setCellData()

		#self.value = self._rowSourceData.get(self._columnConfig.code)
		#self.value = sourcedata
		if self.value:
			#self.value_sort = str(self.value)
			self.value_display = ', '.join([x.strip() for x in self.value.split('\n') if x])
			self.value_edit = self.value_display +', '
		else:
			#self.value_sort = 'zzzzzz'
			self.value_edit = self.value_display = ''

		self.value_edit = self.value_display
		self._cellTime = time.time()-tm

	def validateColumn(self, value):
		if value:
			value = '\n'.join([x.strip() for x in value.split(',') if x])
		return True, value, ''