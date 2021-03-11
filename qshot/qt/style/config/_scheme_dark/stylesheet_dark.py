buttonMenu_noIndicator = \
    """
    QPushButton::menu-indicator {
        image: url(:ice.png);
        subcontrol-origin: padding;
        subcontrol-position: right bottom;
        left: 6px;
    }"""

viewButtons = \
    """
    QPushButton {
	    color: lightgrey;
        border: 1px solid BASE;
        %s
        min-width: 30px;
        min-height: 18px;
        background-color: qlineargradient(x1: 0,y1: 0,x2: 0,y2: 1,
                               stop: 0 rgb(70,70,70),stop: 1 rgb(60,60,60));
    }
    QPushButton::menu-indicator {
        image: url(:ice.png);
        subcontrol-origin: padding;
        subcontrol-position: right bottom;
        left: 6px;
    }
    QPushButton:checked {
        background-color: qlineargradient(x1: 0,y1: 0,x2: 0,y2: 1,
                                          stop: 0 rgb(63,63,63),stop: 1 rgb(51,51,51));
    }"""