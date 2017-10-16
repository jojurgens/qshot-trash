import time
import qshot.config as CONFIG
import qshot.sql.helpers as sqh
from qshot.loggers import TIMING_QUERY


class Sequence(object):
	_projects = {}

	def clear(self):
		self._projects.clear()

	@classmethod
	def sequences(class_, project_id=None, scoped_session=True):
		tm = time.time()
		if project_id not in class_._projects:
			query_str = ('SELECT code, title, _thumbnail, status from Sequence '
			             'WHERE project_id=%i AND retired=0 ORDER BY code' % project_id)
			seqs = sqh.execute(query_str, scoped_session=scoped_session)
			for q in seqs:
				q['entity_type'] = 'Sequence'
				q['project_id'] = project_id
			class_._projects[project_id] = seqs
		TIMING_QUERY.append('20ak1 sequences %s' % round(time.time()-tm, 3))
		return class_._projects[project_id]


class Shot(object):
	_projects = {}
	_projects_by_sequence = {}

	def clear(self):
		self._projects.clear()

	@classmethod
	def shots(class_, project_id=None, sequence_id=None, scoped_session=True):
		tm = time.time()
		if project_id not in class_._projects:
			tm = time.time()
			query_str = ('SELECT code, title, seqname, sequence_id, status from Shot '
			             'WHERE project_id=%i AND retired=0 '
			             'ORDER BY code') % project_id
			shots = sqh.execute(query_str, scoped_session=scoped_session)
			#print 'SHOT CACHE: %s sec (%i shots)' % (round(time.time()-tm, 3), len(shots))
			for s in shots:
				s['entity_type'] = 'Shot'
				s['project_id'] = project_id
			class_._projects[project_id] = shots
		TIMING_QUERY.append('20ak2 Shot %s' % round(time.time()-tm, 3))

		return class_._projects[project_id]


def ApiCacheThread(parent, entity_type, project_id):
	from qshot.qt import QtCore
	class ApiCacheThread(QtCore.QThread):
		found_entities = QtCore.pyqtSignal(list)

		def __init__(self, parent, entity_type, project_id):
			super(ApiCacheThread, self).__init__(parent)
			self.entity_type = entity_type
			self.project_id = project_id

		def run(self):
			if self.entity_type=='Sequence':
				entities = Sequence.sequences(self.project_id, scoped_session=True)
				self.found_entities.emit(entities)
			if self.entity_type=='Shot':
				entities = Shot.shots(self.project_id, scoped_session=True)
				self.found_entities.emit(entities)

	return ApiCacheThread(parent, entity_type, project_id)



##if __name__=='__main__':
##	tm = time.time()
##	def doodah(entities):
##		print 'got it', round(time.time()-tm, 3)
##	from qshot.qt import QtGui
##	app = QtGui.QApplication([])
##	shotthread = ApiCacheThread(None, 'Shot', 409)
##	shotthread.found_entities.connect(doodah)
##	shotthread.start()
##	app.exec_()
##	#ss = ShotCache.shots(409)
##	#ss
####	# todo: move version_latest to queryset
####	shots = find(project='rulletrappen', master_versions='render')
####	for s in shots:
####		print s, s.edit_in, s.edit_out, s.version_latest



class Tags(object):
	_tags = {}

	@classmethod
	def get(class_, entity_type, project_id, refresh=False):
		class_._tags.setdefault(entity_type, {})
		if 	entity_type not in class_._tags.get(project_id, {}) or refresh:
			class_._tags[project_id] = class_.get_tags(entity_type, project_id)
		return class_._tags[entity_type][project_id]

	@classmethod
	def clear(class_):#, entity_type=Nonproject_id):
		#if project_id and project_id in class_:
		class_._tags.clear()

	@classmethod
	def get_tags(class_, entity_type, project_id):
		tm = time.time()
		projectId = ''
		if project_id:
			projectId = 'project_id=%s AND ' % project_id
		querystr = ("SELECT tagstr FROM %s "
		            "WHERE %s retired=0 "
		            "GROUP BY tagstr") % (entity_type, projectId)
		_tags_query = sqh.execute(querystr)
		tags = []
		for t in _tags_query:
			if t['tagstr']:
				tags.extend(t['tagstr'].split(CONFIG.tag_separator))

		class_._tags.setdefault(entity_type, {})
		class_._tags[entity_type][project_id] = sorted(set(tags), key=lambda x: x.lower())

		TIMING_QUERY.append('20ak3 Tags %s' % round(time.time()-tm, 3))
##		print 'tag query: %s sec' % round(time.time()-tm, 3)
		return class_._tags[entity_type][project_id]

	@classmethod
	def add(class_, entity_type, project_id, tags):
		class_._tags[entity_type][project_id].extend(tags)
		class_._tags[entity_type][project_id] = sorted(set(class_._tags[project_id]))
		return class_._tags[entity_type][project_id]

	@classmethod
	def insert(class_, entity_type, project_id, values): # 2.6.5 tags
		class_._tags.setdefault(entity_type, {})
		class_._tags[entity_type].setdefault(project_id, [])
		tags = class_._tags[entity_type][project_id]
		inserted = False
		for v in values:
			if v not in tags:
				tags.append(v)
				inserted = True
		if inserted:
			class_._tags[entity_type][project_id] = sorted(set(tags), key=lambda x: x.lower()) # 2.6.5 tags
		return class_._tags[entity_type][project_id]

	@classmethod
	def __qvisten_asset_hack(self):
		if projectname.lower() in ('qvisten','qvisten characters'):
			import qshot.api as api_init
			if projectname.lower() == 'qvisten':
				ignore_projects =  ','.join(['"%s"'%p for p in api_init._ASSETLIB_IGNORE])
				ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects
			elif projectname.lower() == 'qvisten characters':
				import qshot.api as api_init
				ignore_projects =  ','.join(['"%s"'%p for p in api_init._ASSETLIB_CHAR_IGNORE])
				ignore_projects = ' AND projectname NOT IN (%s) ' % ignore_projects

		if column == 'tags':
			if projectname.lower() == 'qvisten':
				query = ('SELECT tagstr, id FROM Asset '
					     'WHERE retired = 0 %s'
					     'GROUP BY `tagstr`') % ignore_projects
			elif projectname.lower() == 'qvisten characters':
				query = ('SELECT tagstr, id FROM Asset '
					     'WHERE retired = 0 %s AND type = "char"'
					     'GROUP BY `tagstr`') % ignore_projects
			else:
				query = ('SELECT tagstr, id FROM Asset '
					     'WHERE projectname="%s" AND retired = 0 '
					     'GROUP BY `tagstr`') % projectname
			tagstrs = sqh.execute(query)
			tags = {}
			for entry in tagstrs:
				if entry['tagstr']:
					tgs = entry['tagstr'].split('#')
					#if tgs:
					for t in [x.strip() for x in entry['tagstr'].split('#') if x]:
						tags.setdefault(t, [])
						tags[t].append(entry['id'])
			values = []
			for t, ids in tags.items():
				values.append({'count': len(ids), 'value': t})
			return sorted([x['value'] for x in values], key=lambda x: x.lower())

class GigaCache(object):
	_data = {}

	@classmethod
	def get_columnvalues(cls, entity_type, column, project_id=None,
	                     extra_key=None, key=None,
	                     case_sensitive=False, refresh=False, scoped_session=False):
		if not key:
			if extra_key:
				key = (entity_type, column, project_id, extra_key)
			else:
				key = (entity_type, column, project_id)

		if key not in cls._data or refresh:
			tm = time.time()
			if project_id:
				project_clause = ' AND project_id=%i' % project_id
			else:
				project_clause = ''
			querystr = ("SELECT {c} FROM {table} WHERE retired!=1 AND {c}!=''"
			            " AND {c} IS NOT NULL"
			            "{project_clause}"
			            " GROUP BY {c} ORDER BY {c} "
			            ).format(c=column, table=entity_type, project_clause=project_clause)

			result = sqh.execute(querystr)

			if column=='tagstr':
				# Quick hack. The tag class above is more detailed, but maybe this is all we need
				tags = []
				for t in result:
					if t['tagstr']:
						tags.extend(t['tagstr'].split(CONFIG.tag_separator))
				result = set(tags)
			else:
				result = set([x[column] for x in result])

			# Should check schema if result is strings
			if all([isinstance(x, basestring) for x in result]):
				result = [x for x in result if x.istitle() or x.title() not in result]
				result = sorted(result, key=lambda x: x.lower())

			cls._data[key] = {'data': result,
			                  'querystr': querystr,
			                  'time_query': round(time.time()-tm, 3)}
		return cls._data[key]['data']


if __name__=='__main__':
	#ShotCache.shots(409, scoped_session=True)
	shebang = {
	    'position': GigaCache.get_columnvalues('Candidate', 'position'),
	    'tags': {
	        'elias_assets':  GigaCache.get_columnvalues('Asset', 'tagstr', 1001),
	        'elias_shots':   GigaCache.get_columnvalues('Shot', 'tagstr', 1001),
	        'candidate':     GigaCache.get_columnvalues('Candidate', 'tagstr'),
	    },
	    'asset_types': {
	        'solan3':   GigaCache.get_columnvalues('Asset', 'type', 1000),
	        'all':      GigaCache.get_columnvalues('Asset', 'type'),
	        'kutoppen': GigaCache.get_columnvalues('Asset', 'type', 999)}
	    }
	data = GigaCache._data
	data
