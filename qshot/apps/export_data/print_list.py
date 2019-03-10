# -*- coding: utf-8-*-

import os, sys, datetime
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot import constants as c
from qshot import Path
from qshot.api import find
import qshot.config.tasks as config_tasks
import qshot.core.support

HERE = Path(__file__).parent
ASSET_HEADER   = HERE / 'tpl/assetlist_page.html'
ASSETLIST_TEMPLATE = HERE / 'tpl/assetlist.html'
SHOT_GALLERY_TEMPLATE  = HERE / 'tpl/shot_gallery.html'
SHOTLIST_TEMPLATE = HERE / 'tpl/shotlist.html'

try:
	import jinja2
except:
	# qvisten sys.path hack
	import sys
	sys.path.append(r'S:\pipeline\external\python\site-packages')
from jinja2 import Template

def print_assetlist(entities):
	tpl_header = ASSET_HEADER.read()
	tpl_content = ASSETLIST_TEMPLATE.read()

	config = [{'code': 'thumbnail',   'width': 40},
		      {'code': 'code',        'width': 150},
		      {'code': 'type',        'width': 120},
		      {'code': 'description', 'width': 260},
		      {'code': 'comments',    'width': ''}]
	data = []
	for ent in entities:
		entry = {}
		for column in config:
			k = column['code']
			v = ent.get(k)
			if v in (None, -1):
				v = ''
			entry[k] = v
		try:
			# 3.0
			if ent.thumbnail:
				entry['thumbnail'] = ent.thumbnail_path()
			else:
				entry['thumbnail'] = ''
		except:
			try:
				if ent['thumbnail']:
					entry['thumbnail'] = ent['thumbnail']['thumbnail_path']
				else:
					entry['thumbnail'] = ''
			except:
				entry['thumbnail'] = ''


		data.append(entry)
	template = Template(tpl_content)
	text = template.render(data=data, config=config)

	from qshot import Path
	f = Path(r'c:\qvisten_pipeline\qshot\qshot\apps\print_list\assets.html')
	f.write(tpl_header % text)
	f.startfile()
	return f, tpl_header % text


c.EXPORT_ENTITYLIST_HTML # ide helper
def print_shotlist(entities):
	entity_type = entities[0]['entity_type']

	tpl_header = (
	    '<html>\n'
	    '    <head> <meta charset="UTF-8"> \n'
	    '    <title>Qshot</title>\n'
	    '    <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.6/css/bootstrap.min.css" integrity="sha384-1q8mTJOASx8j1Au+a5WDVnPi2lkFfwwEAa8hDDdjZlpLegxhjVME1fgjWPGmkzs7" crossorigin="anonymous">\n'
	    '    <script src="http://ajax.googleapis.com/ajax/libs/jquery/1.7.1/jquery.min.js">\n'
	    '    <script src="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.6/js/bootstrap.min.js" integrity="sha384-0mSbJDEHialfmuBBQP6A4Qrprq5OVfW37PRR3j5ELqxss1yVqOtnepnHVP9aJ7xS" crossorigin="anonymous"></script>\n'
	    '    </head>\n'
	    '<body>\n'
	    '<p></p>\n'
	    '%s\n'
	    '</body>\n'
	    '</html>')
	tpl_content = SHOTLIST_TEMPLATE.read()
	projectname = entities[0]['projectname']

	config = [{'code': 'thumbnail',   'width': 40},
		      {'code': 'summary',     'width': 150},
		      {'code': 'tasks',       'width': 200 if projectname=='hakkebakke' else 110},
		      {'code': 'comments',    'width': '',}]
	##if carls_reel_info_hack:
	##	config.insert(1, {'code': 'reel',     'width': 150})
	data = []
	for ent in entities:
		entry = {}
		for column in config:
			k = column['code']
			v = ent.get(k)
			if v in (None, -1):
				v = ''
			entry[k] = {'id': k, 'value': v}

		if entity_type == 'Shot':
			entry['summary'] = {'id': 'summary',
				                'value': u'<b>{code}</b></br>{title}<br>{cut_duration} fr'.format(**ent)}
		else:
			entry['summary'] = {'id': 'summary',
				                'value': (u'<b>{code}</b></br>'
			                              u'{title}<br>{cut_duration} frames, {seconds} sec<br>'
			                              u'{shot_count} shots').format(**ent)}
		##if carls_reel_info_hack:
		##	reel_html = shot_info._get_reel_summary_html(ent['cut_data'])
		##	reel_html = reel_html.replace('<font color=grey>Source','<br><font color=grey>Source')
		##	entry['reel'] = {'id': 'reel',
		##	                 'value': reel_html}

		# ----------------------------------------------------------------------
		_task_summary_cell(ent, entry, projectname)
		entry['thumbnail'] = qshot.thumbnail.get_entity_thumbnail_path(ent, 128)
		# ----------------------------------------------------------------------
		data.append(entry)

	template = Template(tpl_content)
	text = template.render(data=data, config=config)
	text = text.replace('.jpg" width=64', '.jpg" width=128 height=69')\
	           .replace('<td width=40 height=40>', '<td width=150 height=70>')

	f = Path(r'c:\qvisten_pipeline\qshot\qshot\apps\print_list\shotlist.html')
	f.write(tpl_header % text)
	f.startfile()
	return f, tpl_header % text


def _task_summary_cell(ent, entry, projectname):
	key = qshot._RELX+'tasks'
	if ent.get(key) in (None, [], 'deferred_load'):
		entry['tasks'] = {'id': 'tasks', 'value': ''}
		return

	tasks = dict((t['step'], t) for t in ent[key])
	entry['tasks'] = ['<table style="font-size:12px;" border=0>']
	if projectname == 'hakkebakke':
		steps  = ['shoot','cleanup', 'comp']
	else:
		steps = ['anim','light','comp']
	for step in steps:
		if step=='anim':
			task = tasks.get('anim', tasks.get('block', tasks.get('layout')))
		else:
			task = tasks.get(step)
		if task:
			status_name, status_icon, x = \
			    config_tasks.get_status_name_icon_weight(task['status'], imgsrc=True)

			taskdata = dict(code = task['code'],
			                step = task['step'],
			                status_icon = status_icon,
			                status_name = status_name or '?',
			                usernames = task['usernames'] or '?')
			entry['tasks'].append("""
			<!-- task cell {code} -->
			<tr><td align=right><b>{step}</b> </td>
			    <td>&nbsp{status_icon}&nbsp </td>
			    <td>{usernames}</td>
			</tr>""".format(**taskdata))

	entry['tasks'] = {'id': 'tasks',
	                  'value': ''.join(entry['tasks']) + '</table>'}

##def _get_reel_summary_html(cutdata):
##	if not cutdata:
##		return ''
##	from qshot.lib.edl.timecode import f2t
##	keys = ['reel', 'number', 'edit_in', 'edit_out', 'source_in', 'source_out', 'clip_name']
##	text = []
##	for cut in cutdata:
##		try:
##			dct = dict(zip(keys, cut))
##			dct['edit_in'] = f2t(dct['edit_in'])
##			dct['edit_out'] = f2t(dct['edit_out'])
##			dct.update({'grey': '<font color=grey>',
##				                '/font': '</font>'})
##			TABLE = False
##			if TABLE:
##				text.append("""
##					<table>
##					  <tr><td>{grey}Reel/Cut:{/font} </td><td> {reel}/{number}</td></tr>
##					  <tr><td>{grey}Source in/out:{/font} </td><td> {source_in} - {source_out}</td></tr>
##					  <tr><td>{grey}Edit in/out:{/font} </td><td> {edit_in} - {edit_out}</td></tr>
##					</table>
##					""".format(**dct))
##			else:
##				text.append(('{grey}Reel/Cut:{/font} {reel}/{number}, '
##				             '{grey}Source:{/font} {source_in} - {source_out}, '
##				             '{grey}Edit:{/font} {edit_in} - {edit_out}').format(**dct))
##		except Exception as err:
##			text.append('<font color=grey>%s</font>' % repr(err))
##	return '<br>'.join(text)


def print_shot_gallery(entities):
	entity_type = entities[0]['entity_type']
	shots_html = []
	for ent in entities:
		entry, data = {}, {}
		thumbnail = qshot.thumbnail.get_entity_thumbnail_path(ent, 512)

		if entity_type == 'Shot':
			html = """
			@li$
			    @img src="file:///%s" /$
			    @b$%s@/b$ - %s (%sf)
			@/li$
			"""	 % (thumbnail, ent['code'], ent['title'] or '', ent['cut_duration'])

		elif entity_type == 'Asset':
			html = """
			@li$
			    @img src="file:///%s" /$
			    @b$%s@/b$ (%s)
			@/li$
			"""	 % (thumbnail, ent['code'], ent['type'])

		elif entity_type == 'Sequence':
			html = """
			@li$
			    @img src="file:///%s" /$
			    @b$%s@/b$%s - (%ssec)
			@/li$
			"""	 % (thumbnail, ent['code'], ent['title'] or '', ent['seconds'])

		html = html.replace('@','<').replace('$','>')
		shots_html.append(html)

	html = SHOT_GALLERY_TEMPLATE.read().replace('PUT SHOTS HERE', '\n'.join(shots_html))

	f = Path(r'c:\qvisten_pipeline\shot_gallery.html')
	f.write(html)
	f.startfile()
	return f, html

if __name__=='__main__':
	#ENTITIES = find('Asset', projectname='hakkebakke')
	#print_assets(ENTITIES)
	#ENTITIES = find.find('Shot', projectname='odd')['records']
	ENTITIES = Path(u'c:\\qvisten_pipeline\\qshot-dev\\qshot\\apps\\print_list\\shots.pcl').read(pickle=True)
	print_shotlist(ENTITIES)