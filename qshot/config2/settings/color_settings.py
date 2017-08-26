COLORS = {
    'step': {
        '_default': 'Dark Muted (default)',
        '_schemes': ['Dark Muted (default)',
                     'Dark Strong'],
        'Dark Muted (default)': {
            #'anim':      {'rgb': (68, 85, 110), 'text': 'dark'},
            'anim':      {'rgb': (1, 2, 3), 'text': 'dark'},
            'animatic':  {'rgb': (52, 60, 60), 'text': 'dark'},
            'block':     {'rgb': (73, 73, 100), 'text': 'dark'},
            'cache_anim' : {'rgb': (93, 79, 99), 'text': 'light'},
            'cleanup':   {'rgb': (107, 108, 75), 'text': 'light'},
            'comp':      {'rgb': (114, 89, 72), 'text': 'dark'},
            'default':   {'rgb': (68, 85, 110), 'text': 'dark'},
            'editorial': {'rgb': (55, 60, 66), 'text': 'dark'},
            'layout':    {'rgb': (65, 61, 86), 'text': 'dark'},
            'light':     {'rgb': (72, 104, 77), 'text': 'dark'},
            'render':    {'rgb': (107, 108, 75), 'text': 'light'},
            'shoot':     {'rgb': (68, 85, 110), 'text': 'dark'},
            'vfx':       {'rgb': (63, 96, 92), 'text': 'dark'},
            'water':     {'rgb': (92, 89, 104), 'text': 'dark'}
        },
        'Dark Strong':  {
            #'anim':       {'rgb': (64, 71, 175), 'text': 'dark'},
            'anim':       {'rgb': (100, 200, 300), 'text': 'dark'},
            'block':      {'rgb': (54, 99, 156), 'text': 'dark'},
            'cache_anim': {'rgb': (92, 106, 81), 'text': 'light'},
            'comp':       {'rgb': (108, 86, 66), 'text': 'dark'},
            'default':    {'rgb': (64, 71, 175), 'text': 'dark'},
            'editorial':  {'rgb': (61, 60, 76), 'text': 'dark'},
            'layout':     {'rgb': (87, 78, 141), 'text': 'dark'},
            'light':      {'rgb': (108, 72, 92), 'text': 'dark'},
            'render':     {'rgb': (111, 71, 72), 'text': 'light'},
            'vfx':        {'rgb': (79, 104, 84), 'text': 'dark'},
            'water':      {'rgb': (92, 106, 81), 'text': 'dark'}}
	}
}
for k, cnf in COLORS['step'].items():
	if not k.startswith('_'):
		for step, entry in cnf.items():
			entry.update({'step': step,
			              'entity_type':'Shot',
			              'scheme': k})

del(k,cnf,step, entry)