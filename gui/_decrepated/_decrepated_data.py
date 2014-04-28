import os, sys, time, datetime

import qshot.config as CONFIG
import qshot.qgrid.data
from qshot.qgrid._import_modules import *
import qshot.lib.helpers as h
from qshot.edl.timecode import f2t
import qshot.config as config
import qshot.qt.icons as qicons

from qshot.gui.datatypes.status import StatusCell
from qshot.gui.datatypes.task import TaskCell


def _colors(first, second):
	# Returns colors for standard and dark theme.'''
	return (QtGui.QBrush(QtGui.QColor(*first)), QtGui.QBrush(QtGui.QColor(*second)))

class DisplayData(qshot.qgrid.data.DisplayData):
	pass

class PEKKA(object):

	status_icons = qicons.StatusIcons()

	def statusCell(self, row, cell):
		name = cell['_column']['name']
		#cell = row[name]
		row[name] = StatusCell(row[name], None)

	def taskCell(self, row, cell):
		columnconfig = cell['_column']
		name = columnconfig['name']
		step = columnconfig['step']
		cell = row[name]

		if not row.get('tasks'):
			# probably not loaded yet
			row[name] = TaskCell(row[name], None)
			return

		task = row['tasks'][step]
		if not task:
			row[name] = TaskCell(row[name], None)
			return

		if isinstance(row[name], TaskCell):
			row[name].set_data(task)
		else:
			row[name] = TaskCell(cell, task, columnconfig)

	def set_taskcell_data(self, row, colname, task):
		cell = row[colname]
		row[colname].set_data(task)
		1


	def setText(self, key, i, row):

		cell = row[key]
		cock = cell['_column']
		datatype = cell['_column']['datatype']
		if cell['_column']['datatype'] in ('task', 'task2'):
			self.taskCell(row, cell)
			return
##
##		if cell['_column']['datatype'] == 'status':
##			self.statusCell(row, cell)
##			return

		text = cell[TEXTKEY]

		#cell['value_edit'] = text

		super(DisplayData, self).setText(key, i, row)

		if key=='blast_render':
			try:
				blast, text = self.get_playblast_info(row, False)
				cell['value_display'] = text # column::required
				cell['value'] = blast
			except Exception as err:
				cell['value_display'] = ''
				cell['value'] = ''

		if text is None:
			return

		if key=='name' and not text:
			cell['value_display'] = 'MISSING' # column::required
			cell['value'] = 'MISSING' # get rid of this

		elif key in ('file_info', 'extra'):
			raise Exception("('file_info', 'extra')")

		elif key in ('clip_orig', 'clip'):
			cell['value_display'] = text.split('/')[-1].split('\\')[-1]

		elif key=='create':
			cell['value_display'] = ''

		elif key=='thumbnail':
			cell['value_display'] = ''

		if key=='image_sequence':
			self.setText_imseq_html(row)

	def get_playblast_info(self, row, include_path):
		info = None
		if 'step' not in row:
			return '', ''
		if row['step'] in ('block','anim'):
			info = row.get('playblast')
		else:
			info = row.get('render')

		if not info:
			return '',''

		date = info['timesubmit'] and info['timesubmit'] or info['timefinished']
		dateonly = date.split(' ')[0]
		machine = info.get('machine', 'unknown')
		user    = info.get('user', 'unknown')
		svn     = info.get('svn', 'unknown')
		if row['step'] in ('light','render') and info.get('svn_anim'):
			svn = '%s/%s' % (info.get('svn_anim'),info.get('svn_light'))
		ago = h.time_ago(date)

		text = '''
<b>Date:</b> %(dateonly)s<br>
(%(ago)s)<br>
<b>Svn:</b> %(svn)s<br>
<b>User:</b> %(user)s<br>''' % locals()

		if include_path:
			text += '<b>Machine:</b> %s<br>' % (info['machine'] or 'unknown')

		if row['step'] in('light', 'render') and include_path:
			ass = info.get('input','unknown')
			output = info.get('output','unknown')
			arnold_flags = info.get('arnold_flags','unknown')
			range = info.get('range','unknown')
			metadata = info.get('metadata','unknown')

			text += '''
<b>Ass:</b> %(ass)s<br>
<b>Output:</b> %(output)s<br>
<b>Arnold Flags:</b> %(arnold_flags)s<br>
<b>Frame Range:</b> %(range)s<br>
<b>Meta Data:</b> %(metadata)s<br>''' % locals()

		if include_path:
			text += '<b>Path:</b> %s' % info['image_sequence']
		return info, text


	def setText_imseq_html(self, row):
		cell = row['image_sequence']
##		#if cell == '...': #blahrg
##		#	return
##		if 'VERSION' in cell['value'] and 'comp' in cell['value']:
##			cell['value_display'] = '<font color="gray">%s</font>' % cell['value']
##
##		elif row['image_sequence_info']:
##			if row['image_sequence_info']['status']=='missing':#FFB164
##				cell['value_display'] = '<font color="#FF5E5E">%s</font>' % cell['value']
##
##			elif row['image_sequence_info'].get('_local_missing'):
##				cell['value_display'] = '<font color="#FFB164">%s</font>' % cell['value']
##
##			elif row['image_sequence_info'].get('_local_outdated'):
##				cell['value_display'] = '<font color="#CF94B9">%s</font>' % cell['value']
##
##			elif row['image_sequence_info'].get('_loading'):
##				cell['value_display'] = '<font color="grey">%s</font>' % cell['value']


		#if '1.7' not in row['aspect_ratio']['value_display']:
		#	row['aspect_ratio']['textColor'] = (255,0,0)
		if 'aspect_ratio' in row: # not solan
			if '1.7' not in row['aspect_ratio']['value_display']:
				row['aspect_ratio']['value_display'] = '<font color="#FF5E5E">%s</font>' \
					% row['aspect_ratio']['value_display']

	redText  = 'red'
	orangeText ='darkRed'
	blueText = [((0,0,200), (0,0,200)),
		        _colors((0,0,200), (0,0,200))]
	greyText = [((133,133,133), (133,133,133)),
		        _colors((133,133,133), (133,133,133))]


	def setTextColorX(self, i, row):
		'''Set text colors based on values for certain fields (ie red if wrongly
		formatted shot name). Sets colors for both standard and dark gui.'''

		# todo: is any of this color stuff ever touched?

		tm = time.time()

		if '1.7' not in row['aspect_ratio']['value_display']:
			row['aspect_ratio']['textColor'] = self.redText

		if row['create'] is False:
			# set all columns to grey if create checkBox is off
			for k in s:
				row[k]['textColor'] = self.greyText
			return

		if row['image_sequence_info']['missing']:
			row['image_sequence']['textColor'] = self.redText
		if row['image_sequence_info']['local_missing']:
			row['image_sequence']['textColor'] = self.orangeText
		if row['image_sequence_info']['local_outdated']:
			row['image_sequence']['textColor'] = self.orangeText

		sn = row['name']['value_display']
		if sn == 'MISSING':
			#continue # big buck bunny first load bug FUCK
			row['name']['textColor'] = self.redText
		else:
			#if config.check_shotname:
			try:
				# shot name verifier
				if sn[0] != 'q' or sn[7] != 's' or len(sn) != 13:
					row['name']['textColor'] = self.redText
			except:
				row['name']['textColor'] = self.redText

			#if i>0 and self.data[0]['cut_in'][TEXTKEY] < 0:#1001:
			# set all cut in/out to red if first shot starts at less than 1001 NO, ZERO
			for k in ('cut_in', 'cut_out'):
				v = row[k]['value']
				if isinstance(v, (int,float)) and v< 0:
					row[k]['textColor'] = self.redText

		# Highlight duration if cut and edit length don't match
		v = TEXTKEY
		if all([(val is not None) for val in (row['cut_out'][v], row['cut_in'][v])]):

			if isinstance(row['edit_in'][v], (int,float)) and isinstance(row['edit_out'][v], (int,float)):
				duration_cut  = (row['cut_out'][v]  - row['cut_in'][v]  - 1)
				duration_edit = (row['edit_out'][v] - row['edit_in'][v] - 1)

				if duration_cut != duration_edit:
					row['cut_duration']['textColor'] = self.redText
					row['cut_duration']['font'] = {'bold': True}
					row['cut_duration']['tooltip'] = ((
						'Cut/Edit length mismatch.\n'
						'Cut length: %s\n' % duration_cut +\
						'Edit length: %s\n' % duration_edit +\
						'Difference: %s frames' % (duration_edit-duration_cut)))

		if len(self._data_orig)==1:
			return

		if i>0:
			row_previous = self._data_orig[i-1]
		else:
			row_previous = None

		if i<len(self._data_orig)-1:
			row_next = self._data_orig[i+1]
		else:
			row_next = None

		row_this = self._data_orig[i]

		try:
			if row_previous and isinstance(row_this['edit_in'], (int, float))\
			   and row_previous['edit_out'] != (row_this['edit_in']-1): # row_previous['edit_out'], row_this['edit_in']-1
				row['edit_in']['textColor'] = self.redText

			if row_next and isinstance(row_next['edit_in'], (int, float))\
			   and row_next['edit_in'] != (row_this['edit_out']+1):
				row['edit_out']['textColor'] = self.redText
		except:
			pass

		self.timing['setTextColor'] += time.time()-tm


	def setTooltip(self, i, row):
		tm = time.time()
		fps = self._args.get('fps', config.fps)

		import qshot.scratch as scratch
		if CONFIG.reload_scripts: reload(scratch)

		for c in self.columnNames:
			if not isinstance(row[c], dict): # temp hack; version tooltip fix
				continue

			if c=='blast_render':
				try:
					blast, text = self.get_playblast_info(row, True)
					row[c]['tooltip'] = text
					continue
				except Exception as err:
					row[c]['tooltip'] = '%s: %s' % (err.__class__.__name__, str(err))

			if row[c].get('tooltip') is not None:
				continue

			if c in ('cut_in', 'cut_out', 'edit_in', 'edit_out', 'source_in', 'source_out',
					 'global_in', 'global_out', 'cut_in_orig', 'cut_out_orig',
					 'edit_in_orig', 'edit_out_orig', 'cut_duration'):

				if row[c][TEXTKEY]:
					try:
						timecode = str(f2t(row[c][TEXTKEY], fps))
						self.timing['timecodes'].append((row['name'], c, timecode))
						row[c]['tooltip'] = '%s (%s fps)' % (timecode, fps)
					except Exception as err:
						row[c]['tooltip'] = str(err)
				else:
					row[c]['tooltip'] = ''
			else:
				if isinstance(row[c][TEXTKEY], str):
					row[c]['tooltip'] = unicode(row[c][TEXTKEY], 'latin1')
				elif isinstance(row[c][TEXTKEY], unicode):
					row[c]['tooltip'] = row[c][TEXTKEY]
				else:
					row[c]['tooltip'] = unicode(row[c][TEXTKEY])

		if 'extra' in row:
			raise Exception('extra')
			row['extra']['tooltip'] = pprint.pformat # callable
			#row['file_info']['tooltip'] = row['file_info'][TEXTKEY]

		# huh?
		if row.get('duration_summary'):# todo why is this missing with empty list
			raise Exception('duration_summary')
			if isinstance(row['duration_summary'], dict):
				row['cut_duration']['tooltip'] = row['duration_summary'][TEXTKEY]
			else:
				row['cut_duration']['tooltip'] = row['duration_summary']


##		info = row.get('image_sequence_info')
##		if info:
##			render_summary = info.get('summary')
##			if render_summary:
##				row.get('image_sequence')['tooltip'] = render_summary
##				row.get('rendered')['tooltip'] = render_summary

		super(DisplayData, self).setTooltip(i, row)
		self.timing['setTooltip'] += time.time()-tm

import qshot.qt.icons as qicons
class DisplayData_Shot2(DisplayData):

	status_icons = qicons.StatusIcons()

	def __init__(self, *args, **kwargs):
		super(DisplayData_Shot2, self).__init__(*args, **kwargs)
		import qshot.gui.scratch_gui as scratch
		reload(scratch)
		scratch.DisplayData__task(self)


class DisplayData_render(qshot.qgrid.data.DisplayData):
	def setColor(self, i, row, what):
		colors = {
		    'complete': (50,50,100),
		    'blocked': (100,100,40),
		    'failed': (100,50,50),
		    'killed': (75, 60, 40),
		    'running': (122,122,29),
		}
		if isinstance(row['status'], basestring):
			status = row['status']
		else:
			status = row['status']['value']

		color = colors.get(status, (123,123,123))
		qcolor = QtGui.QBrush(QtGui.QColor(*color))

		for cn in self.columnNames:
			row[cn]['_status'] = status
			row[cn]['bgcolor_config'] = color
			row[cn]['backgroundColor'] = ([qcolor,qcolor],[qcolor,qcolor])






	def set_qube(self, qube_info):
		#data = data or self.data()
##		for row in data:
##			#rowdata = row
##			#if '
##			code = row['_SOURCE_DATA']['code']
		#qube_info = celldata#jobs.get(code, '')
		celldata = {}

		if not qube_info:
			for k in ('value', 'value_display', 'value_edit', 'value_sort'):
				celldata[k] = ''
			return celldata

		# data inject
		#row['_SOURCE_DATA']['qube'] = qube_info['info']

		for k in ('value', 'value_display', 'value_edit', 'value_sort'):
			celldata[k] = qube_info['info']

		celldata['value_grouping'] = qube_info['info'].split('\n')[0]
		celldata['tooltip'] = qube_info['tooltip']

		#row['_SOURCE_DATA']['qube'] = qube_info['info']

		# set qube colors
		colors = {
	        'complete': (50,50,100),
	        'blocked': (100,100,40),
	        'failed': (100,50,50),
	        'killed': (75, 60, 40),
	        'running': (122,122,29),
	    }
		status = qube_info['info'].split('\n')[0].split(' ')[-1]

		color = colors.get(status, (123,123,123))
		qcolor = QtGui.QBrush(QtGui.QColor(*color))

		celldata['bgcolor_config'] = color
		celldata['backgroundColor'] = ([qcolor,qcolor],[qcolor,qcolor])

		return celldata

##		self._qube_fetched = True
##
##		if not lazy:
##			self._emit_layoutChanged()

		#if self.model().modelGroupBy == 'qube':
		#	self.model()._initModel(self.columns(), self.data())
		#if lazy:
		#self.model().layoutChanged.emit()
		#else:
		#self._on_data_loaded()
