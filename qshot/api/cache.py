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
		if 	project_id not in class_._tags or refresh:
			class_._tags[project_id] = class_.get_tags(entity_type, project_id)
		return class_._tags[project_id]

	@classmethod
	def clear(class_):#, entity_type=Nonproject_id):
		#if project_id and project_id in class_:
		class_._tags.clear()

	@classmethod
	def get_tags(class_, entity_type, project_id):
		tm = time.time()
		tm = time.time()
		projectId = ''
		if project_id:
			projectId = 'project_id=%s AND ' % project_id
		_tags_query = sqh.execute(("SELECT tagstr FROM %s "
	                               "WHERE %s retired=0 "
	                               "GROUP BY tagstr") % (entity_type, projectId))
		tags = []
		for t in _tags_query:
			if t['tagstr']:
				tags.extend(t['tagstr'].split(CONFIG.tag_separator))

		class_._tags.setdefault(entity_type, {})
		class_._tags[entity_type][project_id] = sorted(set(tags))

		TIMING_QUERY.append('20ak3 Tags %s' % round(time.time()-tm, 3))
##		print 'tag query: %s sec' % round(time.time()-tm, 3)
		return class_._tags[entity_type][project_id]

	@classmethod
	def add(class_, entity_type, project_id, tags):
		class_._tags[entity_type][project_id].extend(tags)
		class_._tags[entity_type][project_id] = sorted(set(class_._tags[project_id]))
		return class_._tags[entity_type][project_id]

if __name__=='__main__':
	ShotCache.shots(409, scoped_session=True)