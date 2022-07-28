from __future__ import print_function
from __future__ import division
from qshot.qt import QtGui, QtCore, Qt

TEXT = """
ssdfhsjdhfawiohlsjkcnhrtleiqufwqwueilfhfhlwqiuerfq3uwhi
#LoremIpsumDolorSitAmetConsectetuerAdipiscingElitAeneanCommodoLigulaEgetDolor
#
Sit amet, an qui doctus sea ei. Tale eu mea, eu mei vim  et per, an eam.
Ad per te has, sit et lorem cu cum. Omnis per ea, has id ius, ea scripta his
soleat ex sed, at qui cibo est possim in.
#
ssdfhsjdhfawiohlsjkcnhrtleiqufwqwueilfhfhlwqiuerfq3uwhi LoremIpsumDolorSitAmetConsectetuerAdipiscingElitAeneanCommodoLigulaEgetDolor
#
""".strip().replace('\n', ' ').replace('  ', ' ').replace('#','\n')

class WordWrapWidget(QtGui.QWidget):
	"""
	Calculate wordwrap with QFontMetrics rather than using a QTextDocument
	for wordwrap. QTextDocument is dog slow and can cause memory leaks if not
	handled properly.

	Html is not supported.

	TODO: Deal w backslah/forward slash
		  Allow breaking anywhere when only one word on line (Qt default)
		  Consider supporting some kind of word wrap library?
	"""
	# Todo: Store the wrapped text, then check each time if either text or rect
	# have changed. If not, just reuse the previous result
	def __init__(self, parent=None, text=TEXT):
		self._metrics = None
		self._lineHeight = None
		self._margin_left = 2
		self._margin_right = 2
		self._horizontal_align = Qt.AlignLeft
		self._vertical_align = Qt.AlignTop
		self._text = text
		self._font = QtGui.QFont()
		self._font.setPointSize(16)

		self._wrappedTextCache = {}

		super(WordWrapWidget, self).__init__(parent)
		self

	def paintEvent(self, paintEvent):
		#super(WordWrapWidget, self).paintEvent(paintEvent)
		text = self._text

		painter = QtGui.QPainter()
		painter.begin(self)
		painter.setFont(self._font)

		rect = self.rect()

		#painter.setPen(fontColor.toRgb())
		if not self._metrics:
			# Store metrics for painter's font the fist time this method is called
			self._metrics = QtGui.QFontMetrics(painter.font())
			self._lineHeight = self._metrics.height()
		metrics = self._metrics

		rectWidth = rect.width() - self._margin_left - self._margin_right
		rectHeight = rect.height()

		maxLines = rectHeight // self._lineHeight
		wordWidths = self._getWordWidths(text, metrics)

		LINES = []
		currentLine = []
		currentLineWidth = 0
		for i, (wordWidth, wordStripped, word) in enumerate(wordWidths):
			print("'%s'"%word, wordWidth, wordStripped, currentLineWidth)
			if '\n' in word and not word.strip():
				if currentLine:
					LINES.append(''.join(currentLine))
				LINES.append('')
				currentLine = []
				currentLineWidth = 0
			elif currentLineWidth + wordWidth <= rectWidth:
				# There is room for current word on current line
				currentLine.append(word.strip())
				# Add current word's width to current line's width
				currentLineWidth += wordWidth
			elif currentLineWidth + wordStripped <= rectWidth:
				# Last word will fit when leaving out trailing spaces
				currentLine.append(word)
				#currentLineWidth += wordWidth
				if len(LINES)==maxLines:
					break
				LINES.append(' '.join(currentLine))
				currentLine = []
				currentLineWidth = 0
			elif currentLineWidth + wordWidth > rectWidth:
				# First word is too long, so break it where ever
				split_word = [{'chunk':'', 'width': 0}]
				#characters = word.split()

				for x in list(word):
					char_width = metrics.width(x)
					if char_width + split_word[-1]['width'] < currentLineWidth:
						split_word[-1]['chunk'] += x
						split_word[-1]['width'] += char_width
					else:
						split_word.append({'chunk':x, 'width': char_width})

				# Todo: better breaking if possible, like if separator character
				# or a capital letter in a CamelCase word is near the end of the line
				#currentLine.append('LONG WORD')
				currentLine.append(split_word[0]['chunk'])
				LINES.append(' '.join(currentLine))
				for line in split_word[1:]:
					LINES.append(''.join(line['chunk']))
				LINES.pop(-1)
				currentLine = [''.join(split_word[-1]['chunk'])]
				currentLineWidth = split_word[-1]['width']
			elif len(LINES)==0 and i==0:
				# First word is too long, so break it where ever
				# Todo: better breaking if possible, like if separator character
				# or a capital letter in a CamelCase word is near the end of the line
				currentLine.append(word)
				currentLineWidth += wordWidth
			else:
				if len(LINES)==maxLines:
					break
				LINES.append(' '.join(currentLine))
				currentLine = [word]
				currentLineWidth = wordWidth
		LINES.append(''.join(currentLine))

		textRect = QtCore.QRect(rect.x() + self._margin_left,
		                        rect.y() + 2,
		                        rectWidth,
		                        rectHeight) # rectHeight not -10, because the row might not be high enough for this

		painter.drawText(rect.x() + self._margin_left,
		                        rect.y() + 2,
		                        rectWidth,
		                        rectHeight,
	                     self._vertical_align | self._horizontal_align,
	                     '\n'.join(LINES))
		#self.__timing4(tmm, TM)
		painter.end()

	def _getWordWidths(self, text, metrics):
		wordWidths = []
		if ':' in text and ('/' in text or '\\' in text):
			# todo: specify in columnConfig if this is a path, oh and win/lin slash setting
			text = text.replace('/','\\') # if nt
			separatorWidth = metrics.width('\\')
			for x in text.split('\\'):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth+separatorWidth, wordWidth, x+'\\'])
			wordWidths[-1][2] = wordWidths[-1][2][:-1]
		elif ' ' in text:
			separatorWidth = metrics.width(' ') # separatorWIdth is width of single space
			for x in text.split(' '):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth+separatorWidth, wordWidth, x+' '])
		elif '_' in text:
			separatorWidth = metrics.width('_')
			for x in text.split('_'):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth+separatorWidth, wordWidth, x+' '])
			wordWidths[-1][2] = wordWidths[-1][2][:-1]
		else:
			for x in list(text):
				wordWidth = metrics.width(x)
				wordWidths.append([wordWidth, wordWidth, x])
		return wordWidths


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = WordWrapWidget()
	widget.show()
	app.exec_()