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
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.columns as qgrid_columns

COLORS = {
    'grey': Color2('grey'),
    'red': Color2('grey'),
    'yellow': Color2('yellow')
}

LAZY_VERSIONS = False
LAZY_ERRORS = False

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
NAG = qshot.loggers.annoying_logging['Version.cell']



class VersionCountColumn(qgrid_columns.Column):
	_defaults = {
	    'datatype':   'int',
	    'name':       'version_count',
	    'nicename':   'Version Count',
	    'FANCY_NEW': True,
	    'width': 30
	}
	__debug = qshot.loggers.register_logger('qshot.entities.version.page.version_cell.VersionCountColumn').debug
	def __init__(self, *args, **kwargs):
		if NAG:
			self.__debug('')
		super(VersionCountColumn, self).__init__(*args, **kwargs)

class VersionCodeCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()
		import qshot.entities.version.page.version_columns as version_columns
		try:
			version_columns.CODE_setDATA(self)
		except:
			self.value_display = self._rowSourceData['code']

		self._cellTime = time.time()-tm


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
	    'name':       'version_errors',
	    'nicename':   'Render Errors',
	    'html':       True,
	    'wordwrap':   True,
	    'editable':   False,
	    'FANCY_NEW': True,
	    'width': 230
	    #` 'cellDelegateClass': qgrid_delegates.HtmlDelegate
	}
	__debug = qshot.loggers.register_logger('qshot.entities.version.page.version_cell.VersionErrorsColumn').debug
	def __init__(self, *args, **kwargs):
		if NAG:
			self.__debug('')
		super(VersionErrorsColumn, self).__init__(*args, **kwargs)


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
	    'FANCY_NEW':  True,
	    'width':      230,
	    'showCellTooltip':True,
	    #` 'cellDelegateClass': qgrid_delegates.HtmlDelegate
	}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		data = rowDataX.copy()

		tm = time.time()
		key = colConfigX.code
		if key not in rowDataX:
			return self._empty

		VERSION = rowDataX[key]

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
		#summary_html, summary_data = self.get_version_summary(rowDataX)

		if 'versions' in rowDataX:
			all_versions = rowDataX['versions']
		else:
			all_versions = rowDataX[colConfigX.code]

		summary_html, summary_data = \
		    summary.get_version_summary(rowDataX[colConfigX.code], all_versions)


		#self.value_display = str(round(time.time()-tm, 4)) + ' !@! ' + summary_html
		#self.value_display = summary_html

		self.set_color()
		self._cellTime = time.time()-tm

		entry = {
			    'value':   VERSION,
		        'summary_data': summary_data,
			    'display': summary_html,
		        'edit':    None,
		        'group':   data['code'],
		        'sort':    str(data['version_latest']['newest']),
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
			self.textColor = COLORS['grey']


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



class VersionErrorsCell(qgrid_data.Cell):
	_required_keys = ('backgroundColor',)
	_lazySetData = LAZY_ERRORS # TODO: GOTTA LOAD ALL WHEN SORTING

	def setCellData(self):
		tm = time.time()
		if self._rowSourceData['entity_type'] != 'Version':
			VERSION = self._rowSourceData['version_latest']
		else:
			VERSION = self._rowSourceData # Version

		if VERSION=='deferred_load':
			return ''

		if VERSION in (None, []): # oh what the fuxk. Why suddenly [] - yeah cause of reader, shouyld never be none?
			self.value, self.value_sort,  self.value_display = None, '',''
			self._cellTime = time.time()-tm
			return

		self.value_sort = self.value_display = ''

		self.value = None
		if (VERSION is not None and VERSION['errors']):
			errors = []

			for i, e in enumerate(errors):
				if not e.startswith('#'):
					errors[i] = '#9:'+e
				errors.sort()# = [e for e in sorted(errors.split(';;')) if e]
			self.value_sort = str(errors)
			err = []
			for line in errors:
				if not line:
					continue
				if line.startswith('#1'):
					err.append('<font color=red>%s</font>'%line[3:])
				elif line.startswith('#2'):
					err.append('<font color=yellow>%s</font>'%line[3:])
				else:
					err.append(line[3:])
			self.value_display = '<br>'.join(err)
			self.value = VERSION

		self._cellTime = time.time()-tm


# todo: VersionCountCell shows TOTAL cvount.
# todo: move version count to reader
class VersionCountCell(qgrid_data.Cell):
	_required_keys = ('backgroundColor',)
	_lazySetData = LAZY_ERRORS # TODO: GOTTA LOAD ALL WHEN SORTING

##	__debug = qshot.loggers.register_logger('qshot.entities.version.page.version_cell.VersionCountCell').debug
##	def __init__(self, *args, **kwargs):
##		if NAG:
##			self.__debug('')
##		super(VersionCountCell, self).__init__(*args, **kwargs)

	def setCellData(self):
		tm = time.time()
		versions = self._rowSourceData['versions']
		if versions=='deferred_load':
			return ''#<font color=darkGrey>Loading...</font>'
		self.value_display = str(len(versions))
		self.value_sort = len(versions)
		self.value = versions

		self._cellTime = time.time()-tm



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
##	def paint(self, painter, option, index):
##		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
##
##		step = (rowDataX['step'] \
##		        if rowDataX['master'] else 'none')
##		if step not in self._icons:
##			self._icons[step] = self._get_master_icon(step)
##		cellDataX['display'] = self._icons[step]
##
##		# DONT Call CheckboxDelegate.paint, call that class' parent's paint method
##		qgrid_delegates.ImageDelegate.paint(self, painter, option, index,
##		                                          self._icons[step] )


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



#VersionColumn._defaults['cellClass'] = VersionSummaryCell
VersionErrorsColumn._defaults['cellClass'] = VersionErrorsCell
VersionCountColumn._defaults['cellClass'] = VersionCountCell


def _versionSizeSetter(itemX, rowObjectX, colConfigX, rowDataX):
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