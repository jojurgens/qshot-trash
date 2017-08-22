import sys
import qshot
from qshot.sql.model import Asset, ProjectFile
import qshot.icons2 as qicons
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc
from qshot._config.step import STEPS3
import qshot.apps.published.lib as lib
import qshot.apps.published.paths as paths

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_LOGNAME)



import qshot.lib.helpers as h

def _html(data, filedata, card):
	data['card'] = '<br>' if card else ''
##	data['full_path'] = data['full_path'].replace('/','\\')
	if card and data['warnings']:
		data['warnings'] = '<br>' + data['warnings'].replace(' - Dev','Dev')\
		                                            .replace(' - Pub','Pub')
	if filedata['exists']:
		text = (u'{step_icon} <font color={name_color}><b>{name}</b></font>{disaster}{warnings}'
		        u' {version}{icon_ip}{file_loaded}'
		        u'<br><b>{artist}</b>{file_size_pretty} - {faen3812[modified_str]} {card}({faen3812[age]})<br>'
		        u'<!--{file_icon}--> <font color=#B4B4B4>{full_path}</font><br>').format(**data)
	else:
		text = (u'{step_icon} <font color=grey><b>{name}</b></font>'
		        u' {version} - {icon_ip}'
		        u'<font color=grey><br>No file exists<br>'
		        u'<!--{file_icon}--> {code}</font><br>').format(**data)
	return text


def _get_display_data(data, siblingsHACK=None):
	data['code'] = data['code'].replace('\\','/')
	data['step_icon'] = (qicons.getStepIcon(data['step'], html=False)\
	                     if data['step'] else '')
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

	if lib.is_loaded_in_hostapp(data):
		data['name_color'] = 'yellow'
		data['file_loaded'] = '<font color=grey> (Loaded)</font>'
	elif lib.is_referenced_in_hostapp(data):
		if lib.reference_is_loaded(data):
			data['name_color'] = '#42e349'
			data['file_loaded'] = '<font color=grey> (Referenced)</font>'
		else:
			data['name_color'] = '#50a254'
			data['file_loaded'] = '<font color=grey> (Unloaded reference)</font>'
	else:
		data['name_color'] = 'lightblue'
		data['file_loaded'] = ''

	if data.get('version'):
		data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
	else:
		data['version'] = ''

	# '<!--<img src=":/icons/transparent" width=1000 height=5>'

	data['warnings'] = data['file_size_pretty'] = ''
	if filedata['exists']:
		if not data['dev']['exists']:
			#UGLY_THUMBNAIL_HACK = True
			#if UGLY_THUMBNAIL_HACK:
			#	if siblingsHACK:
			#		if 1:
			#			siblings = [x for x in siblingsHACK
			#				        if x['entity']['id']==data['entity']['id']
			#				        and x['step'] != data['step']]
			#			[x['step'] for x in siblingsHACK]
			#			[x['step'] for x in siblings]
            #
			#			thumbnails = []
			#			for x in siblings:
			#				if x.get('thumbnail'):
			#					thumbnails.append(x['thumbnail'])
			#				else:
			#					x['thumbnail'] = eval(x['_thumbnail'])
			#					thumbnails.append(x['thumbnail'])
			#			#	[x.get('_thumbnail') for x in siblings]
			#			#[x['thumbnail_path'] for x in thumbnails if x]
			#			god_what_a_hack = [x for x in thumbnails
			#				                if x and 'maya_default' not in x['thumbnail_path']]
			#			if len(god_what_a_hack)>1:
			#				god_what_a_hack
			#			if god_what_a_hack:
			#				data['thumbnail'] = god_what_a_hack[0]
            #
			data['warnings'] += '<font color=grey> - Published only, no ma file</font>'
		if not data['pub']['exists']:
			data['warnings'] += '<font color=grey> - Dev only, no mb file</font>'
		if not data['id']:
			data['warnings'] += '<font color=grey> - Not registered</font>'

		if data['faen3812']['size_bytes']:
			data['file_size_pretty'] = paths.size_pretty('', data['faen3812']['size_bytes'])
		else:
			data['file_size_pretty'] = ''

	if data['pub']['modified'] and data['dev']['modified'] \
	   and (data['pub']['modified'] > data['dev']['modified']) \
	   and (data['pub']['modified'] - data['dev']['modified']).seconds > 600:
		# print data['pub']['modified'],'\n',data['dev']['modified']
		time_diff = h.time_pretty(data['pub']['modified'] - data['dev']['modified']).split(',')[0]

		data['disaster'] = (' <img src=":/status/rej">'
		                    ' <font color=yellow> Published file is %s newer'
		                   ' than dev file </font>') % time_diff
		data['disaster'] += ('<br><b>dev:</b> %s<br><b>pub:</b> %s' \
		                     % (data['dev']['modified'].strftime('%Y-%m-%d %H.%M.%S'),
		                        data['pub']['modified'].strftime('%Y-%m-%d %H.%M.%S')))
	else:
		data['disaster'] = ''


	return data, filedata

def _get_card_html(data):
	data, filedata = _get_display_data(data)
##	if 'step' in data:
##		data['step_icon'] = qicons.getStepIcon(data['step'], html=False)
##	else:
##		data['step_icon'] = ''
##	data['icon_ip'] = qicons.getStatusIcon('ip')

	#data['file_icon']= '<img src=":/filetypes/document">'
	#for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
	#	if isinstance(ext, str):
	#		if data['code'].lower().endswith(ext):
	#			data['file_icon']= '<img src=":/filetypes/%s">' % ext
	#	elif data['code'].lower().endswith(ext[0]):
	#		data['file_icon']= '<img src=":/filetypes/%s">' % ext[1]

##	if data.get('version'):
##		data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
##	else:
##		data['version'] = ''
##
##	text = '{step_icon} <font color=lightblue><b>{name}</b></font> {version} - {icon_ip}'.format(**data)
##
####			text += ('<br>'
##			         '<b>Raymond</b>'
##			         '<br>'
##			         'Saved 2016-02-01 17:46:28<br>(2 days ago)'
##			         '<br><br>'
##			         'Published').format(**data)
####		             '<img src=":/icons/transparent" width=10 height=5>'
####		             '{file_icon} <font color=#B4B4B4>{code}</font><br>').format(**data)
	text = _html(data, filedata, True)
	return text, data
##	text = (u'{step_icon} <font color={name_color}><b>{name}</b></font>{warnings}'
##	        u' {version}{icon_ip}{file_loaded}'
##	        u'<br><b>{artist}</b>{file_size_pretty} - {faen3812[modified_str]} ({faen3812[age]})<br>'
##	        u'<!--{file_icon}--> <font color=#B4B4B4>{code}</font><br>').format(**data)
##
##	return text, data

def _getFileIcon(data):
	file_icon= '<img src=":/filetypes/document">'
	for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
		if isinstance(ext, str):
			if data['code'].lower().endswith(ext):
				file_icon= '<img src=":/filetypes/%s">' % ext
		elif data['code'].lower().endswith(ext[0]):
			file_icon= '<img src=":/filetypes/%s">' % ext[1]
	return file_icon