import time
import datetime as dt
import qshot
from qshot.qt import QtCore, QtGui
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
from qshot.qt.color import Color2
import qshot.icons2 as qicons
from qshot import Path
import qshot.entities.version.summary as summary
import qshot.loggers as loggers

import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.columns as qgrid_columns

_COLORS = {
    'grey': Color2('grey'),
    'red': Color2('grey'),
    'yellow': Color2('yellow')
}

_LAZY_VERSIONS = False
_LAZY_ERRORS = False

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
NAG = qshot.loggers.annoying_logging['Version.cell']


class TakeCodeCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()
		import qshot.entities.version.page.version_columns as version_columns
		try:
			version_columns.TAKE_CODE_setDATA(self)
		except:
			self.value_display = self._rowSourceData['code']
		self._cellTime = time.time()-tm


class VersionErrorsColumn(qgrid_columns.Column):
	_defaults = {
	    'datatype':   'str',
	    #'name':       'version_errors',
	    #'nicename':   'Render Errors',
	    'html':       True,
	    'wordwrap':   True,
	    'editable':   False,
	    #'FANCY_NEW': True,
	    #'width': 230
	    #` 'cellDelegateClass': qgrid_delegates.HtmlDelegate
	}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		if rowDataX['entity_type'] != 'Version':
			version = rowDataX[colConfigX.code]
		else:
			version = rowDataX # Version

		if version=='deferred_load':
			return ''

		if version in (None, []):
			return self._empty

		if 'errors' in version:
			qshot.RAISE_HELL('errors in version, should just be _errors?')
		#	errors = version['errors']
		#else:
		errors = version['_errors']
		if not version['_errors']:
			return self._empty

		errors = sorted([x for x in version['_errors'].split('#') if x])

		result = {'value':'', 'display': '', 'sort': ''}

		error_text = []
		for line in errors:
			if line.startswith('1:'):
				##error_text.append('<font color=orange>%s</font>'%line[2:])
				error_text.append(line[2:])
			elif line.startswith('2:'):
				##error_text.append('<font color=yellow>%s</font>'%line[2:])
				error_text.append(line[2:])
			else:
				error_text.append(line[2:])
		return {
		    'value': version['_errors'],
		    'display': '<font color=pink>%s</font>' % ('<br>'.join(error_text)).replace(';;',''),
		    'sort': errors[0],
		    'group': errors[0]
		}


class VersionColumn(qgrid_columns.Column):
	__debug = qshot.loggers.register_logger('qshot.entities.version.page.version_cell.VersionColumn').debug

	_defaults = {
	    'datatype':   'str',
	    'name':       'image_sequence',
	    'nicename':   'Current Version',
	    'html':       True,
	    'wordwrap':   False,
	    'editable':   False,
	    'copyText':   False,
	    #'FANCY_NEW':  True,
	    'width':      230,
	    'showCellTooltip':True,
	    #` 'cellDelegateClass': qgrid_delegates.HtmlDelegate
	}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		data = rowDataX.copy()

		tm = time.time()

		if colConfigX.code not in rowDataX:
			return self._empty

		VERSION = rowDataX[colConfigX.code]

		if VERSION in (None, [], {}):
			return self._empty
		if VERSION == 'deferred_load':
			return {'value':   'deferred_load',
			        'display': '',
			        'edit':    'deferred_load',
			        'group':   'deferred_load',
			        'sort':    'deferred_load',
			        'hello':   'qewr2r21'
			}
		#print VERSION['code']

		self.value = VERSION
		self.value_sort,  self.value_display = '',''

		# todo: Default version sorting is by date - add more sort options, like Tasks used to have
		self.value_sort = str(VERSION['newest'])

		if 'versions' in rowDataX and rowDataX['entity_type'] != 'PlayItem':
			if rowDataX['versions']=='deferred_load' and rowDataX['entity_type']=='Shot':
				# `versions` is not supposed to be set on shots - just ignore for now
				all_versions =  rowDataX[colConfigX.code]
			else:
				# What's this good for?
				qshot.RAISE_HELL('asdfcasdfsdf')
			all_versions = rowDataX['versions']
		else:
			all_versions = rowDataX[colConfigX.code]

		summary_html, summary_data = \
		    summary.get_version_summary(rowDataX[colConfigX.code], all_versions)

		self.set_color()
		self._cellTime = time.time()-tm

		entry = {
			    'value':   VERSION,
		        'summary_data': summary_data,
			    'display': summary_html,
		        'edit':    None,
		        'group':   data['code'],
		        'sort':    str(data[colConfigX.code]['newest']),
		        'hello':   'qewr2r2'
			}
		return entry

##	def get_version_summary(self, colConfigX, rowDataX):
##		text = ''
##		if 'versions' in rowDataX:
##			all_versions = rowDataX['versions']
##		else:
##			all_versions = rowDataX[colConfigX.code]
##
##		text, data = summary.get_version_summary(rowDataX[colConfigX.code], all_versions)
##		if NAG:
##			self.__debug('Summary length: %i' % len(text))
##		return text, data


	def set_color(self):
		if self.value and getattr(self.value, '_placeholder', None):
			#if 'VERSION' in self.value_display:
			self.textColor = _COLORS['grey']


	def get_tooltip(self):
		return summary.get_tooltip(self.value)
##		self.__debug('')
##		try:
##			pth = Path(self.value['path_full'])
##			parentdir = pth.parent
##			filename = pth.name
##			summary = self.value_display
##			return '{parentdir}<br>{filename}<br>{summary}'\
##		           .format(parentdir=pth.parent,
##		                   filename=pth.name,
##		                   summary=self.value_display)
##		except Exception as err:
##			return 'tooltip error:' + str(err)


	def inject(self, value, *swallow):
		# todo 2013: inject source data elsewhere! NO, self._rowSourceData is a COPY!
##		try:
##			self.__debug('inject version: %s %s' % (value['code'], value['id']))
##		except:
##			self.__debug('inject version')
		self._rowSourceData['version_latest'] = value
		#self.value = value
		#self.setCellData(value)

	def inject_take_shitbang(self, value):
		# todo 2013: inject source data elsewhere! NO, self._rowSourceData is a COPY!
		self.__debug(value)
		self._rowSourceData['version_latest'] = value
		self.value = value
		if not self._lazySetData:
			self.setCellData()



class EntityCell(qgrid_data.Cell):
	_required_keys = ('backgroundColor',)

	def setCellData(self):
		tm = time.time()

		shot = self._rowSourceData['shot']
		if shot:
			self.value_display = shot['code']
			self.value_sort = shot['code']
			self.value = shot
		else:
			self.value_display = 'Error: Not linked to shot'
			self.value_sort = 'Error: Not linked to shot'
			self.value = 'Error: Not linked to shot'

		self._cellTime = time.time()-tm


class VersionMasterDelegate(qgrid_delegates.CheckBoxDelegate):
	_icons = {}
	# custom icon disabled
	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		step = (rowDataX['step'] \
		        if rowDataX['master'] else 'none')
		if step not in self._icons:
			self._icons[step] = self._get_master_icon(step)
		cellDataX['display'] = self._icons[step]

		# DONT Call CheckboxDelegate.paint, call that class' parent's paint method
		qgrid_delegates.ImageDelegate.paint(self, painter, option, index,
		                                    self._icons[step] )

	def _get_master_icon(self, step):
		#if step in ('layout','block','anim'):
		#	icon = qicons.gui.checkbox_12_grey
		if step in ('','none',None):
			icon = qicons.gui.transparent
		elif step in ('light','render'):
			icon = qicons.gui.checkbox_12_blue
		elif step == 'comp':
			icon = qicons.gui.checkbox_12_green
		else:
			icon = qicons.gui.checkbox_12_grey
		return icon


def _dataGetter_versionSize(itemX, rowObjectX, colConfigX, rowDataX):
	value = rowDataX[colConfigX.code]
	entry = {'value': value,
	         'sort': value,
	         'edit': value}
	if value:
		sizestr = pathstr.size_pretty(None, value)
		entry['display'] = sizestr
		if value < 1048576:
			entry['group'] = 'Less than 1 mb'
		elif value < 10485760:
			entry['group'] = '10-100 mb'
		elif value < 104857600:
			entry['group'] = '10-100 mb'
		elif value < 524288000:
			entry['group'] = '100-500 mb'
		elif value < 524288000:
			entry['group'] = '100-500 mb'
		elif value < 1073741824:
			entry['group'] = '500 mb-1 gb'
		else:
			entry['group'] = sizestr.split('.')[0]+' gb'
		entry['groupSort'] = value
		return entry

class VersionErrorCell(qgrid_data.Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_display = ''
		if self.value:
			self.value_display = self.value_edit = ', '.join(self.value)
		self.value_sort = self.value_display

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data