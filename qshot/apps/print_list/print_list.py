import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot.api import find

ASSET_TEMPLATE = 'assetlist.html'
HEADER = 'assetlist_page.html'

try:
	import jinja2
except:
	import sys
	sys.path.append(r'S:\pipeline\external\python\site-packages')
from jinja2 import Template

def print_assets(entities):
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
	template = Template(ASSET_TEMPLATE)
	text = template.render(data=data, config=config)

	from qshot import Path
	f = Path(r'c:\qvisten_pipeline\qshot\qshot\apps\print_list\assets.html')
	f.write(ASSET_HEADER % text)
	f.startfile()
	return f, ASSET_HEADER % text



def print_shots(entities):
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
"""	% (entry['thumbnail'],ent['code'],ent['title'], ent['cut_duration'])
		html = html.replace('@','<').replace('$','>')
		print html

if __name__=='__main__':
	#ENTITIES = find('Asset', projectname='hakkebakke')
	#print_assets(ENTITIES)
	ENTITIES = find.find('Shot', projectname='hakkebakke', seqname='q011.0')['records']
	print_shots(ENTITIES)