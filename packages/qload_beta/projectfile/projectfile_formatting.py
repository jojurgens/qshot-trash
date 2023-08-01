import qshot.icons2 as qicons
import qshot.lib.helpers as h
from qshot import loggers
LOG = loggers.getLogger(__name__)

def _html(data, filedata, card):
	data['card'] = '<br>' if card else ''
##	data['full_path'] = data['full_path'].replace('/','\\')
	if card and data['warnings']:
		data['warnings'] = '<br>' + data['warnings'].replace(' - Dev','Dev')\
		                                            .replace(' - Pub','Pub')
	if filedata['exists']:
		text = (
		    u'{step_icon}',
		    u'{name_display}{disaster}{warnings}',
		    u' {version}{icon_ip}{file_loaded}',
		    u'<br><b>{artist}</b>',
		    u'   {file_size_pretty}',
		    u' - {faen3812[modified_str]} {card}({faen3812[age]})<br>',
		    u'<!--{file_icon}-->',
		    '<font color=#B4B4B4>{full_path}</font><br>'
		)
	else:
		text = (
		    u'{step_icon}',
		    u' <font color=grey><b>{name_display}</b></font>',
		    u' {version} - {icon_ip}',
		    u'<font color=grey><br>No file exists<br>',
		    u'<!--{file_icon}--> {full_path}</font><br>'
		)
	return '\n'.join(text).format(**data) # age


CELL_COLORS = {
	'nameColor': '#E0D268',
	'stepColor': 'lightblue',
	'varColor': 'lightgreen',
	'nameColorMissing': 'grey',
	'stepColorMissing': '#91B3CC',
	'varColorMissing': 'grey',
	'referenceLoadedColor': '#42e349',
	'referenceUnloadedColor': '#50a254',
	'fileLoadedColor': 'yellow',
	'b': '<b>',
	'/b': '</b>',
}

def _get_display_data(data, siblingsHACK=None):
	data = data.copy()
	data.update(CELL_COLORS)

	data['code'] = data['code'].replace('\\','/')
	data['step_icon'] = (
		qicons.getStepIcon(data['step'], html=False) if data['step'] else ''
	)
	filedata = {}
	if data['dev']['exists']:
		filedata = data['dev'] # qconfig
	else:
		filedata = data['pub'] # qconfig
	data['faen3812'] = filedata

	data['icon_ip'] = ''#qicons.getStatusIcon('ip')
	data['artist'] = ''
	data['modified_str'] = filedata['modified_str']

	data['file_icon'] = _getFileIcon(data)


	if data['project']['path_template'] > 2020:
		# Extracting step and var from filename is RIDICULOUS and must be fixed
		filename = data['dev_path'].stem
		try:
			data['name'], data['step'], data['var'] \
				= data['dev_path'].stem.split('-')
		except:
			# possibly '-' in asset name, eg 'z-test'
			data['name'] = filename
			data['step'] = 'ERROR'
			data['var'] = 'ERROR'

	else:
		data['name'] = '_'.join(data['dev_path'].stem.split('_')[:-1])
		data['var'] = ''


	loadedState = data['file_loaded_state']
	data['file_loaded'] = ''

	if loadedState=='loaded_in_hostapp':
		data['nameColor'] = data['fileLoadedColor']
		data['file_loaded'] = '<font color=#999999> (loaded)</font>'
	elif loadedState in ('referenced', 'unloaded_reference'):
		if loadedState == 'referenced':
			data['nameColor'] = data['referenceLoadedColor']
			data['file_loaded'] = '<font color=#999999> (referenced)</font>'
		else:
			data['nameColor'] = data['referenceUnloadedColor']
			data['file_loaded'] = '<font color=#999999> (unloaded reference)</font>'
	else:
		data['nameColor'] = ''
		data['file_loaded'] = ''

	if data['dev_exists'] or data['pub_exists']:
		data['name_display'] = (
			'{b}<font color={nameColor}>{name}</font>{/b}'
			' <font color={stepColor}>{step}</font>'
			' <font color={varColor}>{var}</font>'
		).format(**data)
	else:
		data['name_display'] = (
			'{b}<font color={nameColorMissing}>{name}</font>{/b}'
			' <font color={stepColorMissing}>{step}</font>'
			' <font color={varColorMissing}>{var}</font>'
		).format(**data)

	if data.get('version'):
		data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
	else:
		data['version'] = ''

	# '<!--<img src=":/icons/transparent" width=1000 height=5>'

	data['warnings'] = data['file_size_pretty'] = ''
	if filedata['exists']:
		if not data['dev']['exists']:
			# Removed hack that would use thumb from neighbour steps
			data['warnings'] += '<font color=grey> - No ma file</font>'
		if not data['pub']['exists']:
			data['warnings'] += '<font color=grey> - No mb file</font>'
		##if not data['id']:
		##	data['warnings'] += '<font color=grey> - Not registered</font>'

		if data['faen3812']['size_bytes']:
			data['file_size_pretty'] = size_pretty('', data['faen3812']['size_bytes'])
		else:
			data['file_size_pretty'] = ''

	if data['pub']['modified'] and data['dev']['modified'] \
	   and (data['pub']['modified'] > data['dev']['modified']) \
	   and (data['pub']['modified'] - data['dev']['modified']).seconds > 600:
		time_diff = h.time_pretty(data['pub']['modified'] - data['dev']['modified']).split(',')[0]

		data['disaster'] = (
			' <img src=":/status/rej">'
			' <font color=yellow> Published file is %s newer'
			' than dev file </font>'  % time_diff
		)
		data['disaster'] += (
			'<br>{b}dev:{/b} %s<br>{b}pub:{/b} %s' \
			% (data['dev']['modified'].strftime('%Y-%m-%d %H.%M.%S'),
			   data['pub']['modified'].strftime('%Y-%m-%d %H.%M.%S'))
		)
	else:
		data['disaster'] = ''

	return data, filedata


def _get_card_html(data):
	data, filedata = _get_display_data(data)
	text = _html(data, filedata, True)
	return text, data

def _getFileIcon(data):
	file_icon= '<img src=":/filetypes/document">'
	for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
		if isinstance(ext, str):
			if data['code'].lower().endswith(ext):
				file_icon= '<img src=":/filetypes/%s">' % ext
		elif data['code'].lower().endswith(ext[0]):
			file_icon= '<img src=":/filetypes/%s">' % ext[1]
	return file_icon

def size_pretty(path, size=None):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	size = size and size or os_path.getsize(path)
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			value = round(size / (lim / 2**10), 1)
			if suf in ('bytes','kb') or value > 100:
				value = int(value)
			return '%s %s' % (value, suf)