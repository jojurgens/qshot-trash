from __future__ import division
import time
import datetime as dt
import pprint
import json
from copy import deepcopy

import qshot
from qshot import Path, constants as c
from qshot.lib.qpath import pathstr
from qshot.qt.color import Color2
import qshot.icons2 as qicons
import qshot.entities.version.summary as summary
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.columns as qgrid_columns

_COLORS = {
    'grey': Color2('grey'),
    'red': Color2('grey'),
    'yellow': Color2('yellow')
}

from qshot import loggers
NAG = qshot.config.debug2.ANNOYING_LOGGING['Version.cell']

class VersionErrorsColumn(qgrid_columns.Column):
	_defaults = {
	    'datatype':   'str',
	    'html':       True,
	    'wordwrap':   True,
	    'editable':   False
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
		errors = version['_errors']
		if not version['_errors']:
			return self._empty

		errors = sorted([x for x in version['_errors'].split(c.TAG_SEPARATOR) if x])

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
	_log = loggers.getLogger('qshot.entities.version.page.version_cell.VersionColumn')

	_defaults = {
	    'datatype':   'str',
	    'name':       'image_sequence',
	    'nicename':   'Current Version',
	    'html':       True,
	    'wordwrap':   False,
	    'editable':   False,
	    'copyText':   False,
	    'width':      230,
	    'showCellTooltip':True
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

	def set_color(self):
		## FileSystemVersion/FileSequence._placeholder = False # Not sure, but I think this is used by MovieDrop for gui display
		#qshot.RAISE_HELL('Version._placeholder')
		if self.value and getattr(self.value, '_placeholder', None):
			self.textColor = _COLORS['grey']

	def toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
		return summary.get_tooltip(rowDataX['version_latest'])

	def inject(self, value, *swallow):
		self._rowSourceData['version_latest'] = value

	def serializeColumnValue(self, row):
		if row['entity_type'] in ('CutItem', 'PlayItem'):
			version = row['version']
		else:
			version = row['version_latest']

		if version=='deferred_load':
			return ''
		return version['path_fullres'] or version['path_proxy']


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
		if itemX.isGroupingRow:
			return

		step = (rowDataX['step'] \
		        if rowDataX['master'] else 'none')
		if step not in self._icons:
			self._icons[step] = self._get_master_icon(step)
		cellDataX['display'] = self._icons[step]

		# DONT Call CheckboxDelegate.paint, call that class' parent's paint method
		qgrid_delegates.ImageDelegate.paint(self, painter, option, index,
		                                    self._icons[step] )

	def _get_master_icon(self, step):
		if step in ('','none',None):
			icon = qicons.gui.transparent
		elif step in ('light','render'):
			icon = qicons.gui.checkbox_12_blue
		elif step == 'comp':
			icon = qicons.gui.checkbox_12_green
		else:
			icon = qicons.gui.checkbox_12_grey
		return icon


def dataSetter_versionSize(itemX, rowObjectX, colConfigX, rowDataX):
	value = rowDataX[colConfigX.code]
	entry = {'value': value,
	         'sort': value,
	         'display': '',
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

def _extract_metadata(version):
	if 'metadata' not in version:
		if version['_metadata']:
			version['metadata'] = eval(version['_metadata'])
			metadata = deepcopy(version['metadata'])
			if metadata.keys()==['mov_conversion']:
				metadata = metadata['mov_conversion']

			camera = metadata.get('camera', {})
			if camera.get('horizontalFilmAperture'):
				camera['aspectRatio'] = round(camera.pop('horizontalFilmAperture')
											  / camera.pop('verticalFilmAperture'), 2)
				#camera['filmAperture'] = '%s/%s' % (camera.pop('horizontalFilmAperture'),
				#									camera.pop('verticalFilmAperture'))
			else:
				camera['aspectRatio'] = ''

			if metadata.get('width'):
				metadata['dimensions'] = '{width}x{height}'.format(**metadata)
			else:
				metadata['dimensions'] = ''

			if metadata.get('camera', {}).get('focalLength'):
				metadata['camera']['focalLength'] = round(metadata['camera']['focalLength'], 1)
		else:
			version['metadata'] = {}
	return version['metadata']

def dataSetter_playblast(x, xx, colConfigX, rowDataX):
	metadata = _extract_metadata(rowDataX)

	if not metadata:
		return qgrid_columns.EMPTY_CELL

	col = colConfigX.code
	if '.' in col:
		x, y = col.split('.')
		value = metadata.get(x, {}).get(y, None)
	else:
		value = metadata.get(col)

	if value is None:
		return qgrid_columns.EMPTY_CELL
	else:
		data = {k: value for k in ('value', 'edit', 'sort')}
		data['display'] = str(value) if value is not None else ''
		return data


def dataSetter_date(x, xx, colConfigX, rowDataX):
	value = rowDataX[colConfigX.code]
	if value:
		return {
			'value': value,
			'display': str(value),
			'group': str(value).split(' ')[0],
			'hello':'wdd1'
		}
	else:
		return {
			'value': None,
			'display': '',
			'hello':'wdd1b'
		}

	metadata = _extract_metadata(rowDataX)

	if not metadata:
		return qgrid_columns.EMPTY_CELL

	col = colConfigX.code
	if '.' in col:
		x, y = col.split('.')
		value = metadata.get(x, {}).get(y, None)
	else:
		value = metadata.get(col)

	if value is None:
		return qgrid_columns.EMPTY_CELL
	else:
		data = {k: value for k in ('value', 'edit', 'sort')}
		data['display'] = str(value) if value is not None else ''
		return data


def dataSetter_versionMetaData(x, xx, colConfigX, rowDataX):
	try:
		data = _extract_metadata(rowDataX['version'])
	except:
		data = _extract_metadata(rowDataX)

	if not data:
		return qgrid_columns.EMPTY_CELL
	try:
		import jinja2
	except:
		return {
			'value': '',
			'display': '<pre>%s</pre>' % pprint.pformat(data),
			'hello':'4jr03h'}

	TEMPLATE = """<table style="width:100%" border=0>
	   {% for key, value in data.items() %}
		<tr>
			<th align={{ align }} valign=top width=15> {{ key }}: </th>
			<td> {{ value }} </td>
		</tr>
	   {% endfor %}
	</table>"""

	tpl = jinja2.Template(TEMPLATE)
	html = tpl.render(data=data)

	templatedata = {}
	displaydata = data.copy()
	if 'width' in displaydata.keys():
		displaydata['width/height'] = '%i/%i' % (displaydata.pop('width'),
												 displaydata.pop('height'))
	for k, v in sorted(displaydata.items()):
		if isinstance(v, dict):
			templatedata[k] = jinja2.Template(TEMPLATE).render(data=v, align='left')
		else:
			templatedata[k] = v
	html = jinja2.Template(TEMPLATE).render(data=templatedata, align='right')
	text = pprint.pformat(data)

	entry = {'value': text,
	         'sort': data.get('maya_scene'),
	         'display': html}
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