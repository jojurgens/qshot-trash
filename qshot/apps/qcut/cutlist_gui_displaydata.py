import os, sys, time
import treeview.data
from treeview._import_modules import *
from treeview._import_modules import _QBrush, _QColor

here = os.path.dirname(os.path.dirname(__file__))
sys.path.append(here)
from qshot.lib.edl.timecode import f2t
del(sys.path[-1], here)


class DisplayData(treeview.data.DisplayData):

	def __init__(self, data, idField='id', **kwargs):
		# call parent class
		super(DisplayData, self).__init__(data, idField=idField, **kwargs)

		# Add summary fields. These are pairs of values, shown on two lines.
		# They aren't defined by CutList, as they aren't used anywhere else.
		for row in self.data:
			for displayField, sourceValue1, sourceValue2 in (
			    ('cut', 'cut_in', 'cut_out'),
			    ('cut_orig', 'cut_in_orig', 'cut_out_orig'),
			    ('edit', 'edit_in', 'edit_out'),
			    ('gap', 'gap_before', 'gap_after'),
			    ('audio_offset', 'audio_in', 'audio_out'),
			    ('head/tail', 'head_in', 'tail_out'),
			    ('duration', 'duration', 'seconds')):
				displayValue = '%s\n%s' % (row[sourceValue1]['value_display'],
				                           row[sourceValue2]['value_display'])
				row[displayField].update({
				    'value': (row[sourceValue1]['value_display'],
				              row[sourceValue2]['value_display']),
				    'format': '%s\n%s',
				    'isCellConfig': True,
				    #'value_display': displayValue,
				    'align': Qt.AlignRight | Qt.AlignVCenter,
				    'editable': False
				})

		# make shotname bold
		for row in self.data:
			row['name']['font'] ={
	            'bold': True
	        }

##		# debug: make list 100 times longer
##		datas = self.data[:]
##		for i in range(1000):
##			if i == 4000:
##				break
##			for d in datas:
##				self.data.append(d.copy())
##		for i, d in enumerate(self.data):
##			d['cut_order'] = d['cut_order'].copy()
##			d['cut_order']['value_display'] = i


	def setText(self, key, row):
		#cell = data.copy()
		super(self.__class__, self).setText(key, row)
		cell = row[key]
		text = cell[TEXTKEY]
		cell['value_edit'] = text

		if key=='name' and not text:
			cell['value_display'] = 'MISSING' # column::required
			cell['value'] = 'MISSING' # get rid of this

		elif key in ('file_info', 'extra'):
			cell['value_display'] = '...'

		elif key in ('clip_orig', 'clip'):
			cell['value_display'] = text.split('/')[-1].split('\\')[-1]

		elif key=='create':
			cell['value_display'] = ''

		elif key=='thumbnail':
			cell['value_display'] = ''


	def setAlign(self, row):
		super(self.__class__, self).setAlign(row)

		row['seconds']['align'] = Qt.AlignRight | Qt.AlignVCenter
		row['extra']['align']   = Qt.AlignCenter | Qt.AlignVCenter

	def setThumbnail(self, row):
		tm = time.time()
		from qshot.lib.qpath import Path

		if 'thumbdir' in self._args:
			thumbnail = unicode(self._args['thumbdir']) + '/' + row['name']['value'] + '.jpg'
		else:
			return #fix this! args are lost on reload

		if not os.path.exists(thumbnail): # fullres
			#thumbnail = row['thumbnail'][TEXTKEY]

			thumbnail = Path(row['thumbnail'][TEXTKEY]) # seq_shot.jpg
##			return str(src)
##			if src.exists() or src.newer(thumbnail):
##				try:
##					src.copy(thumbnail.replace('/128/', '/full/'))
##					print 'copy', src, thumbnail.replace('/128/', '/full/')
##					thumbnail = src
##				except:
##					pass
##
##			# lowres, seq_framenum.jpg
##			thumbnail2 = Path(Path(self._args['thumbdir']),
##			                  Path(row['thumbnail'][TEXTKEY]).name)
##
##			if not os.path.exists(thumbnail2):
##				src = Path(row['thumbnail'][TEXTKEY]) # seq_shot.jpg
##				if src.exists() or src.newer(thumbnail2):
##					try:
##						print src, '->', thumbnail2
##						src.copy(thumbnail2.replace('/128/', '/full/'))
##						print 'copy', src, thumbnail2.replace('/128/', '/full/')
##						thumbnail2 = src
##					except:
##						pass
##
##				if not hasattr(self, '_thumbnailWarning'):
##					print 'No thumbnails found. Using fullres'
##					self._thumbnailWarning = True

		icon = QtGui.QIcon()
		pixMap = QtGui.QPixmap(thumbnail)#, QtCore.QSize(360, 220))
		#pixMap.scaled(QtCore.QSize(360, 220))
		#pixMap.width(444)
		icon.addPixmap(pixMap, QtGui.QIcon.Normal, QtGui.QIcon.Off)
		pixMap.scaled(60, 40, QtCore.Qt.KeepAspectRatio)
		row['thumbnail']['image'] = icon
		row['thumbnail']['tooltip'] = str(thumbnail)
		row['thumbnail']['pixmap'] = pixMap
		row['thumbnail'][TEXTKEY] = ''

		self.timing['setThumbnail'] += time.time()-tm


	def setColor(self, what, row):
		if what=='textColor':
			self.setTextColor(row)
		else:
			self.setBackgroundColor(row)


	def setTextColor(self, row):
		'''Set text colors based on values for certain fields (ie red if wrongly
		formatted shot name). Sets colors for both standard and dark gui.'''

		def _colors(first, second):
			# Returns colors for standard and dark theme.'''
			return (_QBrush(_QColor(*first)), _QBrush(_QColor(*second)))

		tm = time.time()
		red  = _colors((255,0,0), (255,0,0))
		grey = _colors((133,133,133), (133,133,133))

		if not row['create']:
			# set all columns to grey if create checkBox is off
			for k in s:
				row[k]['textColor'] = _colors(*grey)
		else:
			# Highlight shot names that have wrong formatting (extract)
			sn = row['name']['value_display']
			if sn == 'MISSING':
				#continue # big buck bunny first load bug FUCK
				row['name']['textColor'] = red
			else:
				try:
					if sn[0] != 'q' or sn[7] != 's' or len(sn) != 13:
						row['name']['textColor'] = red
				except:
					row['name']['textColor'] = red

##			if row[0]['cut_in'][TEXTKEY] < 1001:
##				# set all cut in/out to red if first shot starts at less than 1001
##				# AND NOT solan
##				for k in ('cut_in', 'cut_out'):
##					row[k]['textColor'] = red

			# Highlight duratiom if cut and edit length dont match
			v = TEXTKEY
			if all([(val is not None) for val in (row['cut_out'][v], row['cut_in'][v])]):
				duration_cut  = (row['cut_out'][v]  - row['cut_in'][v]  - 1)
				duration_edit = (row['edit_out'][v] - row['edit_in'][v] - 1)
				if duration_cut != duration_edit:
					row['duration']['textColor'] = red
					row['duration']['font'] = {'bold': True}
					row['duration']['tooltip'] = ((
						'Cut/Edit length mismatch.\n'
						'Cut length: %s\n' % duration_cut +\
						'Edit length: %s\n' % duration_edit +\
						'Difference: %s frames' % (duration_edit-duration_cut)))

		self.timing['setTextColor'] += time.time()-tm

	'''
			# light row > windows theme / maya theme
			if s['name']['value_display'] == 'MISSING':

				s['name'][bg] = (
					[(55, 55, 255), (55, 55, 255)],
					[(55, 55, 255), (55, 55, 255)])
			s['cut_in'][bg] = s['cut_out'][bg] = (
				[(228, 228, 240), (36,42,51)],
				# dark row > windows theme / maya theme
				[(222, 222, 240), (31,37,44)])
			s['edit_in'][bg] = s['edit_out'][bg] = (
				[(242, 227, 225), (36,50,38)],
				[(237, 219, 216), (33,45,32)])
			s['duration'][bg] = (
				[(228,242,225), (50,36,48)],
				[(219,237,216), (44,32,45)])
	'''

	def setBackgroundColor(self, row):
		def _colors(first, second):
			# Returns colors for alternating light and dark row, and for standard
			# and dark theme.'''
			return ([ _QBrush(_QColor(*first[0])),  _QBrush(_QColor(*first[1])) ],
				    [ _QBrush(_QColor(*second[0])), _QBrush(_QColor(*second[1])) ])

		tm = time.time()
		bg = 'backgroundColor'

		# light row > windows theme / maya theme
		if row['name']['value_display'] == 'MISSING':
			row['name'][bg] = _colors(
		        [(55, 55, 255), (55, 55, 255)],
		        [(55, 55, 255), (55, 55, 255)])

		row['cut'][bg] = row['cut_in'][bg] = row['cut_out'][bg] =\
		    _colors(
		        [(228, 228, 240), (36,42,51)],
		        # dark row > windows theme / maya theme
		        [(222, 222, 240), (31,37,44)])

		row['edit'][bg] = row['edit_in'][bg] = row['edit_out'][bg] =\
		    _colors(
		        [(242, 227, 225), (36,50,38)],
		        [(237, 219, 216), (33,45,32)])

		row['duration'][bg] = row['seconds'][bg] =\
		    _colors(
		        [(228,242,225), (50,36,48)],
		        [(219,237,216), (44,32,45)])

		self.timing['setBackgroundColor'] += time.time()-tm

	def setTooltip(self, row):
		tm = time.time()
		fps = self._args.get('fps', '')

		for k in row:
			if row[k]['tooltip']:
				continue
			if k in ('cut_in', 'cut_out', 'edit_in', 'edit_out', 'source_in', 'source_out',
			         'global_in', 'global_out', 'cut_in_orig', 'cut_out_orig',
			         'edit_in_orig', 'edit_out_orig', 'duration'):

				if row[k][TEXTKEY]:
					try:
						timecode = str(f2t(row[k][TEXTKEY], fps))
						self.timing['timecodes'].append((row['name'], k, timecode))
						row[k]['tooltip'] = '%s (%s fps)' % (timecode, fps)
					except Exception as err:
						row[k]['tooltip'] = str(err)
				else:
					row[k]['tooltip'] = ''
			elif DEV:
				row[k]['tooltip'] = pprint.pformat

		row['extra']['tooltip'] = pprint.pformat#(row['extra']['value'])
		#row['file_info']['tooltip'] = row['file_info'][TEXTKEY]
		if row.get('duration_summary'):# todo why is this missing with empty list
			row['duration']['tooltip'] = row['duration_summary'][TEXTKEY]

		for k in ('cut_in', 'cut_out'):
			if row[k]['tooltip']:
				row[k]['tooltip'] += '\n\n'
			row[k]['tooltip'] += '''\
The in/out point of the shot in the Maya timeline, exluding
heads and tails. Or maybe including, Fuck if I know. '''
##						The Maya frame numbers will (normally) correspond with
##the frame numbering when rendering.
##
##      source_in <-------------------------><-----------------------------> source_out
##head_in----> <-------cut_in      cut_out-------> <----tail_out
##                        <-------edit_in               edit_out-------->
##                       |--------------|------------------------------------------------|-------------|
##                       |--------------|------------------------------------------------|-------------|

		for k in ('edit_in', 'edit_out'):
			if row[k]['tooltip']:
				row[k]['tooltip'] += '\n\n'
			row[k]['tooltip'] += '''\
The shot's absolute position, relative to the sequence.'''

		for k in ('global_in', 'global_out'):
			if row[k]['tooltip']:
				row[k]['tooltip'] += '\n\n'
			row[k]['tooltip'] += '''\
The shot's absolute position, relative to the entire project.'''

		for k in ('source_in', 'source_out'):
			if row[k]['tooltip']:
				row[k]['tooltip'] += '\n\n'
			row[k]['tooltip'] += '''\
The part of the shot that is used in the edit. Unless the
editor has changed it, this is the same as cut_in/cut_out.
If the shot has been shortened in the edit, the reduntant
frames are put in head_in/tail_out.'''

		self.timing['setTooltip'] += time.time()-tm

