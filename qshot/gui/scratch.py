def set_url(self, **kwargs):
	widget = self.gui.url
	try:
		filters = kwargs['filters']
		if filters.get('text_search')=='':
			del(filters['text_search'])

		url = 'qshot://{projectname}/{page_type}/filters={filters}'.format(**kwargs)
		widget.setText(url)

		import pprint
		widget.setToolTip(pprint.pformat(filters))
	except Exception as err:
		widget.setText(repr(err))