import time
import qshot
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid
import qshot.api as api

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False

class PageGrid(qshot.gui.pages.entity_grid.PageGrid):
	__debug = register_logger(_LOGNAME+'.PageGrid').debug

	def GET_FUCKSHIT(self, filters, load_id=None, limit='NOT IMPLEMENTED'):
		self.__debug('')
		find = api.find('User')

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
				find.add_filter(m._or(*clauses))

			if filters.get('assign_tasks'):
				query = query.filter(m.User.assign_tasks==True)

			if filters.get('active'):
				find.add_filter(m.User.active==True)

			if filters.get('location'):
				find.add_filter(m.User.location==filters['location'])
			if not filters.get('long_gone'):
				find.add_filter(m.User.long_gone==False)

		result = find.execute(True)
		return find

if __name__=='__main__':
	gag = PageGrid()
	gug = gag.GET_FUCKSHIT({'active': True,
	                        'location': 'grini',
	                        'long_gone': False,
	                        'search_text': u'e'})
	gag