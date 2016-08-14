

class LinkItemDelegate(BaseDelegate): # not in use, but we gonna
	"""http://stackoverflow.com/questions/7102397/hyperlinks-in-qtreeview-without-qlabel"""
	linkActivated = QtCore.pyqtSignal(str)
	linkHovered = QtCore.pyqtSignal(str)  # to connect to a QStatusBar.showMessage slot
##	def setScheme(self, **kwargs):
##		pass
	def __init__(self, parent, **kwargs):
		super(LinkItemDelegate, self).__init__(parent)#, **kwargs)

		assert isinstance(parent, QtGui.QAbstractItemView), \
			   "The first argument must be the view"

		# We need that to receive mouse move events in editorEvent
		parent.setMouseTracking(True)

		# Revert the mouse cursor when the mouse isn't over
		# an item but still on the view widget
		parent.viewportEntered.connect(parent.unsetCursor)

		# documents[0] will contain the document for the last hovered item
		# documents[1] will be used to draw ordinary (not hovered) items
		self.documents = []
		for i in range(2):
			self.documents.append(QtGui.QTextDocument(self))
			self.documents[i].setDocumentMargin(0)
		self.lastTextPos = QtCore.QPoint(0,0)


	def drawDisplay(self, painter, option, rect, text):
		# Because the state tells only if the mouse is over the row
		# we have to check if it is over the item too
		mouseOver = option.state & QStyle.State_MouseOver \
			and rect.contains(
		        self.parent().viewport().mapFromGlobal(QCursor.pos())) \
			and option.state & QStyle.State_Enabled

		if mouseOver:
			# Use documents[0] and save the text position for editorEvent
			doc = self.documents[0]
			self.lastTextPos = rect.topLeft()
			doc.setDefaultStyleSheet("")
		else:
			doc = self.documents[1]
			# Links are decorated by default, so disable it
			# when the mouse is not over the item
			doc.setDefaultStyleSheet("a {text-decoration: none; color:yellow}")

		doc.setDefaultFont(option.font)
		doc.setHtml(text)

		painter.save()
		painter.translate(rect.topLeft())
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		ctx.palette = option.palette
		doc.documentLayout().draw(painter, ctx)
		painter.restore()

		#self.paint

	def editorEvent(self, event, model, option, index):
		if event.type() not in [QEvent.MouseMove, QEvent.MouseButtonRelease] \
		   or not (option.state & QStyle.State_Enabled):
			return False
		# Get the link at the mouse position
		# (the explicit QPointF conversion is only needed for PyQt)
		pos = QPointF(event.pos() - self.lastTextPos)
		anchor = self.documents[0].documentLayout().anchorAt(pos)
		if anchor == "":
			self.parent().unsetCursor()
		else:
			self.parent().setCursor(Qt.PointingHandCursor)
			if event.type() == QEvent.MouseButtonRelease:
				self.linkActivated.emit(anchor)
				return True
			else:
				self.linkHovered.emit(anchor)
		return False

	def sizeHint(self, option, index):
		# The original size is calculated from the string with the html tags
		# so we need to subtract from it the difference between the width
		# of the text with and without the html tags
		size = QtGui.QItemDelegate.sizeHint(self, option, index)

		# Use a QtGui.QTextDocument to strip the tags
		doc = self.documents[1]
		html = index.data() # must add .toString() for PyQt "API 1"
		#html = html.toString() #
		doc.setHtml(html)
		plainText = doc.toPlainText()

		fontMetrics = QtGui.QFontMetrics(option.font)
		diff = fontMetrics.width(html) - fontMetrics.width(plainText)

		return size - QtCore.QSize(diff, 0)




class DisplayData:

##			self.__debug('DisplayData > setRowData %i' % i)

##		else:
##
##			display_data = []
##			for i, row in enumerate(data):
##				if self.DIE:
##					return
##				display_data.append(self.setRowData(i, row))
##				self.__debug('DisplayData > setRowData %i' % i)
##
##			self.data = display_data
##			self.DATA_ROWS = display_data

##		self.__debug('DisplayData > setRowData DONE')
##		self.___DEBUG__DisplayData__init__ = 398398
##		for r in self.data:
##			r.___DEBUG__DisplayData__init__ = 398398


##		for d in self.sourceData:
##			if not isinstance(d, dict):
##				raise TypeError('sourceData has been changed')

##	def _typeCheck(self, data, columns):
##		"""Assert that value for int/float cells isn't string (will sort
##		incorrectly). We don't assert that it's int or float, because
##		that would just cause problems with things like NumPy"""
##		return
##		# basic type checking
##		for i, row in enumerate(data):
##			for i, (k, v) in enumerate(row.items()):
##				if k in columns \
##			       and columns[k].datatype in ('int', 'float')\
##			       and v is not None \
##			       and isinstance(v, basestring):
##					prinxt TypeError("row[%i]['%s'] is %s; expected number" \
##				                    % (i, k, str(type(v)).split("'")[1]))

##	def _setMissingData(self, data):
##		"""If any rows are incomplete; ie not all expected keys are included,
##		just add them here. Hacky, but why bother"""
##
##		for row in data:
##			for cn in self.columnNames: # blahhhrggh, refactor this, bitch
##				if cn=='hack':
##					row[cn] = ''
##				else:
##					try:
##						if cn not in row:
##							row[cn] = ''#'no data'
##					except:
##						# TODO: bugfix hack when entity is SqlAlchemy object
##						row[cn] = ''
##
##		#self.COLS = data
##		#self.data = data


	def setRowData(self, i, rowdata):
		#....
		if 1:
			if 'class':
				pass
			else:

				if isinstance(coldata, dict):
					if columnConfig['datatype']=='dict':#['name']].get(dk, self.defaults[dk])
						row[cn] = {'name':cn,
							       'value': coldata,
							       'value_display': unicode(coldata)}
					elif 'value' not in coldata:
						raise TypeError('Cell data improper format: '+unicode(coldata))
					else:
						# already proper data config (we hope)
						row[cn] = coldata
						row[cn]['name'] = cn

				else:
					row[cn] = {'name':cn, 'value': row[cn]}

				row[cn]['_cell'] = coldata_orig
				row[cn]['_row_sourcedata'] = rowdata
				row[cn]['_rownum'] = i
				row[cn]['_column'] = columnConfig


				self.setText(cn, i, row) # down, boy
				self.SET_COLOR_2('text', cn, row, rowdata, None) # down, boy
				self.SET_COLOR_2('background', cn, row, rowdata, None) # down, boy

			# ------------------------------------------------------------------



			# set some defaults
			# todo: set data default keys - does that happen elsewhere?
			#row[cn]['textColor'] = col['textColor']
			#self.setText(cn, i, row)

		#if self._args:# and not empty:
		self.setIcon(i, row)
		#self.setColor(i, row, 'backgroundColor')
		#self.setColor(i, row, 'textColor')
		#try:
		#	# do we need this? Cant remember
		#self.setRgbColors(i, row, 'backgroundColor')
		#self.setRgbColors(i, row, 'textColor')
		#except:
		#	pass
		self.setAlign(i, row)
		self.setFont(i, row)

		# bump all column config settings down to data
		# Supposedly, this will make the delegates faster by always knowing that all attributes are present on every data instnace, but really not sure about that
		# No, bitch - limit this to data defaults
		for cn in self.columnNames:
			cell = row[cn]
			if isinstance(cell, tuple) or cell['_column'].FANCY_NEW:
				continue
			#if cell['_column']['datatype'] in ('task', 'task2'):
			#	continue # hack
			for attr in self._required_keys:
				if attr not in cell:
						cell[attr] = self.columns[cn][attr]

			for attr in self._required_keys2:
				if attr not in cell:
					cell[attr] = None

##					if self.defaults[attr] == -66666:
##						cell[attr] = self.columns[cn][attr]
##					else:
##						cell[attr] = self.defaults[cn][attr]
					# use column setting if nothing specified for cell
					#cell[attr] =  self._defaults.get(attr, self.columns.defaults[attr])

		self.setTooltip(i, row)
		return row


##		for cell in self.data[0].values():
##			cell['isGroupingRow'] = True
##
##		for cell in self.data[12].values():
##			cell['isGroupingRow'] = True


	def getDict(self, key):
		'''Returns data list as dict, keyed by ``key``.

		For example:

		  >> data = Data([{'a': 'a1', 'b': 'b1'}, {'a': 'a2', 'b': 'b2'}])
		  >> data.keyed('a')
		  {'a1': {'a': 'a1', 'b': 'b1'}, 'a2': {'a': 'a2', 'b': 'b2'}}
		'''
		return dict([(s[key]['value'], s) for s in self.data])
# refact party
##	def get(self, key):
##		cell = [c for cv in self.data if c['name']==key]
##		return self.getDict('name')[key]

##	def getDict(self, key):
##		'''Returns data list as dict, keyed by ``key``.
##
##		For example:
##
##		  >> data = Data([{'a': 'a1', 'b': 'b1'}, {'a': 'a2', 'b': 'b2'}])
##		  >> data.keyed('a')
##		  {'a1': {'a': 'a1', 'b': 'b1'}, 'a2': {'a': 'a2', 'b': 'b2'}}
##		'''
##		return dict([((s['id']['value'],id(s)), s) for s in self])

##		if cell.get('cellType')=='combine': # refactor: separate merged field method run after this
##			source_values = []
##			cell['value_edit'] = {}
##			for col in cell['sourceColumns']: # col = cell['sourceColumns'][0]
##				if isinstance(row[col], dict):
##					source_values.append(row[col]['value'])
##					cell['value_edit'][col] = row[col]['value']
##				else:
##					source_values.append(row[col])
##					cell['value_edit'][col] = row[col]
##			cell['value_display'] = cell['format'] % tuple(source_values)
##			cell['value_edit'] = cell
##			cell['value_sorte'] = source_values
##			return

##		try:
##			if not isinstance(value, unicode):
##				cell['value_display'] = unicode(value)
##			else:
##				cell['value_display'] = value
##		except UnicodeDecodeError:
##			cell['value_display'] = 'UnicodeDecodeError'
##		cell['value_edit'] = value

	def setText(self, k, i, row):
		cell = row[k]
		if TEXTKEY not in cell:
			cell['value_display'] = ''
			cell['value_edit'] = None
			cell['value'] = None
			return

		if 'value_edit' in cell and 'value_display' in cell:
			return

		value = cell[TEXTKEY]

		if value in (None, ''):
			cell['value_display'] = ''
			cell['value_edit'] = value

		elif isinstance(value, (int, float, long)):
			cell['value_display'] = str(value)
			cell['value_edit'] = value

		elif isinstance(value, (list, tuple, dict)):
			cell['value_display'] = unicode(value)
			cell['value_edit'] = 'N/A'

		elif isinstance(value, (timedelta, datetime)):
			cell['value_display'] = unicode(value)
			cell['value_edit'] = 'N/A'

		elif isinstance(value, basestring):
			if isinstance(value, str):
				cell['value_display'] = cell['value_edit'] = unicode(value, 'latin1')

			elif isinstance(value, unicode):
				cell['value_display'] = cell['value_edit'] = value

			else:
				cell['value_display'] = unicode(value, 'utf-8')
				cell['value_edit'] = value

		else:
			#raise TypeError("Row/column %i/%i (%s): %s" % (i,
			raise TypeError(k + str(type(value)))


		if not cell.get('value_sort'):
			if isinstance(value, basestring):
				cell['value_sort'] = value.lower()
			else:
				cell['value_sort'] = value

		if value is None:
			cell['value_display'] = ''

	def setAlign(self, i, row):
		qt = {
		    'left':   int(Qt.AlignLeft | Qt.AlignTop),
		    'center': int(Qt.AlignCenter | Qt.AlignTop),
		    'right':  int(Qt.AlignRight | Qt.AlignTop)} # AlignVCenter
		#columnConfig = self.columns[cell['name']].get('align')

		for cn in self.columnNames:# alwasy align numbers to the right
			cell = row[cn]

			if isinstance(cell, tuple) or cell['_column'].FANCY_NEW:
				continue
			#cell['align'] = cell.get('align',
			col = row[cn]['_column']

			if col['datatype'] in ('task', 'task2', 'status'):
				continue # hack

			align = cell.get('align', col.get('align'))
			if align:
				#if isinstance(align, _QVariant):
				#	cell['align'] = align
				if align=='right':
					cell['align'] = qt['right']
				elif align == 'center':
					cell['align'] = qt['center']
				else:
					cell['align'] = qt['left']
				continue

			elif col['datatype'] in ('int','float','number'):
				cell['align'] = qt['right']

			else:
				cell['align'] = qt['left']

			#columnConfig = self.columns[cell['name']].get('align')
			#if columnConfig:
			#	cell['align'] = qt[columnConfig]
			#else:
			#	cell['align'] = qt['left']



	def setIcon(self, i, row):
		tm = time.time()
		for cn in self.columnNames:# alwasy align numbers to the right

			cell = row[cn]
			if isinstance(cell, tuple) or cell['_column'].FANCY_NEW:
				continue

			if cell.get('icon'):
				icon = QtGui.QIcon()
				pixmap = QtGui.QPixmap(cell['icon'])#, QtCore.QSize(360, 220))
				#pixmap.scaled(QtCore.QSize(360, 220))
				#pixmap.width(444)
				icon.addPixmap(pixmap, QtGui.QIcon.Normal, QtGui.QIcon.Off)
##				try:
##					pixmap.scaled(16, 16, QtCore.Qt.KeepAspectRatio)
##				except:
##					pass
				cell['tooltip'] = unicode(cell['icon']) # deprecate!
				cell['icon'] = icon
				#cell['pixmap'] = pixmap
			else:
				cell['icon'] = None

		#self.timing['setIcon'] += time.time()-tm


	def SET_COLOR_2(self, bg_text, k, row, rowdata, color=None):
		cell = row[k]
		if bg_text not in ('background', 'text'):
			raise ValueError("'bg_text' must be 'background' or 'text'")

		what = ['background2', 'textColor2'][bg_text=='text']
		if isinstance(color, Color2):
			cell[what] = color
		elif color:
			cell[what] = Color2(color)
		else:
			cell[what] = None



##	def setColor(self, i, row, what):
##		# todo: make this its own function, returns Color
##
##		def _get_QColors(first, second):
##			# Returns colors for alternating light and dark row, and for standard
##			# and dark theme.'''
##			def get_rgb(*rgb):
##				'''Returns cached QColor, or creates and caches new one'''
##				if rgb not in self.colors:
##					self.colors[rgb] = QtGui.QBrush(QtGui.QColor(*rgb))
##				return self.colors[rgb]
##
##			if what=='backgroundColor':
##				if isinstance(first[0], QtGui.QBrush):
##					return first, second # new bug, in export gui
##				return ([ get_rgb(*first[0]),  get_rgb(*first[1]) ],
##					    [ get_rgb(*second[0]), get_rgb(*second[1]) ])
##			else:
##				return [ get_rgb(*first[0]),  get_rgb(*first[1])]
##
##		for cn in self.columnNames:# always align numbers to the right
##
##			cell = row[cn]
##			if cell['_column']['datatype'] in ('task', 'task2', 'status'):
##				continue # hack
##
####			cell['backgroundColor']	= None
####			cell['textColor'] = None
####			continue
##
##			if not self._args['decoration']['colors']:
##				cell[what] = None
##				continue
##
##			# fancy setting of textColor is deprecated
##			# gonna deprecate fancy backgroundColor as well,
##			# or just pass to Color
##			if 'textColor' not in cell or not cell['textColor']:
##				cell['textColor'] = cell['_column']['textColor']
##			color = cell.get(what, self.columns.__dict__[cn].get(what))
##
##			if not color:
##				cell[what] = None
##			elif isinstance(color, int):
##				cn = QtGui.QBrush(color)
##				#if what=='backgroundColor':
##				cell['bgcolor_config'] = color
##				cell['backgroundColor'] = ([cn,cn],[cn,cn])
####				else:
####					cell['txcolor_config'] = color
####					cell['textColor'] = [cn,cn]
##
##			elif isinstance(color, str):
##				cn = QtGui.QBrush(namedColors[color])
##				#if what=='backgroundColor':
##				cell['bgcolor_config'] = color
##				cell['backgroundColor'] = ([cn,cn],[cn,cn])
####				else:
####					cell['txcolor_config'] = color
####					cell['textColor'] = [cn,cn]
##
##			elif isinstance(color, (list, tuple)):
##				#if what=='backgroundColor':
##				cell['bgcolor_config'] = color
##				cell['backgroundColor'] = _get_QColors(*color)
####				else:
####					cell['txcolor_config'] = color
####					cell['textColor'] = _get_QColors(color, None)
####					1
##
##			else:
##				cell['backgroundColor'] = color
##
##	def setRgbColors(self, i, row, what):
##		#backgroundColor =
##		def toRgb(qbrush):
##			color = qbrush.color()
##			return color.red(), color.green(), color.blue()
##		for cn in self.columnNames:# alwasy align numbers to the right
##			cell = row[cn]
##
##			if cell['_column']['datatype'] in ('task', 'task2', 'status'):
##				continue # hack
##
##			if what == 'backgroundColor' and cell['backgroundColor']:
##				if isinstance(cell['backgroundColor'], Color2):
##					return # temp backw compatible hack
##
##				bg = cell['backgroundColor']
##				cell['backgroundColor_rgb'] = \
##				    ((toRgb(bg[0][0]),toRgb(bg[0][1])),
##				     (toRgb(bg[1][0]),toRgb(bg[1][1])))
##
####			if what == 'textColor' and cell.get('textColor'):
####				tc = cell['textColor']
####				if isinstance(tc, Color2):
####					cell['textColor_rgb'] = [tc.rgb_light, tc.rgb_dark]
####				else:
####					cell['textColor_rgb'] = (toRgb(tc[0]),toRgb(tc[0]))
####			else:
####				cell['textColor_rgb'] = None
##
##
####	# [[normalColor1, normalColor2],
####	# normalColor, highlightColor, dimColor
####	def __getColor(self, what, color):
####		raise Exception(';a')
####		def qcolor(c):
####			return
####		if color is None:
####			return None
####
####		if isinstance(color, QtGui.QColor):
####			c = QtGui.QBrush(color)
####			return what=='textColor' and [c,c] or [[c,c],[c,c]]
####
####		if isinstance(color, basestring):
####			c = QtGui.QBrush(QtGui.QColor(CONFIG.namedColors[color]))
####			return what=='textColor' and [c,c] or [[c,c],[c,c]]
####
####		if isinstance(color, int):
####			c = QtGui.QBrush(QtGui.QColor(color))
####			return what=='textColor' and [c,c] or [[c,c],[c,c]]
####		elif isinstance(color, (list, tuple)) and len(color)==3:
####			c = QtGui.QBrush(QtGui.QColor(*color))
####			return what=='textColor' and [c,c] or [[c,c],[c,c]]
####		elif isinstance(color, (list, tuple)):
####			if len(color)==2\
####			   and len(color[0])==2 and len(color[1])==2\
####			   and len(color[0][0])==3 and len(color[0][1])==3\
####			   and len(color[1][0])==3 and len(color[1][1])==3:
####				return [
####			        [QtGui.QBrush(QtGui.QColor(*color[0][0])),
####			         QtGui.QBrush(QtGui.QColor(*color[0][1]))],
####			        [QtGui.QBrush(QtGui.QColor(*color[1][0])),
####			         QtGui.QBrush(QtGui.QColor(*color[1][1]))]]
####			elif len(color)==2\
####			     and len(color[0])==3 and len(color[1])==3:
####				return [QtGui.QBrush(QtGui.QColor(*color[0])),
####				        QtGui.QBrush(QtGui.QColor(*color[1]))]
####
####		else:
####			raise TypeError('color')


	def setTooltip(self, i, row):
		for cn in self.columnNames:# alwasy align numbers to the right
			cell = row[cn]
			if isinstance(cell, tuple) or cell['_column'].FANCY_NEW:
				continue

			cell['tooltip'] = cell.get('tooltip', '')
##		for cn in self.columnNames:# alwasy align numbers to the right
##			row[cn]['tooltip'] = row[cn].get('tooltip', '')
##			#data = row[cn]
##			tip = data.get('tooltip', self.columns[cn].get('tooltip'))
##			tit = data.copy()
##			#tit.pop('backgroundColor')
##			#tit.pop('textColor')
##			tit = pprint.pformat(tit)
##			if tip:
##				data['tooltip'] = '%s\n%s' % (tip, tit)
##			else:
##				data['tooltip'] = tit

	def setFont(self, i, row):
		for cn in self.columnNames:# alwasy align numbers to the right
			cell = row[cn]

			if isinstance(cell, tuple) or cell['_column'].FANCY_NEW:
				continue

			font = cell.get('font', row[cn]['_column'].get('font'))
			if font:
				qfont = QtGui.QFont()
				if font.get('bold'):
					qfont.setBold(True)
				if font.get('italics'):
					qfont.setItalic(True)
				if font.get('strikeOut'):
					qfont.setStrikeOut(True)
				if font.get('pixelSize'):
					qfont.setPixelSize(font['pixelSize'])# Ndoesnt work
				#if font.get('pixelSize'):
				#	qfont.setStyle(font['pixelSize'])

				cell['font'] = qfont

	#def inject(self, row, key, value):



	def hasData(self):
		if len(self._data_orig)==1 \
		   and all([x is None for x in self._data_orig[0].values()]):
			return False
		return True

	def getById(self, id):
		items = [x for x in self.__iter__() if x['id']==id]
		assert len(items)==1
		return items[0]




	def filterDuplicateNames(self, key):
		filtered = {}
		for row in self:
			value = row[key][TEXTKEY]
			filtered.setdefault(value, [])
			filtered[value].append(row)
		dupes = []
		for rows in filtered.values():
			if len(rows)>1:
				dupes.extend(rows)
		return self.__class__(dupes)


	def filterUniqueNames(self, key):
		filtered = {}
		for row in self:
			value = row[key][TEXTKEY]
			filtered.setdefault(value, [])
			filtered[value].append(row)
		unique = []
		for rows in filtered.values():
			if len(rows)==1:
				unique.extend(rows)
		return self.__class__(unique)


	def filterLargerSmaller(self, operation, key, value):
		filtered = []
		for row in self:
			colValue = float(row[key][TEXTKEY])
			if operation=='>' and colValue > value:
				filtered.append(row)
			elif operation=='<' and colValue < value:
				filtered.append(row)
			elif operation=='>=' and colValue >= value:
				filtered.append(row)
			elif operation=='>=' and colValue <= value:
				filtered.append(row)
		return self.__class__(filtered)








class Gui:


	def updateActions(self): # orig from qshot.qt docs, no idea what this does or if we need it
		self.log(c='  TreeGui')
		self.VIEW.rowClicked.connect(self.onRowClicked)

		hasSelection = not self.VIEW.selectionModel().selection().isEmpty()
		hasCurrent = self.VIEW.selectionModel().currentIndex().isValid()
		if hasattr(self, 'actionsMenu'):
			self.removeRowAction.setEnabled(hasSelection)
			self.removeColumnAction.setEnabled(hasSelection)

			self.insertRowAction.setEnabled(hasCurrent)
			self.insertColumnAction.setEnabled(hasCurrent)

			if hasCurrent:
				self.VIEW.closePersistentEditor(self.VIEW.selectionModel().currentIndex())

		self.window.statusBar().showMessage(self.getStatusBarText())




##	@QtCore.pyqtSlot(int, object)
##	def ohYEAH(self, kuk):
##		pass

##	def handleDropped(self, dropped):
##		return {
##			'source': dropped,
##			'destdir': 'PISS',
##			'destname': 'PUNG',
##			'framerange': '1001-6565',
##			'outfps': '24',
##			'format': 'mov',
##			'quality': '1',
##			'width': '1280',
##			'gamma': '0.8',
##			'threads': '6'
##		}


class DragDropMixin(QtCore.QObject):
	pass

##	def onDroppedFiles(self, droppedFiles):
##		self.__signal('')
##		if not self.acceptDrops():
##			raise RuntimeError('This view does not accept drops')
####		prinxt 'onDroppedFiles received', droppedFiles
####		data = []
####		for url in droppedFiles:
####			entry = self.handleDropped(url)
####			data.append(entry)
####		self.updateView(data, colums=self.columns())
##
##
##
##	def onDroppedFolders(self, droppedFolders):
##		self.__signal('')
##		if not self.acceptDrops():
##			raise RuntimeError('This view does not accept drops')
##		prinxt 'DragDropListWidget.onDroppedFolders', droppedFolders
##		#return
##		#self._dropped.append(droppedFolders)
##		#self.setCursor(QtCore.Qt.BusyCursor)
##		self.receivedDrop.emit(droppedFolders)
##
##		import imseq
##		reloax(imseq)
##
##		emitted = False
##		for imseq in imseq.GetImSeqs(droppedFolders).iter():
##			if not emitted:
##				self.receivedDrop.emit()
##				emitted = True
##
##			self.droppedImSeq.emit(imseq)
##			#data = self.DATA or []
##			self.DATA.append(imseq)
##			self.updateView(self.DATA, colums=self.columns())
##			QtGui.QApplication.instance().processEvents()
##			self.model().emit(QtCore.SIGNAL("layoutChanged()"))
##		self.setCursor(QtCore.Qt.ArrowCursor)
##
##		#self.updateView(data=imseqs)
##
####		from qpath.imseq import GetImSeqs, paths
####		self.imSeqObject = GetImSeqs(droppedFolders)
####		for seq in self.imSeqObject.iter():
####			if self._stop:
####				self._stop = False
####				self.setCursor(QtCore.Qt.ArrowCursor)
####				prinxt 'DragDropListWidget.onDroppedFolders stop searching'
####				break
####			if seq[0].ext in self._fileTypes:
####				self.add(seq[0], data={'url':seq[0], 'files':seq})
####			prinxt('Finished scanning')

# spyder:
##	def _process_mime_path(path, extlist):
##		if path.startswith(r"file://"):
##			if os.name == 'nt':
##				# On Windows platforms, a local path reads: file:///c:/...
##				# and a UNC based path reads like: file://server/share
##				if path.startswith(r"file:///"): # this is a local path
##					path=path[8:]
##				else: # this is a unc path
##					path = path[5:]
##			else:
##				path = path[7:]
##		if osp.exists(path):
##			if extlist is None or osp.splitext(path)[1] in extlist:
##				return path
##
##
##	def mimedata2url(source, extlist=None):
##		"""
##		Extract url list from MIME data
##		extlist: for example ('.py', '.pyw')
##		"""
##		pathlist = []
##		if source.hasUrls():
##			for url in source.urls():
##				path = _process_mime_path(unicode(url.toString()), extlist)
##				if path is not None:
##					pathlist.append(path)
##		elif source.hasText():
##			for rawpath in unicode(source.text()).splitlines():
##				path = _process_mime_path(rawpath, extlist)
##				if path is not None:
##					pathlist.append(path)
##		if pathlist:
##			return pathlist




class ResizeImage_mixin(object):
##		columnWidth = int(self.columnWidth(num))
##		#column = self.columns().get(num)
##		#sizes =
##		thumbSize = self.getThumbnailSize(column)
##
##		#self.delegates_image.imageSize = thumbSize
##		self.delegates_image.print_first = True
##
##		##----------------------------------------------------------------------
##		delegate = self.delegates_image #
##		delegate.setImageSize(thumbSize, columnWidth)
##		height = delegate.__dict__.get('HEIGHT', 66)
##
##		self.rowHeight = height

	display_width, rowHeight, thumbSize = self.getInitialThumbnailSize()
	self._delegatesSharedConfig.update({
	'thumbnailWidth': display_width,
	'rowHeight': rowHeight,
	'thumbSize': thumbSize
	})
##		prinxt '*'*80
##		prinxt self.columns().getColumnNames()
##		prinxt {
##			'thumbnailWidth': display_width,
##			'rowHeight': rowHeight,
##			'thumbSize': thumbSize
##		}
##		prinxt '*'*80

class ViewBase(object):

	def initSlots(self):
		#self.log()
		#self.connect(self, QtCore.SIGNAL("columResized(int, int, int)"), self.onColumnResized)
		#self.connect(self, QtCore.SIGNAL("clicked(QModelIndex)"), self.onClicked)
		#self.clicked[bool].connect(self.onClicked)
		self.connect(self, QtCore.SIGNAL("doubleClicked (QModelIndex)"), self.onDoubleClicked)


class tReeView:
	def _initHeaderMenu(self):
		self.log(loc=locals())
		self.log()

		def headerMenu(pos):
			globalPos = self.header().mapToGlobal(pos)
			print globalPos
##			header = self.header()
##			#header.logicalIndexAt(pos.x())
##			num = header.logicalIndexAt(pos)
##			col = self.columns()._columns[num]#.internalPointer().itemData[index.column()]
##			prinxt col['name']
####			index = header.currentIndex()
####			index = self.header().indexAt(globalPos)


	def __getRows(self):
		self.log()
		rows = []
		row_count = self.model().rowCount()

		for row in range(row_count):
			index = self.model().index(row, 0)
			rows.append(index)
		return rows

	def initSlots(self):
		super(TreeView, self).initSlots()
		#self.log()
		#self.connect(self, QtCore.SIGNAL("columResized(int, int, int)"), self.onColumnResized)
		#self.columResized.connect(self.onColumnResized)
		self.header().sectionResized.connect(self.onColumnResized)
		self.connect(self, QtCore.SIGNAL("doubleClicked (QModelIndex)"), self.onDoubleClicked)

		#self.connect(self, QtCore.SIGNAL("clicked(QModelIndex)"), self.onClicked)
		#self.clicked[bool].connect(self.onClicked)
		#self.connect(self, QtCore.SIGNAL("doubleClicked (QModelIndex)"), self.onDoubleClicked)


	## custom signal - received by window
	#rowClicked = QtCore.pyqtSignal(QtCore.QModelIndex)
	#'''Custom signal - emitted by ``onClicked``; received by window'''

	# combo action hack, this need repairs
	def onClicked(self, index):
		'''http://doc.qt.nokia.com/latest/qabstractitemview.html#clicked'''
		self.log(a='index=%s'%index)

		rownum, colnum = index.row(), index.column()
		# get the delegate for this column
		colname = self.columns().getColName(index.column())

		current_delegate = self.delegates.get(colname)
		if current_delegate:
			# activate the editor
			print current_delegate, 'createEditor'
			current_delegate.createEditor(self, rownum, index.column())


	def onDoubleClicked(self, index): # doesnt work
		'''http://doc.qt.nokia.com/latest/qabstractitemview.html#doubleClicked'''
		self.log(loc=locals())
		pass
##		#self.log(a='index=%s'%index)
##		self.editable = True
##		if not self.editable:
##			# view is read only, sorry
##			return
##		#row = index.internalPointer()
##		rownum, colnum = index.row(), index.column()

##		# get the delegate for this column
##		colname = self.columns().getColName(index.column())
##		current_delegate = self.delegates.get(colname)
##		if current_delegate:
##			# activate the editor
##			prinxt current_delegate, 'createEditor'
##			current_delegate.createEditor(self, rownum, index.column())
##		else:
##			self.delegate_main.createEditor(self, rownum, index.column())
####			##		#try:
####			##		# get the delegate for this column
####			##
####			##			self.imageDelegate.createEditor(self, 5, 2)
####			##		except:
####			##			pass
####			row = index.internalPointer()
####			if not row.childItems:
####				# If row has children, it's a groupRow, which we don't allow editing of
####				# If column is groupColumn... naaah blahhrgh
####				#prinxt 'TreeView.onRowDoubleClicked > expand: %s %s' % (index.row(), index.column())
####				self.edit(index)
##		#self.log(message='%s/%s' % (rownum, colnum))


class Controller(object):


##	def getSetting(self, what, default, datatype):
##		try:
##			settings = QtCore.QSettings(*self._app_id)
##			settings.beginGroup("MainWindow")
##			value = settings.value(what, default)
##			if datatype=='int':
##				return value.toInt()[0]
##		except Exception as err:
##			prinxt 'Controller.getSetting error:', err
##			return default

	def settingsApply(self, *x):
		pass
	##		if HEADER_STATE:
	##			headState = settings.value('headerState').toByteArray()
	##			if headState.count():
	##				self.VIEW.header().restoreState(headState)
	##			else:
	##				# no state has been saved yet. Apply defaults
	##				self.VIEW._columnHideHack()
	##				self.VIEW.setColumnWidths()
	##		else:
	##		columnsWidth = dict((str(k), v.toInt()[0]) \
	##	                    for k,v in settings.value('columnsWidth', {}).toMap().items())
	##		columnsHidden  = map(str, [v.toString() for v in settings.value('columnsHidden', []).toList()])
	##		columnsVisible = map(str, [v.toString() for v in settings.value('columnsVisible', []).toList()])
	##		columnOrder    = map(str, [v.toString() for v in settings.value('columnOrder', []).toList()])


	def settingsRestore(self): # move to qtlib_window
		pass

	##		self.COLUMNS.setColumnsVisibility(self.COLUMNS._defaults['hidden'],
	##		                                  self.COLUMNS._defaults['visible'])
	##		self.VIEW._columnHideHack()
	##
	##		self.COLUMNS.setColumnsWidth(self.COLUMNS._defaults['width'])
	##		self.VIEW.setColumnWidths()
	##
	##		self.COLUMNS.setColumnOrder(self.COLUMNS._defaults['order'])
	##
	####		self.MODEL.removeRows(0, self.MODEL.rowCount())
	####		self.MODEL._initModel()
	##
	####		self._init_views(self.parent, self._initialArgs)

	def insertChild(self): # qt unchanged
		self.__debug('')
		index = self.VIEW.selectionModel().currentIndex()
		model = self.MODEL

		if model.columnCount(index) == 0:
			if not model.insertColumn(0, index):
				return

		if not model.insertRow(0, index):
			return

		for column in range(model.columnCount(index)):
			child = model.index(0, column, index)
			model.setData(child, "[No data]", Qt.EditRole)
			if model.headerData(column, Qt.Horizontal) is None:
				model.setHeaderData(column, Qt.Horizontal,
				                    "[No header]", Qt.EditRole)

		self.VIEW.selectionModel().setCurrentIndex(model.index(0, 0, index),
		                                           QtGui.QItemSelectionModel.ClearAndSelect)
		self.updateActions.emit()


	def insertColumn(self): # qt unchanged
		self.__debug('')
		model = self.VIEW.model()
		column = self.VIEW.selectionModel().currentIndex().column()

		changed = model.insertColumn(column + 1)
		if changed:
			model.setHeaderData(column + 1, Qt.Horizontal,
			                    "[No header]", Qt.EditRole)

		self.updateActions.emit()

		return changed

	def insertRow(self): # qt unchanged
		self.__debug('')
		index = self.VIEW.selectionModel().currentIndex()
		model = self.VIEW.model()

		if not model.insertRow(index.row()+1, index.parent()):
			return

		self.updateActions.emit()

		for column in range(model.columnCount(index.parent())):
			child = model.index(index.row()+1, column, index.parent())
			model.setData(child, "[No data]", Qt.EditRole)


	def removeColumn(self): # qt unchanged
		self.__debug('')
		model = self.VIEW.model()
		column = self.VIEW.selectionModel().currentIndex().column()

		changed = model.removeColumn(column)
		if changed:
			self.updateActions.emit()

		return changed

	def removeRow(self): # qt unchanged
		self.__debug('')
		index = self.VIEW.selectionModel().currentIndex()
		model = self.VIEW.model()

		if (model.removeRow(index.row(), index.parent())):
			self.updateActions.emit()



class Model:
	def data(self, index, role):
		'''Returns the data for the given ``role`` (*Qt.DisplayRole*) for the grid
		``Cell`` referred to by the ``index`` (*QModelIndex*).

		This only implements ``Qt.DisplayRole`` and ``Qt.EditRole``. All other
		functionality (colors, fonts, aligment, etc) that is usually handled by
		this method are implemented in the delegates.
		'''
		if qshot.loggers.annoying_logging['Model.data']:
			self.__nag(self._call_counter['data'])
			self._call_counter['data'] += 1

		if not index.isValid(): # qt
			return None

		colNum = index.column()


##		if role not in (Qt.DisplayRole,
##				        Qt.EditRole,
##				        Qt.FontRole,
##				        Qt.TextAlignmentRole,
##				        Qt.BackgroundRole,
##				        Qt.ForegroundRole,
##				        Qt.ToolTipRole,
##				        Qt.DecorationRole,
##				        Qt.SizeHintRole,
##				        Qt.CheckStateRole):
		if role not in (Qt.DisplayRole,
				        Qt.EditRole,
				        Qt.ToolTipRole,
				        Qt.DecorationRole):
			return None

		dark = self.dark

		#-----------------------------------------------------------------------
		# avoid thousands of calls to self.getItem
		## item = self.getItem(index) # qt
		if index.isValid():
			item = index.internalPointer()
			if not item:
				item = self.rootItem
		else:
			item = self.rootItem
		#-----------------------------------------------------------------------

		data = item.data(colNum)
# 2014-07-12 grouping repair
##		if isinstance(data,  dict):
##			return None  # grouping trouble #4934

		if not data or data=='[No data]': # probably new row
			if role == Qt.DisplayRole:
				return '...'
			if role == Qt.EditRole:
				return ''
			return None

		# font
##		if role == Qt.FontRole:
##			return data['font']

		"""
		if role == Qt.TextAlignmentRole:
			return data['align']

		if role == Qt.DecorationRole:# and data['icon']:
			# Load image. Note that this is never reached (model.data is never
			# called with DecorationRole) if there's an image delegate for the
			# column in question
			return data['icon']

		# thumbnail size
		if role==Qt.SizeHintRole:
			return QtCore.QSize(60, 20)
		"""


		"""
		# Disable rows - VERY temp hack: if enableRow checkBox is off, disable row
		# maybe: checkBox ALWAYS in first column
		# use enableRow flag - maybe have list of rows, but prolly gotta update on sorting
		rowEnabled = True
		if role in (Qt.BackgroundRole, Qt.ForegroundRole):
			if self.config['rowCheckBox'] and colNum != 0 \
			   and index.internalPointer().itemData[0][TEXTKEY] is False:
				rowEnabled = False
			# do not disable enable checkbox column or thumbnail column
		"""


##		# text color
##		if role == Qt.ForegroundRole:
##			#if not rowEnabled:
##			#	return (QGRID_CONFIG.namedColors['lightGray'],QGRID_CONFIG.namedColors['darkGray'])[dark]
##
##			if data['textColor']:
##				return data['textColor'][dark]
##			else:
##				return None


##		# cell color
##		if role == Qt.BackgroundRole:
##			# if standard theme, Qt figures out the colors on its own
##			# If dark theme, return alternating dark and darker colors
##			rowNum = index.row()
##			if data['backgroundColor']:
##				if rowNum%2==0:
##					return data['backgroundColor'][0][dark]#return QtGui.QBrush(QtGui.QColor(*data['backgroundColor'][0][dark]))
##				else:
##					return data['backgroundColor'][1][dark]#return QtGui.QBrush(QtGui.QColor(*data['backgroundColor'][1][dark]))
##
##			elif dark:
##				if rowNum%2==0:
##					return QGRID_CONFIG2.colors['rowDark']
##				else:
##					return QGRID_CONFIG2.colors['rowLight']

		# tooltip
		if role == Qt.ToolTipRole:
			if guiConfig.fancy_tooltip2:
				self.areaTip.showItemTip(self.VIEW, index)
			elif guiConfig.fancy_tooltip2:
				if data['_columnConfig']['showTooltip']:
					return data['tooltip']
			elif data['tooltip']:
				return data['tooltip']
			else:
				return ''
##			if callable(data['tooltip']):
##				# For time consuming operations, Data may simply set a fields's
##				# config to a function, so that we delay it until it is actually
##				# requested. This speeds up the initial load.
##				value = data['tooltip'](data['value'])
##				# The result of the function call is used from this point on,
##				# until Data is refreshed.
##				data['tooltip'] = value
##			return data['tooltip']

		if role == Qt.DisplayRole:
			# The actual text that will be shown in the field
			return data['value_display']

		if role == Qt.EditRole:
			# The data to show when editing the field
			#return QtCore.QVariant(data['value_edit'])
			return data.get('value_edit', data.get('value'))


		return None
	
	




# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


class EntityDelegate(HtmlDelegate):
	def paint(self, painter, option, index):
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)

		entitylist = cell['_cell']

		self.paintBackground(painter, option, index, cell)

		if not entitylist or entitylist == 'no data':
			return

		rect = option.rect
		rect = QtCore.QRect(rect.left(), rect.top(), 111, 88)

		doc = QtGui.QTextDocument(self)

		html = []

##		for e in entitylist:
##			key = 'name' in e and 'name' or 'code'
##			if 'status' in e:
##				img = status_icons.get(e['status'])
##				if img:
##					url = 'file:///' + img
##					pixmap = QtGui.QPixmap(img) # cache this!!!
##					doc.addResource(QtGui.QTextDocument.ImageResource,
##					                QtCore.QUrl(url), pixmap)
##
##					html.append('<img src="%s">%s</img>' % (url, e[key]))
##				else:
##					html.append(e[key])
##			else:
##				html.append(e[key])


		doc.setHtml(', '.join(html))
		doc.setTextWidth(option.rect.width())
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

		painter.save()
		painter.translate(option.rect.topLeft());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = doc.documentLayout()
		dl.draw(painter, ctx)
		painter.restore()



class FuckDolly(QtGui.QComboBox):
	fuckYeah = QtCore.Signal(str)
	def __init__(self, parent):
		super(FuckDolly, self).__init__(parent)
		self.setEditable(True)
		self.lineEdit().setAlignment(Qt.AlignLeft|Qt.AlignTop)
		self.currentIndexChanged.connect(lambda *x: self.close())
		self.setStyleSheet("""
	    QComboBox  {
	        border: 1px solid transparent;
	        border-radius: 3px;
	        padding: 1px 1px 1px 1px;
	        min-width: 50px;
	        height: 20px;
	    }
	    QComboBox::drop-down  {
	                subcontrol-origin: padding;
	                subcontrol-position: top right;
	                width: 15px;
	                height:15px
	            }

	    """)

	def close(self):
		"""Can be closed by TreeView.clickEvent, or self.keyReleaseEvent"""
		super(FuckDolly, self).close()
		self.fuckYeah.emit(self.lineEdit().text())


	def showEvent(self, event):
		super(FuckDolly, self).showEvent(event)
		self.setFocus()
		self.lineEdit().selectAll()

##	def closeEvent(self, event):
##		self.deleteLater()
##		super(FuckDolly, self).closeEvent(event)

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		if e.key() == QtCore.Qt.Key_Escape:
			self.close()
			self.hide()
		if e.key() == QtCore.Qt.Key_Tab:
			print 'TAB', self.lineEdit().text()
			self.close()
		if e.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return):
			print 'ENTER', self.lineEdit().text()
			self.close()

	def event(self, event):
		"""Make tab trigger returnPressed

		Also emit signals for the up/down arrows, and escape.
		"""

		is_keypress = event.type() == QtCore.QEvent.KeyPress

		if is_keypress and event.key() == QtCore.Qt.Key_Tab:
			# Can't access tab key in keyPressedEvent
			self.fuckYeah.emit(self.lineEdit().text())
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Escape:
			print 'ESCAPE'
			self.hide()
			return True

		else:
			return super(FuckDolly, self).event(event)

