from qshot import constants as c
from entitylist import *
from find import find as _find
from qshot.sql.model import TABLES_JOIN
import db

if 1:

	def _fetch_many_to_many(self, other_type='Shot'):
		tm = time.time()
		this_by_id = dict((s.id,s) for s in self)
		this_ids = this_by_id.keys()
		return_class = ENTITY_TYPES[other_type][0]	 # eg <class 'entitylist.ShotList'>s
		if not this_ids:
			return return_class(empty=True)

		tm = time.time()
		there_backref = self.entity_type.lower()+'s'  # eg 'assets' (Shot.assets)
		here_backref  = other_type.lower()+'s'        # eg 'shots'  (Asset.shots)
		# link table
		jointable     = TABLES_JOIN[(self.entity_type, other_type)] # eg Table('x_Shot_Asset'...)
		here_id       = self.entity_type+'_id'        # eg 'Asset_id' (x_Shot_Asset.Asset_id)
		there_id      = other_type+'_id'              # eg 'Shot_id'  (x_Shot_Asset.Shot_id)

		filters = [there_backref + c.JOIN_OPERATOR + self.entity_type + '.id', 'is', this_ids] # join2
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


	def _fetch_takes(self):
		this_by_id = dict((s.id,s) for s in self)
		this_ids = this_by_id.keys()

		tm = time.time()
		all_linked_entities = _find('Take',
		                            ['shots>#>Shot.id', 'is', this_ids]) # join2
		print '    TAKE QUERY', round(time.time()-tm, 3)
		takes_by_id = dict((t.id, t) for t in all_linked_entities)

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