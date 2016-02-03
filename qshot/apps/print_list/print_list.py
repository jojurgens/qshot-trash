import os, sys, datetime
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
from qshot.api import find
import qshot.config_tasks as conftasks
HERE = Path(__file__).parent
ASSET_HEADER   = HERE / 'tpl/assetlist_page.html'
ASSETLIST_TEMPLATE = HERE / 'tpl/assetlist.html'
SHOT_GALLERY_TEMPLATE  = HERE / 'tpl/shot_gallery.html'
SHOTLIST_TEMPLATE = HERE / 'tpl/shotlist.html'

try:
	import jinja2
except:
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



def print_shotlist(entities):
	tpl_header = (
	    '<html>\n'
	    '    <head>\n'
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
	data = []
	for ent in entities:
		entry = {}
		for column in config:
			k = column['code']
			v = ent.get(k)
			if v in (None, -1):
				v = ''
			entry[k] = {'id': k, 'value': v}
		entry['summary'] = {'id': 'summary',
		                    'value': '<b>{code}</b></br>{title}<br>{cut_duration} fr'.format(**ent)}

		# ----------------------------------------------------------------------
		_task_summary_cell(ent, entry, projectname)
		_shot_thumbnail(ent, entry)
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


def _shot_thumbnail(ent, entry):
	try:
		# 3.0
		if ent.thumbnail:
			entry['thumbnail'] = ent.thumbnail_path()
		else:
			entry['thumbnail'] = ''
	except:
		try:
			if ent['thumbnail'] not in (None,'','deferred'):
				entry['thumbnail'] = ent['thumbnail']['thumbnail_path']
			else:
				thumbnail = eval(ent['version_latest']['_thumbnail'])
				entry['thumbnail'] = thumbnail['thumbnail_path'] % 128
		except:
			entry['thumbnail'] = ''


def _task_summary_cell(ent, entry, projectname):
	tasks = dict((t['step'], t) for t in ent['tasks'])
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
			    conftasks.get_status_name_icon_weight(task['status'], imgsrc=True)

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
	print entry['tasks']

def print_shot_gallery(entities):
	#entities = find.find('Shot', id=[x['id'] for x in entities])['records']
	shots_html = []
	for ent in entities:
		entry = {}
##		for column in config:
##			k = column['code']
##			v = ent.get(k)
##			if v in (None, -1):
##				v = ''
##			entry[k] = v
		try:
			# 3.0
			if ent.thumbnail:
				entry['thumbnail'] = ent.thumbnail_path()
			else:
				entry['thumbnail'] = ''
		except:
			if ent['thumbnail']:
				entry['thumbnail'] = ent['thumbnail']['thumbnail_path'] % 512
			else:
				entry['thumbnail'] = ''

		data = {}
		for step in STEPS:
			Step = step.capitalize()
			if step=='rend':
				task = tasks.get('render')
			else:
				task = tasks.get(step)
			if task:
				user,status = task['usernames'],task['status']
				d[Step] = '%s (%s)' % (user,status)
			else:
				d[Step] = ''
		entry['tasks'] = []
		STEPS = ['anim','light','rend','vfx','comp']
		data = {}
		for step in STEPS:
			Step = step.capitalize()
			if step=='rend':
				task = tasks.get('render')
			else:
				task = tasks.get(step)
			if task:
				user,status = task['usernames'],task['status']
				d[Step] = '%s (%s)' % (user,status)
			else:
				d[Step] = ''

		html = """
@li$
	@img src="file:///%s" /$
	@b$%s@/b$ - %s (%sf)
@/li$
"""	% (entry['thumbnail'],ent['code'],
		  ent['title'] or '',
		  ent['cut_duration'])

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