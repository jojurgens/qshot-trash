def set_url(self, **kwargs):
	if not kwargs.get('filters'):
		if 'projectname' in kwargs:
			return 'qshot://{projectname}/{page_type}'.format(**kwargs)
		else:
			return 'qshot://{page_type}'.format(**kwargs)
	widget = self.gui.url
	if 'qshot-dev' in __file__:
		filters = _extract_url(kwargs, widget)
	else:
		try:
			filters = _extract_url(kwargs, widget)
		except Exception as err:
			url = repr(err)
	import pprint
	widget.setToolTip(pprint.pformat(filters))

def _extract_url(kwargs, widget):
	from copy import deepcopy
	ffilters = kwargs['filters']
	filters = deepcopy(kwargs['filters'])
	if 'conditions' in filters:
		def del_id(entry):
			if isinstance(entry, list)\
			   and isinstance(entry[0], dict):
				for x in entry:
					del_id(x)
			else:
				if 'uid' in entry:
					del(entry['uid'], entry['what'])
				if 'conditions' in entry:
					del_id(entry['conditions'])
		del_id(filters['conditions'])


	if filters.get('text_search')=='':
		del(filters['text_search'])
	if filters.get('sequences'):
		filters['sequences'] = [q['id'] for q in filters['sequences']]
		filters['sequences'] = map(int, filters['sequences'])
	kwargs['filters'] = filters
	filters.pop('uid',None)
	url = 'qshot://{projectname}/{page_type}/filters={filters}'.format(**kwargs)
	url = url.replace("'operator': 'all', ", "'o':'a',")\
	         .replace("'operator': 'and', ", "'o':'a',")\
	         .replace("'operator': 'any', ", "'o':'n',")\
	         .replace("'operator': 'or', ",  "'o':'n',")\
	         .replace("'o':'a','conditions': ",  "'o':'a','c':")\
	         .replace("'o':'n','conditions': ",  "'o':'n','c':")
	widget.setText(url)
	return filters