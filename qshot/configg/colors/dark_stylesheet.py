import qshot.configg.gui as guiconf
look = guiconf.look
colors = look['colors']

CHECKBOX = ("""
		QCheckBox {
		    spacing: 5px;
	        margin-right: 3px;
	        margin-bottom: 4px;

		}
	    /*QLabel { qproperty-alignment: AlignBottom; }*/

		QCheckBox::indicator {
		    width: 13px;
		    height: 13px;
		}
		QCheckBox::indicator:unchecked {
		    image: url(:/icons/checkBox/unchecked.png);}
		QCheckBox::indicator:unchecked:hover {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QCheckBox::indicator:unchecked:pressed {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QCheckBox::indicator:checked {
		    image: url(:/icons/checkBox/checked.png);}
		QCheckBox::indicator:checked:hover {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QCheckBox::indicator:checked:pressed {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QCheckBox::indicator:indeterminate:hover {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}
		QCheckBox::indicator:indeterminate:pressed {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}


		QAbstractItemView::indicator:unchecked {
		    image: url(:/icons/checkBox/unchecked.png);}
		QAbstractItemView::indicator:unchecked:hover {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QAbstractItemView::indicator:unchecked:pressed {
		    image: url(:/icons/checkBox/unchecked_hover.png);}
		QAbstractItemView::indicator:checked {
		    image: url(:/icons/checkBox/checked.png);}
		QAbstractItemView::indicator:checked:hover {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QAbstractItemView::indicator:checked:pressed {
		    image: url(:/icons/checkBox/checked_hover.png);}
		QAbstractItemView::indicator:indeterminate:hover {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}
		QAbstractItemView::indicator:indeterminate:pressed {
		    image: url(:/icons/checkBox/checked-checkbox-16.png);}
	""")

# normal tabs,but only show active one
TABWIDGET_STYLESHIT_single_tab = """
        QTabWidget#EntityTabs-tabBar::pane { /* The tab widget frame */
             border-top: 1px solid rgb(35,35,35);
             margin: 0px,0px,0px,10px;
             border: 3px;
             background-color: pink;
             border-top: 1px solid rgb(55,55,55);
         }
         QTabBar#EntityTabs-tabBar::tab {
             background: transparent;
             border: 1px solid transparent;
             border-bottom: 1px solid rgb(55,55,55);
             border-top-left-radius: 5px;
             border-top-right-radius: 5px;
             min-width: 8ex;
             font-size: 11px;
             color: rgb(200,200,200);

             padding: 2px;
             padding-left: 10px;
             padding-right: 10px;
             padding-top: 3px;
             margin-top:10px;
         }
         QTabBar#EntityTabs-tabBar::tab:hover {
             background: rgb(74,74,74);
             /*border-top-left-radius: 0px;
             border-top-right-radius: 0px;*/

             border-top: 1px solid rgb(55,55,55);
             border-left: 1px solid rgb(55,55,55);
             border-right: 1px solid rgb(55,55,55);

             /*border-bottom: 1px solid grey;*/
        }
         QTabBar#EntityTabs-tabBar::tab:!selected {
             color:rgb(222,222,222);
         }
         QTabBar#EntityTabs-tabBar::tab:selected {

             font-weight: bold;
             background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                         stop: 0 rgb(80,80,80),
                                         stop: 1.0 rgb(72,72,72));
             color: white;
             border: 1px solid rgb(55,55,55);
             border-bottom: transparent;
             /*
             font-weight: bold;
             background: rgb(79,79,79);
             background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                         stop: 0 rgb(79,79,79),
                                         stop: 1.0 rgb(69,69,69));
             color: white;
             border: 1px solid rgb(55,55,55);
             border-bottom: 1px solid grey;
            */
         }"""

# pretty link style
_TABWIDGET_STYLESHIT = """
        QTabWidget::pane { /* The tab widget frame */
            border-top: 1px solid rgb(KAKKA);
            margin: 0px,0px,0px,10px;
            border: 3px;
            border-top: 1px solid rgb(KAKKA);
         }
        QTabBar::tab {
            background: transparent;
            border: 1px solid transparent;
            /*border-bottom: 0px;*/
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            min-width: 8ex;
            font-size: 11px;

            padding: 22px;
            padding-left: 10px;
            padding-right: 10px;
            padding-top: 2px;
            margin-top: 1px;
         }
         QTabBar::tab:hover {background-color: rgb(TAB_HOVER);}
         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);
                                 border-bottom: 1px solid rgb(KAKKA);}
         QTabBar::tab:selected {
             font-weight: bold;
             /*color:rgb(254,194,58);*/
             color: rgb(TEXT_SELECTED);
             border-bottom: 2px solid grey;
        }
"""

# more maya'ish tabs
##_TABWIDGET_STYLESHIT = """
##        QTabWidget::pane { /* The tab widget frame */
##            border-top: 1px solid rgb(KAKKA);
##            margin: 0px,0px,0px,10px;
##            border: 3px;
##            border-top: 1px solid rgb(KAKKA);
##         }
##        QTabBar::tab {
##            background: rgb(50,50,50);
##            border: 1px solid transparent;
##            border-bottom: 0px;
##            border-top-left-radius: 3px;
##            border-top-right-radius: 3px;
##            min-width: 8ex;
##            font-size: 11px;
##
##            padding: 2px;
##            padding-left: 10px;
##            padding-right: 10px;
##            padding-top: 2px;
##            margin-top: 1px;
##            margin-right: 1px;
##            margin-left: 1px;
##         }
##         QTabBar::tab:hover {background-color: rgb(TAB_HOVER);}
##         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);}
##         QTabBar::tab:selected {
##             /*font-weight: bold;
##             color:rgb(254,194,58);*/
##             background-color: rgb(111,111,111);
##             color: white;
##             border-bottom: 2px rgb(111,111,111);
##        }
##"""


APPLICATION_STYLESHEET = """
         QStatusBar::item {
             border: 0px solid black; }
         /*QMenu{
             background-color: yellow;
             color: black;
         }
         QMenu::tearoff{
             background-color: green;
         }*/
"""
TABWIDGET_STYLESHIT = _TABWIDGET_STYLESHIT.replace('KAKKA','55,55,55')\
                                          .replace('TAB_HOVER','55,55,55')\
                                          .replace('TEXT_NOT_SELECTED','222,222,222')\
                                          .replace('TEXT_SELECTED','250,250,250')
TABWIDGET_STYLESHIT2 = TABWIDGET_STYLESHIT_single_tab


DARK_SCROLLBAR = """

QScrollBar:horizontal
{
    height: 15px;
    margin: 3px 15px 3px 15px;
    border: 1px transparent #2A2929;
    border-radius: 4px;
    background-color: [window]; /* #2A2929*/
}

QScrollBar::handle:horizontal
{
    background-color: rgb(78,78,78);/*dritten*/
    min-width: 5px;
    border-radius: 4px;
}

QScrollBar::add-line:horizontal
{
    margin: 0px 3px 0px 3px;
    border-image: url(:/qss_icons/rc/right_arrow_disabled.png);
    width: 10px;
    height: 10px;
    subcontrol-position: right;
    subcontrol-origin: margin;
}

QScrollBar::sub-line:horizontal
{
    margin: 0px 3px 0px 3px;
    border-image: url(:/qss_icons/rc/left_arrow_disabled.png);
    height: 10px;
    width: 10px;
    subcontrol-position: left;
    subcontrol-origin: margin;
}

QScrollBar::add-line:horizontal:hover,QScrollBar::add-line:horizontal:on
{
    border-image: url(:/qss_icons/rc/right_arrow.png);
    height: 10px;
    width: 10px;
    subcontrol-position: right;
    subcontrol-origin: margin;
}


QScrollBar::sub-line:horizontal:hover, QScrollBar::sub-line:horizontal:on
{
    border-image: url(:/qss_icons/rc/left_arrow.png);
    height: 10px;
    width: 10px;
    subcontrol-position: left;
    subcontrol-origin: margin;
}

QScrollBar::up-arrow:horizontal, QScrollBar::down-arrow:horizontal
{
    background: none;
}


QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal
{
    background: none;
}

QScrollBar:vertical
{
    background-color: [window]; /* #2A2929*/
    width: 16px;
    margin: 15px 3px 15px 3px;
    border: 1px transparent #2A2929;
    border-radius: 4px;
}

QScrollBar:vertical QTreeView
{
    background-color: [base];
}

QScrollBar::handle:vertical
{
    background-color: rgb(78,78,78);/*dritten*/
    min-height: 5px;
    border-radius: 4px;
}

QScrollBar::sub-line:vertical
{
    margin: 3px 0px 3px 0px;
    border-image: url(:/qss_icons/rc/up_arrow_disabled.png);
    height: 10px;
    width: 10px;
    subcontrol-position: top;
    subcontrol-origin: margin;
}

QScrollBar::add-line:vertical
{
    margin: 3px 0px 3px 0px;
    border-image: url(:/qss_icons/rc/down_arrow_disabled.png);
    height: 10px;
    width: 10px;
    subcontrol-position: bottom;
    subcontrol-origin: margin;
}

QScrollBar::sub-line:vertical:hover,QScrollBar::sub-line:vertical:on
{

    border-image: url(:/qss_icons/rc/up_arrow.png);
    height: 10px;
    width: 10px;
    subcontrol-position: top;
    subcontrol-origin: margin;
}


QScrollBar::add-line:vertical:hover, QScrollBar::add-line:vertical:on
{
    border-image: url(:/qss_icons/rc/down_arrow.png);
    height: 10px;
    width: 10px;
    subcontrol-position: bottom;
    subcontrol-origin: margin;
}

QScrollBar::up-arrow:vertical, QScrollBar::down-arrow:vertical
{
    background: none;
}


QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical
{
    background: none;
}
"""

DARK_SCROLLBAR_MINIMAL = """
QScrollBar:vertical
{
    width: 10px;
    margin: 0px 0px 0px 0px;
}
/*
QScrollBar::sub-line,QScrollBar::add-line{
    background-color: pink;}
*/
QScrollBar::up-arrow, QScrollBar::down-arrow{
    background-color: transparent;
    border: 1px solid transparent;
    margin: 0px 0px 0px 0px;
}
QScrollBar::add-page, QScrollBar::sub-page{
    background-color: rgb(40,40,40);
}
QScrollBar::handle{
    background-color: rgb(170,70.70)
    min-height: 25px;
}
"""

DARK_COMBO = """


QComboBox
{
    /*selection-background-color: #3d8ec9;*/
    background-color: rgb(80, 80, 80);
    border-style: solid;
    border: 1px solid rgb(55, 55, 55);
    border-radius: 2px;
    padding: 1px;
    padding-left: 4px;
    /*min-width: 75px;*/
}
/*
##QComboBox,QAbstractSpinBox,QLineEdit,QTextEdit,QPlainTextEdit,QAbstractView,QTreeView
##{
##    border: 1px solid rgb(60,60,60);
##    color: silver;
##}
##
##QComboBox:hover,QAbstractSpinBox:hover,QLineEdit:hover,QTextEdit:hover,QPlainTextEdit:hover,QAbstractView:hover,QTreeView:hover
##{
##    border: 1px solid #78879b;
##    color: silver;
##}
##
##QComboBox:on
##{
##    background-color: #626873;
##    padding-top: 3px;
##    padding-left: 4px;
##    selection-background-color: #4a4a4a;
##}
*/
QComboBox:on
{
    background-color: rgb(85, 85, 85);
}
/*
##QComboBox QAbstractItemView
##{
##    background-color: rgb(50,50,50);
##    border-radius: 2px;
##    border: 1px solid #444;
##    selection-background-color: #3d8ec9;
##}
##
##QComboBox:editable{
##    background-color: rgb(55,55,55);
##}
*/

QComboBox:editable{
    background-color: [BASE];
}

QComboBox:disabled{
    background-color: rgb(55,55,55);
}

QComboBox::drop-down:editable
{
    background-color: rgb(80, 80, 80);
}


QComboBox::drop-down
{
/*background-color: rgb(75,75,75);*/
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 15px;

    border-left: 1px solid rgb(60, 60, 60);
    border-top-right-radius: 3px;
    border-bottom-right-radius: 3px;
}

QComboBox::drop-down:disabled
{

    border-left: 1px solid rgb(45,45,45);
}


QComboBox::down-arrow
{
    image: url(:/qss_icons/rc/down_arrow_disabled.png);
}

QComboBox QLineEdit
{
    background-color: #EE82EE;
}


QComboBox::down-arrow:on, QComboBox::down-arrow:hover,
QComboBox::down-arrow:focus
{
    image: url(:/qss_icons/rc/down_arrow.png);
}"""

DARK_TABS = """
QTabWidget{
    border: 1px solid red;
}

QTabWidget::pane {
    border: 1px solid green;
    border-radius: 3px;
    padding: 0px;
}

QTabBar
{
    border-bottom: 1px solid [DARK_TAB_LINE];
    background-color: [BASE]; /*55*/
    qproperty-drawBase: 0;
    left: 5px; /* move to the right by 5px */
}
/*
QTabBar:focus
{
    border: 0px transparent black;
}
*/
QTabBar::close-button  {
    image: url(:/qss_icons/rc/close.png);
    background: transparent;
}

QTabBar::close-button:hover
{
    image: url(:/qss_icons/rc/close-hover.png);
    background: transparent;
}

QTabBar::close-button:pressed {
    image: url(:/qss_icons/rc/close-pressed.png);
    background: transparent;
}

/* TOP TABS */
QTabBar::tab:top {
    color: rgb(244,244,244);
    background-color: [WINDOW];
    border: 1px solid rgb(95,95,95);
    border-bottom: 1px transparent black;
    padding: 5px;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
}

QTabBar::tab:top:!selected
{
    color: #b1b1b1;
    background-color: [BASE]; /*55*/
    border: 1px transparent #4A4949;
    /*border-bottom: 1px transparent #4A4949;*/
    border-bottom: 1px solid [DARK_TAB_LINE];
    border-top-left-radius: 0px;
    border-top-right-radius: 0px;
}

QTabBar::tab:top:!selected:hover {
    background-color: #48576b;
}

/* BOTTOM TABS */
QTabBar::tab:bottom {
    color: #b1b1b1;
    border: 1px solid #4A4949;
    border-top: 1px transparent black;
    background-color: #302F2F;
    padding: 5px;
    border-bottom-left-radius: 2px;
    border-bottom-right-radius: 2px;
}

QTabBar::tab:bottom:!selected
{
    color: #b1b1b1;
    background-color: #201F1F;
    border: 1px transparent #4A4949;
    border-top: 1px transparent #4A4949;
    border-bottom-left-radius: 0px;
    border-bottom-right-radius: 0px;
}

QTabBar::tab:bottom:!selected:hover {
    background-color: #78879b;
}

/* LEFT TABS */
QTabBar::tab:left {
    color: #b1b1b1;
    border: 1px solid #4A4949;
    border-left: 1px transparent black;
    background-color: #302F2F;
    padding: 5px;
    border-top-right-radius: 2px;
    border-bottom-right-radius: 2px;
}

QTabBar::tab:left:!selected
{
    color: #b1b1b1;
    background-color: #201F1F;
    border: 1px transparent #4A4949;
    border-right: 1px transparent #4A4949;
    border-top-right-radius: 0px;
    border-bottom-right-radius: 0px;
}

QTabBar::tab:left:!selected:hover {
    background-color: #48576b;
}


/* RIGHT TABS */
QTabBar::tab:right {
    color: #b1b1b1;
    border: 1px solid #4A4949;
    border-right: 1px transparent black;
    background-color: #302F2F;
    padding: 5px;
    border-top-left-radius: 2px;
    border-bottom-left-radius: 2px;
}

QTabBar::tab:right:!selected
{
    color: #b1b1b1;
    background-color: #201F1F;
    border: 1px transparent #4A4949;
    border-right: 1px transparent #4A4949;
    border-top-left-radius: 0px;
    border-bottom-left-radius: 0px;
}

QTabBar::tab:right:!selected:hover {
    background-color: #48576b;
}

QTabBar QToolButton::right-arrow:enabled {
     image: url(:/qss_icons/rc/right_arrow.png);
 }

 QTabBar QToolButton::left-arrow:enabled {
     image: url(:/qss_icons/rc/left_arrow.png);
 }

QTabBar QToolButton::right-arrow:disabled {
     image: url(:/qss_icons/rc/right_arrow_disabled.png);
 }

 QTabBar QToolButton::left-arrow:disabled {
     image: url(:/qss_icons/rc/left_arrow_disabled.png);
 }

/*
QPushButton {
    background: rgb(80,80,80);
    border: solid 1px rgb(50,50,50);
    border-radius: 2px;
    padding: 4px;
    margin: 1px;
 }
QPushButton::hover {
    background: rgb(80,80,80);
 }
QPushButton::pressed {
    background:  rgb(87,87,87);
 }


QPushButton['flat="1"'] {
    background: transparent;
    border: solid 1px transparent;
 }
*/
"""

TREEVIEW = """
/*
QTreeView, QListView
{
    border: 1px solid #444;
   background-color: #201F1F;
}*/

QTreeView:branch:selected, QTreeView:branch:hover
{
    background: url(:/qss_icons/rc/transparent.png);
}

QTreeView::branch:has-siblings:!adjoins-item {
    border-image: url(:/qss_icons/rc/transparent.png);
}

QTreeView::branch:has-siblings:adjoins-item {
    border-image: url(:/qss_icons/rc/transparent.png);
}

QTreeView::branch:!has-children:!has-siblings:adjoins-item {
    border-image: url(:/qss_icons/rc/transparent.png);
}

QTreeView::branch:has-children:!has-siblings:closed,
QTreeView::branch:closed:has-children:has-siblings {
    image: url(:/qss_icons/rc/branch_closed.png);
}

QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings  {
    image: url(:/qss_icons/rc/branch_open.png);
}

QTreeView::branch:has-children:!has-siblings:closed:hover,
QTreeView::branch:closed:has-children:has-siblings:hover {
    image: url(:/qss_icons/rc/branch_closed-on.png);
    }

QTreeView::branch:open:has-children:!has-siblings:hover,
QTreeView::branch:open:has-children:has-siblings:hover  {
    image: url(:/qss_icons/rc/branch_open-on.png);
    }

QListView::item:!selected:hover, QListView::item:!selected:hover, QTreeView::item:!selected:hover  {
    background: rgba(0, 0, 0, 0);
    outline: 0;
    color: #FFFFFF
}
/*
QListView::item:selected:hover, QListView::item:selected:hover, QTreeView::item:selected:hover  {
    background: #3d8ec9;
    color: #FFFFFF;
}
*/
"""

QHEADER = """
QHeaderView
{
    border-bottom: 1px red;
    border-radius: 2px;
    margin: 0px;
    padding: 0px;
}

QHeaderView::section  {
    background-color: rgb(80,80,80); /*#3A3939*/
    color: rbg(241,1,241);
    padding: 4px;
    border: 1px solid #282828; /*#6c6c6c;*/
    border-top: 0px solid transparent; /*#6c6c6c;*/
    border-radius: 0px;
    text-align: center;
}
QHeaderView::section:hover  {
    background-color: rgb(85,85,85);
}

QHeaderView::section::vertical::first, QHeaderView::section::vertical::only-one
{
   /* border-top: 1px solid yellow;#6c6c6c;*/
    border-left: 1px solid #282828;/*#6c6c6c;*/
}

QHeaderView::section::vertical
{
    border-top: green;
}

QHeaderView::section::horizontal::first, QHeaderView::section::horizontal::only-one
{
    border-left: 1px solid #282828;/*#6c6c6c;*/
}

QHeaderView::section::horizontal
{
    border-left: pink;
}


QHeaderView::section:checked
 {
    color: white;
    background-color: #5A5959;
 }

 /* style the sort indicator */
QHeaderView::down-arrow {
    image: url(:/qss_icons/rc/down_arrow.png);
}

QHeaderView::up-arrow {
    image: url(:/qss_icons/rc/up_arrow.png);
}"""

from qshot.qt import QtGui


class ScrollBar(QtGui.QScrollBar):
	def sliderChange(self, *x):
		style = self.styleSheet()
		if self.maximum() == 0:
			style = DARK_SCROLLBAR.replace('background-color: rgb(78,78,78);/*dritten*/',
			                               'background-color: rgb(65,65,65);/*dritten*/')
		else:
			style = DARK_SCROLLBAR#.replace('background-color: rgb(78,78,78);/*dritten*/',
			#                               'background-color: rgb(78,78,78);/*dritten*/')
		self.setStyleSheet(style)

# PROGESSBAR DELEGATE STYLESHEET

##				QProgressBar {
##					 border: 2px solid grey;
##					 border-radius: 5px;
##				 }
##
##				 QProgressBar::chunk {
##					 background-color: #05B8CC;
##					 width: 20px;
##				 }