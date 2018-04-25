import time, os
import qshot
from qshot.lib.dicts import sdict

note_space = True

default_page_config = {
    'viewLayout_box': True,
    'viewLayout_card': True,
    'has_toolbar': True,
    #'has_sidebar': False,
    #'has_details': False,
    'has_subtabs': False,
    #'has_notes':   False,
    #'sidebar_width': 250,
    'textsearch_delay': {'default': 0.6,
                         'Shot': 1},
    'textsearch_minimumLength': {'default': 2,
                                 'Asset': 1,
                                 'User': 1}
}

##pages = {
##	#'has_gallery': ['Project', 'Asset', 'Sequence', 'Shot', 'Take'],
##	#'has_movie': ['Movie', 'Cut', 'Task'],
##	#'has_notes': ['Asset',  'Sequence', 'Shot', 'Take',
##    #              'Version', 'Task'], # 'Scene', 'Playlist', 'Cut', 'Movie', 'Assetfile',
##	#'has_text_search': ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Ticket'],
##    #'has_add_entity': ['Shot', 'User','Asset','Sequence','Take', 'Task'],
##    #'has_edit_entity': ['Take'],
##    #'has_tabs': ['Shot'],
##    #'has_details_tabXXX': ['Shot'],
##    'has_retire': ['Asset', 'Shot', 'Version', 'Task','Take'],
##    # 'has_editMenu': ['Shot'],
##}
##if 'qshot-dev' in __file__:
##	pages['has_retire'].append('Sequence')



projects = {
    'has_takes': ['solan', 'solan2', 'solan3', 'knerten4',
                  'hakkebakke_pilot', 'hakkebakke'],
}

def hasMainTabs(config_page):
	if config_page['page_type']=='Shot'\
			   and not config_page['is_subtab']:
		if config_page['projectname'] in ('solan2','solan3','hakkebakke', 'odd',
		                                  'hakkebakke_purgatory', 'solan3_purgatory',
		                                  'sabeltann'):
			return True
		else:
			return config_page['projectname']=='kutoppen' \
			       and qshot.USERNAME in ('jo','arnfinn','morten','raymond','frode')
	return False



grids = {
    'enableDragXXX': ['Asset','Assetfile', 'Version', 'Shot', 'Note', 'Movie', 'Take'],
    'acceptDropXXX': ['Asset','Assetfile','Sequence','Shot', 'Movie'	,
                      'Project', 'User'],
    'thumbnailRatio': {'default': 1,
                       'Project': 1.7777777,
                       'PublishEvent': 1.7777777,
                       'PublishFile': 1.7777777,
                       'Shot': 1.7777777,
                       'Scene': 1.7777777,
                       'Sequence': 1.7777777,
                       'Version': 1.7777777,
                       'Take': 1.7777777,
                       'Movie': 1.7777777,
                       'Cut': 1.7777777}
}
# dbconfig
permissions = sdict(
    edit = sdict(**{
        'Task.code': qshot.USERNAME in ('jo','joju','sylvia','georg','hege')
    }))

# a lot of misc whatever
thumbnails_always_submenu = True

if qshot.EXECUTABLE == 'rvXXXX':
	SCHEME = 'darker'
elif qshot.EXECUTABLE == 'hiero':
	SCHEME = 'hiero'
else:
	if hasattr(qshot, 'SCHEME'):
		SCHEME = qshot.core.SCHEME
	else:
		SCHEME = 'dark'


# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.
if SCHEME == 'dark':
	from qshot.configg.colors.dark import *
	import qshot.configg.colors.dark as scheme
elif SCHEME == 'light':
	from qshot.configg.colors.light import *
	import qshot.configg.colors.light as scheme
else:
	raise Exception('Unknown colors cheme')

look = scheme.look
COLORS = scheme.look.colors

layoutPrefs = {
    'accordionItemMargins': (10,6,10,15) # ltrb - 6 6 6 6
}
