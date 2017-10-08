import time
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False

_THUMBNAILS = {
    'professional': {'thumbnail_source_filesize': 134, 'thumbnail_sizes': [(300, 300)], 'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/armando.jpg', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/User/826/thumbnail_%i.jpg', 'thumbnail_date': '2013-10-03 15:59:01', 'thumbnail_source_date': '2013-10-03 15:58:57', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/826/armando.jpg', 'thumbnail_source_dimensions': (720, 720)},
    'anonymous': {'thumbnail_source_filesize': 69.29, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/889/thumbnail_320.png', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/906/thumbnail_320.png', 'thumbnail_date': '2016-05-26 15:35:22', 'thumbnail_source_date': '2015-11-02 11:41:53', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/906/thumbnail_320.png', 'thumbnail_source_dimensions': (320, 320)},
    'eisenstein': {'thumbnail_source_filesize': 65.22, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'S:/pipeline/qshot_storage/thumbnails/User/829/thumbnail_320.png', 'thumbnail_path': 'S:/pipeline/qshot_storage/thumbnails/User/308/thumbnail_320.png', 'thumbnail_date': '2014-08-28 17:33:02', 'thumbnail_source_date': '2014-06-02 14:24:01', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/308/thumbnail_320.png', 'thumbnail_source_dimensions': (320, 320)},
    'mack':{'thumbnail_source_filesize': 131.87, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'c:/users/joju/appdata/local/temp/screengrab_jo_2016-05-26_15.34.36.png', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/15/thumbnail_320.png', 'thumbnail_date': '2016-05-26 15:36:23', 'thumbnail_source_date': '2016-05-26 15:34:43', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/15/screengrab_jo_2016-05-26_15.34.36.png', 'thumbnail_source_dimensions': (291, 259)},
    'student': {'thumbnail_source_filesize': 1397, 'thumbnail_sizes': [(300, 300)], 'thumbnail_date': '2013-07-27 16:10:12', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Project/204/thumbnail_%i.jpg', 'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/2007/c20d 16100.JPG', 'thumbnail_source_date': '2013-07-27 15:52:16', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/204/c20d 16100.JPG', 'thumbnail_source_dimensions': (2336, 2336)}
    }
for thumb in _THUMBNAILS.values():
	thumb['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
	                          for k,v in thumb.items() if k.startswith('thumbnail_'))

class Grid(qshot.gui.pages.entity_grid.Grid):
	__debug = register_logger(_LOGNAME+'.Grid').debug

	def GET_FUCKSHIT(self, filters, load_id=None, limit='NOT IMPLEMENTED'):
		self.__debug('')
		import qshot.sql.model as m
		query = m.Candidate.query().order_by(m.Candidate.code)
##	##		if filters['active'] and filters['long_gone']:
##	##			query = query.filter(m.or_(m.Candidate.active==True,
##	##			                           m.Candidate.long_gone==True))
##	##		elif not filters['active'] and not filters['long_gone']:
##	##			query = query.filter(m.or_(m.Candidate.active==True, m.Candidate.long_gone==True))
##
##
##		if filters.get('conditions'):
##			# HACKY SCHMACKY
##			query = query.filter(m.Candidate.id.in_(filters['conditions']['conditions'][0][2]))
##
##		elif filters:
##			if filters['search_text']:# and len(filters['search_text'])>2:
##				clauses, text = [], filters['search_text'].replace('*', '%')
##				if len(text)<3:
##					for k in ('firstname', 'lastname'):
##						clauses.append(getattr(m.Candidate, k).like('{0}%'.format(text)))
##				else:
##					clauses.append(m.Candidate.name.like('%{0}%'.format(text)))
##				query = query.filter(m.or_(*clauses))
##
##			if filters['active']:
##				query = query.filter(m.Candidate.active==True)
##			if filters['assign_tasks']:
##				query = query.filter(m.Candidate.assign_tasks==True)
##			if filters.get('location'):
##				query = query.filter(m.Candidate.location==filters['location'])
##			if not filters['long_gone']:
##				query = query.filter(m.Candidate.long_gone==False)

		#sqh.print_query(query)
		tm = time.time()
		entities = query.all()

		#sqh.print_query(query)
		#prinxt 'Candidate QUERY', time.time()-tm

		tm = time.time()
		entities = [e.extract() for e in entities]
		for e in entities:
			e['projectname'] = 'Candidate-hack #9302'
			if e['category']=='Outside Europe':
				e['thumbnail'] = _THUMBNAILS['eisenstein']
			elif e['category']=='Student':
				e['thumbnail'] = _THUMBNAILS['mack']
			elif e['category']=='Professional':
				e['thumbnail'] = _THUMBNAILS['professional']
			else:
				e['thumbnail'] = _THUMBNAILS['anonymous']
			e['_thumbnail'] = str(e['thumbnail'])
		#prinxt 'Candidate EXTRACT', time.time()-tm
		return entities