import time
import qshot
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid


class Grid(qshot.gui.pages.entity_grid.Grid):

	def GET_FUCKSHIT(self, filters, load_id=None, limit='NOT IMPLEMENTED'):
		import qshot.api.find as api_find
		find = api_find.fancyfind('User')

		if filters.get('conditions'):
			# HACKY SCHMACKY
			find.add_filter(m.User.id.in_(filters['conditions']['conditions'][0][2]))
			#query = query.filter(m.User.id.in_(filters['conditions']['conditions'][0][2]))

		else:
			if filters.get('search_text'):# and len(filters['search_text'])>2:
				clauses, text = [], filters['search_text'].replace('*', '%')
				if len(text)<3:
					for k in ('firstname', 'lastname'):
						clauses.append(getattr(m.User, k).like('{0}%'.format(text)))
				else:
					clauses.append(m.User.name.like('%{0}%'.format(text)))
				find.add_filter(m.or_(*clauses))

			if filters.get('active'):
				find.add_filter(m.User.active==True)
			if filters.get('location'):
				find.add_filter(m.User.location==filters['location'])
			if not filters.get('long_gone'):
				find.add_filter(m.User.long_gone==False)

		result = find.execute(True)
		return find

if __name__=='__main__':
	gag = Grid()
	gug = gag.GET_FUCKSHIT({'active': True,
	                        'location': 'grini',
	                        'long_gone': False,
	                        'search_text': u'e'})
	gag