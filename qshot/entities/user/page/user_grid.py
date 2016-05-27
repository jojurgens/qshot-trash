import time
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False

class Grid(qshot.gui.pages.entity_grid.Grid):
	__debug = register_logger(_LOGNAME+'.Grid').debug

	def GET_FUCKSHIT(self, filters, load_id=None, limit='NOT IMPLEMENTED'):
		self.__debug('')
		import qshot.sql.model as m
		query = m.User.query().order_by(m.User.code)
	##		if filters['active'] and filters['long_gone']:
	##			query = query.filter(m.or_(m.User.active==True,
	##			                           m.User.long_gone==True))
	##		elif not filters['active'] and not filters['long_gone']:
	##			query = query.filter(m.or_(m.User.active==True, m.User.long_gone==True))


		if filters.get('conditions'):
			# HACKY SCHMACKY
			query = query.filter(m.User.id.in_(filters['conditions']['conditions'][0][2]))

		else:
			if filters['search_text']:# and len(filters['search_text'])>2:
				clauses, text = [], filters['search_text'].replace('*', '%')
				if len(text)<3:
					for k in ('firstname', 'lastname'):
						clauses.append(getattr(m.User, k).like('{0}%'.format(text)))
				else:
					clauses.append(m.User.name.like('%{0}%'.format(text)))
				query = query.filter(m.or_(*clauses))

			if filters['active']:
				query = query.filter(m.User.active==True)
			if filters['assign_tasks']:
				query = query.filter(m.User.assign_tasks==True)
			if filters.get('location'):
				query = query.filter(m.User.location==filters['location'])
			if not filters['long_gone']:
				query = query.filter(m.User.long_gone==False)

		#sqh.print_query(query)
		tm = time.time()
		entities = query.all()

		#sqh.print_query(query)
		#prinxt 'USER QUERY', time.time()-tm

		tm = time.time()
		entities = [e.extract() for e in entities]
		#prinxt 'USER EXTRACT', time.time()-tm
		return entities