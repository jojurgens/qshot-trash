import time, os
from qshot.lib.dicts import sdict
class UserError(Exception):
	pass
class DatabaseError(BaseException):
	pass

print_calls = {
    'startup': False,
    'api.query/args': False,
    'sql.find.find_shots - query': False
}
sql_echo = False
sql_echo_updates = False

note_space = True


default_page_config = {
    'auto_load': False,
    'viewLayout_box': 1,
    'viewLayout_card': 1,
    'has_toolbar': 1,
    'has_sidebar': 0,
    'has_details': 0,
    'has_subtabs': 0,
    'has_notes':   0,
    'sidebar_width': 250,
    'textsearch_delay': 0.6
}

pages = {
	#'has_gallery': ['Project', 'Asset', 'Sequence', 'Shot', 'Take'],
	'has_notes': ['Asset', 'Task', 'Shot'],
	'has_text_search': ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Ticket'],
    'has_add_entity': ['User','Asset','Sequence','Take'],
    'has_open_dir':   ['Asset','Sequence','Take'],
    'has_tabs': ['Shot'],
    'has_details_tabXXX': ['Shot'],
    #'has_retire': ['Asset','Sequence','Shot','Version','Note','Take']
    'has_retire': ['Asset', 'Shot','Version','Task','Take']
}


def get_gui_config(page_type, project, what, **kwargs):
	if what=='solan_sidebar_hack'\
		and page_type=='Shot' and project['code'] in ('solan2','solan2_animatic3'):
		return True
	if what=='main_area_tabs_for_fucks_sake'\
	   and 'solan' in project['code']\
	   and page_type=='Shot':
		return True
	return False

grids = {
    'enableDragXXX': ['Asset','Assetfile', 'Version'],
    'acceptDropXXX': ['Asset','Assetfile','Sequence','Shot'],
##    'dropFileTypes': {
##        'Assetfile': ['image'],
##        'Asset': ['image','movie','scene','folder'],
##        'Sequence': ['image','movie','scene','folder'],
##    }
}

_USR = os.getenv('USER', os.getenv('USERNAME'))
permissions = sdict(
    edit = sdict(**{
        'Task.code': _USR in ('jo','joju','sylvia','georg','hege')
    }))

# http://web.njit.edu/~kevin/rgb.txt.html
RED, GREEN, BLUE = (255,1,1), (1,255,1), (1,1,255)
LIGHT_SLATE_GREY = (119, 136, 153)
SLATE_GRAY_BLUISH = (159,182,205)
TRUE_IRIS_BLUE = (3,180,204)

NOISY = False
DARK_WINDOW = False
SCHEME = 'dark'
a,b, c = 190, 160, 240
#a,b = 211, 115

look = sdict(**{
    'documentMode': not NOISY,
    'stylesheets': {
##        'header': '''
##                    background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
##                                                      stop:0 rgba(211, 211, 211, 255),
##                                                      stop:1 rgba(115, 115, 115, 255));
##
##                    border-bottom-color: rgb(0, 0, 0);''',
        'header': '''
                    background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                                                      stop:0 rgba({a}, {a}, {a}, 255),
                                                      stop:1 rgba({b}, {b}, {b}, 255));

                    border-bottom-color: rgb(0, 0, 0);'''.format(a=a,b=b),

        'header_subBar': 'background-color: rgb(43,43,43);', # 185

        'header_buttons': '''
                QPushButton{color: rgb(66,66,66);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color: orange}
                QPushButton:checked{color: rgb(250,250,250);
                                    font-weight: bold}''',

        'subheader_buttons': '''
                QPushButton{color: rgb(180,180,180);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color:orange}
                QPushButton:checked{color: rgb(230,230,230);
                                    font-weight: bold}''',

        'header_menu': """
                QMenu {
                   background-color: rgb(55,55,55);
                   margin: 2px; /* some spacing around the menu */
                }
                QMenu::item {
                   padding: 10px 30px 10px 10px; /*trbl*/
                   font-size: 12px;
                   border-bottom: 1px solid rgb(60,60,60);
                }
                QMenu::item:selected {
                    color: red;
                }""",
        'tooltip': 'QToolTip { color: black; background-color: rgb(245,234,178); border: 1px solid white; }',
        'tooltipXX': """
                QToolTip {
                    background-color: rgb(245,234,178);
                    color: black;
                    white-space: pre;
                    border: 1px solid rgb(20,20,20) ;
                    }"""
##        'header_buttons': [# if silver header
##                           ("""
##                            QPushButton{color:rgb(64,64,64);
##                                        background-color: transparent;}
##                            QPushButton:hover{color:orange;}
##                            QPushButton:checked{color:rgb(232,232,232);}
##                            QPushButton:focus:pressed {color:orange;}
##                            """),
##                           # if dark header
##                           ("""
##                            QPushButton{color: rgb(180,180,180);}
##                            QPushButton:pressed {background-color: #3c3c3c;}
##                            QPushButton:checked {color: rgb(230,230,230);
##                            background-color: transparent; font-weight: bold}}""")][DARK_WINDOW],
##        'header_subBar_buttons': 'background-color: rgb(33,33,33);', # 185
    },
    'colors': {
        'fuckShot': '',#'background-color:rgb(38,38,38)',
        'pissShot': '',#'background-color:rgb(48,48,48)',
        'EntityTabWidget': '',# 'background-color:rgb(62,62,62)',
        'MainWindow': '',#'background-color:rgb(38,38,38)',

        'base': 68,
        'view_background': 50, # QTreeView, part with no rows
        'accordion':{
            'show_border': NOISY,
            'border_color': 11, # w:200

            'fill_header': True,
            'header_color': 50, # w (136,201,134)
            'header_border_color': 58, # w (136,201,134)
            'header_text_color': 200, # w (93,174,90)
            'header_text_color_disabled': 150
        }
    }
})

if SCHEME=='white':
	a,b = 240,200
	look['stylesheets'].update({
	        'header': '''
	                    background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
	                                                      stop:0 rgba({a}, {a}, {a}, 255),
	                                                      stop:1 rgba({b}, {b}, {b}, 255));

	                    border-bottom-color: rgb(0, 0, 0);'''.format(a=a,b=b),

	        'header_subBar': 'background-color: rgb(159,182,205);', # (159,182,205) -- 185

	        'header_menu': """
	                QMenu {
	                   color: black;
	                   background-color: rgb(55,55,55);
	                   margin: 2px; /* some spacing around the menu */
	                }
	                QMenu::item {
	                   padding: 10px 30px 10px 10px; /*trbl*/
	                   font-size: 12px;
	                   border-bottom: 1px solid rgb(60,60,60);
	                }
	                QMenu::item:selected {
	                    color: red;
	                }"""
	})
	look['colors'].update({
	        'fuckShot': '',#'background-color:rgb(38,38,38)',
	        'pissShot': '',#'background-color:rgb(48,48,48)',
	        'EntityTabWidget': '',# 'background-color:rgb(62,62,62)',
	        'MainWindow': '',#'background-color:rgb(38,38,38)',

	        'base': 250,
	        'view_background': 50, # QTreeView, part with no rows
	        'accordion':{
	            'show_border': NOISY,
	            'border_color': 11, # w:200

	            'fill_header': True,
	            'header_color': 50, # w (136,201,134)
	            'header_border_color': 58, # w (136,201,134)
	            'header_text_color': 200, # w (93,174,90)
	            'header_text_color_disabled': 150
	        }
		})



	look['colors']['base'] = 240
	look['colors']['view_background'] = 230
	look['colors']['accordion']['header_color'] = (136,201,134)
	look['colors']['accordion']['header_text_color'] = (93,174,90)
	look['stylesheets']['header_menu'] = \
	    look['stylesheets']['header_menu'].replace('rgb(55,55,55)', 'rgb(210,210,210)')
	import qshot.qt.QtGui as QtGui
	QtGui.QApplication.setStyle('Plastique')

def _ding_dong_diddle(data):
	for k, v in data.items():
		if isinstance(v, bool):
			continue
		elif isinstance(v, int):
			data[k] = (v,v,v)
		elif isinstance(v, dict):
			data[k] = _ding_dong_diddle(v)
	return data
look = _ding_dong_diddle(look)