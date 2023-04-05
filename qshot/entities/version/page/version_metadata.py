from __future__ import division
from qshot.qsix import basestring
import pprint

import qshot
from qshot import qgrid
from qshot.sql.helpers import json_decode

from qshot import loggers
NAG = qshot.config.debug2.ANNOYING_LOGGING['Version.cell']

def _extract_metadata(entity):
	if entity['entity_type']=='Version' and 'metadata' in entity:
		return entity['metadata']
	if entity['entity_type']=='Shot' and 'Version>metadata' in entity:
		return entity['Version>metadata']

	metadata_str = entity.get('_metadata', entity.get('Version>_metadata')) # version._metadata
	if metadata_str:
		try:
			metadata = json_decode(metadata_str) # version._metadata
		except:
			return {}
		if list(metadata.keys())==['mov_conversion']:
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

		if metadata.get('camera', {}).get('focalLength'):
			metadata['camera']['focalLength'] = round(metadata['camera']['focalLength'], 1)
	else:
		metadata = {}

	if entity['entity_type']=='Version':
		entity['metadata'] = metadata
	if entity['entity_type']=='Shot':
		entity['Version>metadata'] = metadata
	return metadata

def dataSetter_playblast(x, xx, colConfigX, rowDataX):
	metadata = _extract_metadata(rowDataX)

	if not metadata:
		return qgrid.columns.EMPTY_CELL

	col = colConfigX.code
	if '.' in col:
		x, y = col.split('.')
		value = metadata.get(x, {}).get(y, None)
	else:
		value = metadata.get(col)

	if value is None:
		return qgrid.columns.EMPTY_CELL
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
		return qgrid.columns.EMPTY_CELL

	col = colConfigX.code
	if '.' in col:
		x, y = col.split('.')
		value = metadata.get(x, {}).get(y, None)
	else:
		value = metadata.get(col)

	if value is None:
		return qgrid.columns.EMPTY_CELL
	else:
		data = {k: value for k in ('value', 'edit', 'sort')}
		data['display'] = str(value) if value is not None else ''
		return data

def dataSetter_versionMetaData(x, xx, colConfigX, rowDataX):
	all_data = _extract_metadata(rowDataX.get('version', rowDataX))
	data = all_data.copy()
	render_data = data.pop('rendersubmit', None)

	if not data and not render_data:
		return qgrid.columns.EMPTY_CELL
	try:
		import jinja2
	except:
		return {
			'value': pprint.pformat(all_data),
			'display': '<pre>%s</pre>' % pprint.pformat(data),
			'hello':'4jr03h'
		}

	TEMPLATE = """<table style="width:100%" border=0>
	   {% for key, value in data.items() %}
		<tr>
			<th align={{ align }} valign=top width=15> {{ key }}: </th>
			<td> {{ value }} </td>
		</tr>
	   {% endfor %}
	</table>"""

	tpl = jinja2.Template(TEMPLATE)
	htmls = []
	if render_data:
		for entry in render_data:
			if 'arnold_args' in entry and not isinstance(entry['arnold_args'], basestring):
				entry['arnold_args'] =  jinja2.Template(TEMPLATE).render(data=entry['arnold_args'], align='right')
			html = jinja2.Template(TEMPLATE).render(data=entry, align='right')
			htmls.append(html)
			htmls.append('<hr>')
	htmls.append(tpl.render(data=data))

	templatedata = {}
	if data:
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
		htmls.append(html)
		htmls.append(html)

	entry = {
		'value': pprint.pformat(all_data),
		'sort': data.get('maya_scene'),
		'display': '\n\n'.join(htmls)
	}
	return entry



from qshot.lib.qpath import pathstr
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