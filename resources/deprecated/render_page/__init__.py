def get_module(what, default=None):    
	if what=='sidebar':
		import render_page.page.render_sidebar as module
	elif what=='columns':
		import render_page.page.render_columns as module
	elif what=='toolbar':
		import render_page.page.render_toolbar as module
	elif what=='shot_sidebar_qube':
		import render_page.page.shot_sidebar_qube as module
	elif what=='page':
		import render_page.page.render_page as module
	else:
		module = default
	return module