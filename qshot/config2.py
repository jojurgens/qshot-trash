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
SCHEME = 'darker'
a,b, c = 220, 180, 240

fancy_tooltip = False
fancy_tooltip2 = False
look = sdict(**{
    'documentMode': not NOISY,
    'stylesheets': {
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
                QPushButton:checked{color: rgb(255,255,255);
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
    },
    'colors': {
        'fuckShot': '',#'background-color:rgb(38,38,38)',
        'pissShot': '',#'background-color:rgb(48,48,48)',
        'EntityTabWidget': '',# 'background-color:rgb(62,62,62)',
        'MainWindow': '',#'background-color:rgb(38,38,38)',

        'base': 68,
        'text': (220,220,220),
        'text_grid': (220,220,220),
        'view_background': 60, # QTreeView, part with no rows

        'grid': {
            'gridLines':   (51,51,51),
	        'rowDark':     (65,65,65),
	        'rowLight':    (57,57,57),
	        'rowSelected': (61,81,53),
	        'rowSelectedBlue': (57, 102, 157),
	        'rowHover':    (36,50,87),
	        'hoverCells':  (62,76,52)
	    },

        'accordion':{
            'show_border': NOISY,
            'border_color': 11, # w:200

            'fill_header':    True,
            'headerColor':     50, # w (136,201,134)
            'borderColor':     58, # w (136,201,134)
            'textColor':       200, # w (93,174,90)
            'highlightColor':  (110,192,255),
            'textColor_disabled': 150
        }
    }
})

PRETTY_BLUE = 4
if PRETTY_BLUE==1:
	look['colors']['grid']['rowSelected'] = (68, 121, 186)
elif PRETTY_BLUE==2:
	look['colors']['grid']['rowSelected'] = (76, 128, 191)
elif PRETTY_BLUE==3:
	look['colors']['grid']['rowSelected'] = (57, 102, 157)
elif PRETTY_BLUE==4:
	look['colors']['grid']['rowSelected'] = (52,74,104) # steven's color

# ------------------------------------------------------------------------------
def _copy_look_dict():
	lookcopy = look.copy()
	lookcopy['colors'] = look['colors'].copy()
	lookcopy['colors']['grid'] = look['colors']['grid'].copy()
	lookcopy['colors']['accordion'] = look['colors']['accordion'].copy()
	return lookcopy


_very_dark = False
_look_darker = _copy_look_dict()

_look_darker['colors'].update({
        'base': [66, 60][_very_dark],
        'view_background': [60, 56][_very_dark]
    })
_look_darker['colors']['grid']['rowDark'] = [(64,64,64), (63,63,63)][_very_dark]
_look_darker['colors']['grid']['rowLight'] = [(58,58,58), (57,57,57)][_very_dark]
_look_darker['colors']['text_grid'] = (220,220,220)


if SCHEME=='darker':
	look = _look_darker

# ------------------------------------------------------------------------------




if SCHEME=='white':
	a,b = 240,200
	look['stylesheets'].update({
	        'header': '''
	        background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
	                                          stop:0 rgba({a}, {a}, {a}, 255),
	                                          stop:1 rgba({b}, {b}, {b}, 255));

	        border-bottom-color: rgb(0, 0, 0);'''.format(a=a,b=b),

	        'header_subBar': 'background-color: rgb(159,182,205);', # (159,182,205) -- 185

	        'header_buttons': '''
                QPushButton{color: rgb(66,66,66);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color: orange}
                QPushButton:checked{color: rgb(250,250,250);
                                    font-weight: bold}''',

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

	        'base': 245,
	        'text': (22,22,22),
	        'view_background': 250, # QTreeView, part with no rows

	        'grid': {
	            'gridLines':   (200,200,200),
	            'rowDark':     (244,244,244),
	            'rowLight':    (250,250,250),
	            'rowSelected': (218,234,254),
	            'rowHover':    (255,251,209),
	            'hoverCells':  (255,1,1)
	        }})
	look['colors']['accordion'].update({
	            'headerColor': (136,201,134),
	            'textColor': (93,174,90),
	            'highlightColor': (255,245,130), # (68, 121, 186))
	            'textColor_disabled': 150
	        })


	look['stylesheets']['header_menu'] = \
	    look['stylesheets']['header_menu'].replace('rgb(55,55,55)', 'rgb(210,210,210)')

	import qshot.qt.QtGui as QtGui
	QtGui.QApplication.setStyle('Plastique')

if SCHEME=='motif':
	look['colors'].update({
	    'base': (174,178,195),
	    'text': (20,20,20),

        'grid': {
            'gridLines':    (21,21,21),
            'verticalLines': True,
            'horizontalLines': True,
	        'rowDark':      (87,145,145),
	        'rowLight':     (95,159,159),
	        'rowSelected':  (156,139,191),
	        'rowHover':     (36,50,87),
	        'hoverCells':   (62,76,52)
	    },

	    'view_background': (95,159,159), # QTreeView, part with no rows
	    'accordion':{
	            'show_border': NOISY,
	            'border_color': 11, # w:200
	            'highlightColor':  (22,192,192),
	            'fill_header': True,
	            'headerColor': 50, # w (136,201,134)
	            'borderColor': 58, # w (136,201,134)
	            'textColor': 12, # w (93,174,90)
	            'textColor_disabled': 150
	        }
		})

	look['colors']['accordion']['show_border'] = True
	look['colors']['accordion']['headerColor'] = (193,192,144)
	look['colors']['accordion']['textColor'] = (1,1,1)
	look['stylesheets']['header_menu'] = \
	    look['stylesheets']['header_menu'].replace('rgb(55,55,55)', 'rgb(95,159,159)')
	look['stylesheets']['header_subBar'] = 'background-color: rgb(143,143,143);border: 1pix solid'


	look['stylesheets']['header'] = '''
                    background-color: rgba(193,192,144);
                    border-bottom-color: rgb(0, 0, 0);'''

	look['stylesheets']['subheader_buttons'] = '''
                QPushButton{color: rgb(11,11,11);
                            background-color: transparent;
                            border-color: transparent;}
                QPushButton:hover{color:orange}
                QPushButton:checked{color: rgb(240,240,240);
                                    font-weight: bold}'''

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