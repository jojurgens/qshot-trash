import time

import qshot
from qshot import Path
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid

from qshot.loggers2 import getLogName, getLogger
_LOGNAME = getLogName(__file__)
LOAD_LOGGING = False

_anonymous =  {
	'thumbnail_sizes': [(320, 320)], 'thumbnail_source_date': '2018-02-13 23:26:12',
				  'thumbnail_source': Path(qshot.STORAGE+'/attachments/qshot_test_project/Assetfile/18675/585e4bcdcb11b227491c3396.png'),
				  'filmstrip': {}, 'thumbnail_source_filesize': 656.42, 'thumbnail_fit': 'square',
				  'thumbnail_path': qshot.STORAGE+'/thumbnails/qshot_test_project/Assetfile/18675/585e4bcdcb11b227491c3396_320.png',
				  'thumbnail_date': '2018-02-13 23:42:40',
				  'thumbnail': {'origin': 'C:/Users/jo/Downloads/585e4bcdcb11b227491c3396.png',
								'fit': 'square', 'sizes': [(320, 320)], 'source_dimensions': (2305, 2174),
								'source': 'C:/Users/jo/Downloads/585e4bcdcb11b227491c3396.png',
								'source_date': '2018-02-13 23:26:12', 'date': '2018-02-13 23:42:40',
								'path': qshot.STORAGE+'/thumbnails/qshot_test_project/Assetfile/18675/585e4bcdcb11b227491c3396_320.png',
								'source_filesize': 656.42},
				  'thumbnail_source_dimensions': (2305, 2174)},


for thumb in _THUMBNAILS.values():
	thumb['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
	                          for k,v in thumb.items() if k.startswith('thumbnail_'))


class PageGrid(qshot.gui.pages.entity_grid.PageGrid):
	__debug = getLogger(_LOGNAME+'.PageGrid').debug

	def _afterLoad(self, entitylist, *args, **kwargs):  # this should be some kind of hook!
		for e in entitylist:
			e['projectname'] = 'Candidate'
			e['entity_type'] = 'Candidate'
			if not e['_thumbnail']:
				e['thumbnail'] = str(_anonymous)
		super(Grid, self)._afterLoad(entitylist, *args, **kwargs)