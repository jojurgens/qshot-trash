from qshot.api.entitylist import *
from qshot.api.find import find as _find
from qshot.sql.model import TABLES_JOIN
import qshot.api.db as db

if 1:

	def _fetch_many_to_many(self, other_type='Shot'):
		tm = time.time()
		this_by_id = dict((s.id,s) for s in self)
		this_ids = this_by_id.keys()
		return_class = ENTITY_TYPES[other_type][0]	 # eg <class 'qshot.api.entitylist.ShotList'>s
		if not this_ids:
			return return_class(empty=True)

		tm = time.time()
		there_backref = self.entity_type.lower()+'s'  # eg 'assets' (Shot.assets)
		here_backref  = other_type.lower()+'s'        # eg 'shots'  (Asset.shots)
		# link table	
		jointable     = TABLES_JOIN[(self.entity_type, other_type)] # eg Table('x_Shot_Asset'...)
		here_id       = self.entity_type+'_id'        # eg 'Asset_id' (x_Shot_Asset.Asset_id)
		there_id      = other_type+'_id'              # eg 'Shot_id'  (x_Shot_Asset.Shot_id)

		filters = [there_backref+'>#>'+self.entity_type+'.id', 'is', this_ids]
		all_linked_entities = _find(other_type, filters)
		print '    %s QUERY: %s sec' % (other_type, round(time.time()-tm, 3))
		takes_by_id = dict((t.id, t) for t in all_linked_entities)##

		tm = time.time()
		ids_str = ','.join(map(str, this_ids))

		relations = db.execute('SELECT * FROM %s WHERE %s in (%s)' \
		                       % (jointable, here_id, ids_str))
		print '    %s RELATIONS: %s sec' % (other_type, round(time.time()-tm, 3))

		tm = time.time()
		for s in self:
			setattr(s, here_backref, [])

		shot_take_relations = dict((s.id, []) for s in self)
		TAKES = []
		y,x,u = 0,0,0
		for rel in relations:
			x += 1
			this_id, other_id = rel[here_id], rel[there_id]
			if other_id in takes_by_id:
				TAKES.append(takes_by_id[other_id])
				here_backref_list = getattr(this_by_id[this_id], here_backref) # eg Asset.shots
				here_backref_list.append(takes_by_id[other_id])
		print '    %s THINGS: %s sec' % (other_type, round(time.time()-tm, 3))

		TAKES = sorted(TAKES, key=lambda x: x.code)
		return TAKES


	def fetch_takes(self):
		#oh_for_fucks_sake = db.e
##		tm = time.time()
		this_by_id = dict((s.id,s) for s in self)
		this_ids = this_by_id.keys()
		#from qshot.sql.model
	##	takes1 = api_find.fancyfind('Take',
	##	                           ['shots>Shot.id', 'is', this_ids])

		tm = time.time()
		all_linked_entities = _find('Take',
		                            ['shots>#>Shot.id', 'is', this_ids])
		print '    TAKE QUERY', round(time.time()-tm, 3)
		takes_by_id = dict((t.id, t) for t in all_linked_entities)

##		from qshot.sql.model import Take, Shot
##		takes3 = Take.query().join(Take.shots).filter(Shot.id.in_(this_ids)).all()
##
##		assert len(takes2) == len(takes3)
##		takes2dict = dict((t.id,t) for t in takes2)
##		takes3dict = dict((t.id,t) for t in takes3)
##
##		t = Take.find(Take.id==2903)
##
##		DUPES, ORPHANS2,ORPHANS3 = {}, [],[]
##		for t in takes2:
##			DUPES.setdefault(t.id, [])
##			DUPES[t.id].append(t)
##			DUPES = [d for d in DUPES.values() if len(d)>1]
##
##		for t in takes2:
##			if t.id not in takes3dict:
##				ORPHANS2.append(t)
##		for t in takes3:
##			if t.id not in takes2dict:
##				ORPHANS3.append(t)
##

		import qshot.api.db as db

		tm = time.time()
		this_ids = map(str, this_ids)
		relations = db.execute('SELECT * FROM x_Shot_Take WHERE Shot_id in (%s)' \
		                       % ','.join(this_ids))
		print '    TAKE RELATIONS', round(time.time()-tm, 3)

		tm = time.time()
		for s in self:
			s.all_linked_entities = []
		shot_take_relations = dict((s.id, []) for s in self)
		TAKES = []
		y,x,u = 0,0,0
		for rel in relations:
			x += 1
			shot_id, take_id = rel['Shot_id'], rel['Take_id']
			if take_id in takes_by_id:
				TAKES.append(takes_by_id[take_id])
				this_by_id[shot_id].all_linked_entities.append(takes_by_id[take_id])
		print '    TAKE THINGS', round(time.time()-tm, 3)
		return TAKES
##
##			shot_take_relations.setdefault(rel['Shot_id'], [])
##			#take = takes_by_id.get(
##			shot_take_relations[rel['Shot_id']].append(rel['Take_id'])
##
####		relations_take = dict((rel['Take_id'], rel['Shot_id']) for rel in relations)
####		relations_shot = dict((rel['Shot_id'], rel['Take_id']) for rel in relations)
####		this_by_id = dict((s.id, s) for s in self)
####		takes_by_id = dict((t.id, t) for t in all_linked_entities)
##		takes_by_id = dict((t.id, t) for t in all_linked_entities)
##
####		shots_takes = {}
##
##		TAKE_ORPHANS = []
##		SHOT_ORPHANS = []
##		TAKES = []
##		for s in self:
##			s.all_linked_entities = []
##			if s.id not in shot_take_relations:
##				SHOT_ORPHANS.append(s)
##				s.all_linked_entities = []
##			else:
##				for take_id in shot_take_relations[s.id]:
##					y += 1
##					if take_id in takes_by_id:
##						s.all_linked_entities.append(takes_by_id[take_id])
##						TAKES.append(takes_by_id[take_id])
##					else:
##						TAKE_ORPHANS.append(take_id)
##		print '    TAKE THINGS', round(time.time()-tm, 3)
##		return TAKES

##			take_ids = [rel['Take_id'] for rel in relations if rel['Shot_id']==s.id]
##			for take_id in take_ids:
##
##			s.all_linked_entities = [takes_by_id[x] for x in take_ids]
##			for t in s.all_linked_entities:
##				t.shots = [s]
##				t.shot = s

if __name__=='__main__':
	from qshot.api.find import find

	assets = find('Asset', projectname='solan2', code='builder')
	ass_shots = assets.fetch_shots()

	shots1 = find('Shot', projectname='solan2', code='q002.0_s004.0')
	shots_takes1 = shots1.__fetch_takes_previous()

	shots2 = find('Shot', projectname='solan2', code='q002.0_s004.0')
	shots_takes2 = shots2.fetch_takes()
	assert len(shots_takes1) == len(shots_takes2)
	ass_shots