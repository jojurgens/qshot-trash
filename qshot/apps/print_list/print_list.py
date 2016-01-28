import os,sys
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
HERE = Path(__file__).parent
ASSET_TEMPLATE = HERE / 'assetlist.html'
ASSET_HEADER   = HERE / 'assetlist_page.html'
SHOT_TEMPLATE  = HERE / 'shot_gallery.html'

try:
	import jinja2
except:
	import sys
	sys.path.append(r'S:\pipeline\external\python\site-packages')
from jinja2 import Template

def print_assets(entities):
	tpl_header = ASSET_HEADER.read()
	tpl_content = ASSET_TEMPLATE.read()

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
			if ent['thumbnail']:
				entry['thumbnail'] = ent['thumbnail']['thumbnail_path']
			else:
				entry['thumbnail'] = ''

		data.append(entry)
	template = Template(tpl_content)
	text = template.render(data=data, config=config)

	from qshot import Path
	f = Path(r'c:\qvisten_pipeline\qshot\qshot\apps\print_list\assets.html')
	f.write(tpl_header % text)
	f.startfile()
	return f, tpl_header % text



def print_shots(entities):
	entities = find.find('Shot', id=[x['id'] for x in entities])['records']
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

	html = SHOT_TEMPLATE.read().replace('PUT SHOTS HERE', '\n'.join(shots_html))	

	f = Path(r'c:\qvisten_pipeline\shot_gallery.html')
	f.write(html)
	f.startfile()
	return f, html

if __name__=='__main__':
	#ENTITIES = find('Asset', projectname='hakkebakke')
	#print_assets(ENTITIES)
	ENTITIES = find.find('Shot', projectname='hakkebakke', seqname='q011.0')['records']
	print_shots(ENTITIES)