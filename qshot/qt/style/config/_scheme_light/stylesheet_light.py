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
        border: 1px solid rgb(220,220,220);
        %s
        min-width: 30px;
        min-height: 18px;
        background-color: qlineargradient(x1: 0,y1: 0,x2: 0,y2: 1,
                               stop: 0 rgb(240,240,240), stop: 1 rgb(230,230,230));
    }
    QPushButton::menu-indicator {
        image: url(:ice.png);
        subcontrol-origin: padding;
        subcontrol-position: right bottom;
        left: 6px;
    }
    QPushButton:checked {
        border: 1px solid rgb(200,200,200);
        background-color: qlineargradient(x1: 0,y1: 0,x2: 0,y2: 1,
                                          stop: 0 rgb(210,210,210),stop: 1 rgb(200,200,200));
    }"""