__all__ = ('BUTTON_CSS', 'buttonStyle', 'greyButtonStyle')
import qshot as _qshot

BUTTON_CSS = {
    'blue': """
        QPushButton {
        padding: 7px;
        font-weight: bold;
        background: #4479BA;
        color: #FFF;
        border: solid 1px #20538D;
        border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
        }""",
    'grey': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(100,100,100);
            color: #FFF;
            border: solid 1px #20538D;
            border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
         }""",

    'greyButton2': """
        QPushButton {
	        padding-left:    7px;
	        padding-right:  10px;
	        padding-top:     4px;
	        padding-bottom:  4px;
	        font-weight: bold;
	        /*background: #4479BA;*/
	        background: rgb(100,100,100);
	        color:  white;
	        border: 1px solid rgb(20,20,20);
	        border-radius: 4px;
	    }
	    QPushButton::hover {
	        background: rgb(130,130,130);
	    }
	    QPushButton::disabled {
	        background:  rgb(85,85,85);
	        color:  rgb(125,125,125);
	    }
	    QPushButton::menu-indicator {
	        subcontrol-origin: padding;
	        subcontrol-position: right center;
	        left:0px;
	        right:4px;
	    }""",

    'disabled': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(110,110,110);
            color: rgb(150,150,150);
            border: solid 1px #20538D;
            border-radius: 4px;
         }""",

    'menuIndicator': """
        QPushButton::menu-indicator {{
            subcontrol-origin: padding;
            subcontrol-position: right center;
            left:21px;
            right:21px;
        }}"""
}

if _qshot._GUI_STYLE == 'light':
	BUTTON_CSS['grey'] = (BUTTON_CSS['grey']
	                            .replace('rgb(100,100,100)', 'rgb(200,200,200)')
	                            .replace('rgb(20,20,20)', 'rgb(70,70,70)'))
	BUTTON_CSS['greyButton2'] = (BUTTON_CSS['greyButton2']
	                             .replace('rgb(100,100,100)', 'rgb(200,200,200)')
	                             .replace('rgb(20,20,20)', 'rgb(70,70,70)'))

BUTTON_CSS['blueButton'] = BUTTON_CSS['blue']
BUTTON_CSS['greyButton'] = BUTTON_CSS['grey']




def buttonStyle(what='', radius=2, padding=4, paddingSide=6, color=80):
	BUTTSTYLE = ("""
        QPushButton {{
        	padding-top: {padding}px;
        	padding-bottom: {padding}px;
        	padding-left: {paddingSide}px;
        	padding-right: {paddingSide}px;
        	font-size:11px;
        	background: rgb({color},{color},{color});
        	color: #FFF;
        	border: 1px solid #373737;
        	border-radius: {radius}px;
         }}
        QPushButton::hover {{
        	background: rgb(90,90,90);
        	border-top: 1px solid rgb(57,81,114);
        	border-bottom: 1px solid rgb(57,81,114);
         }}
        QPushButton::pressed {{
        	background: rgb(95,95,95);
        	border: 1px solid rgb(57,81,114);
         }}
        QPushButton::menu-indicator {{
        	subcontrol-origin: padding;
        	subcontrol-position: right center;
        	left:21px;
        	right:21px;
        }}""".format(**locals()))
	return BUTTSTYLE


def greyButtonStyle(size='', radius=4,
                    padding=None,
                    background_color=100, background_color_hover=None, background_color_press=None):
	"""Quick hack to construct the stylesheet for a button. Don't expect this to work too well"""
	hover_color = css_color(background_color_hover or background_color + 10)
	press_color = css_color(background_color_press or background_color + 20)
	background_color = css_color(background_color)

	if size=='medium':
		padding = [10,10,7,7]
	elif not padding:
		padding = [7,7,4,4]

	#padding_left = padding_left or (padding_sides or padding)
	#padding_right = padding_right or (padding_sides or padding)
	#padding_top = padding_top or  padding
	#padding_bottom = padding_bottom or  padding

	BUTTSTYLE = ("""
        QPushButton {{
        	padding-left: {padding[0]}px;
        	padding-right: {padding[1]}px;
        	padding-top: {padding[2]}px;
        	padding-bottom: {padding[3]}px;
        	font-size:11px;
        	background: {background_color};
        	color: #FFF;
	        border: 1px solid rgb(20,20,20);
        	border-radius: {radius}px;
         }}
        QPushButton::hover {{
        	background: {hover_color};
         }}
        QPushButton::pressed {{
        	background: {press_color};
         }}
        QPushButton::menu-indicator {{
        	subcontrol-origin: padding;
        	subcontrol-position: right center;
        	left:21px;
        	right:21px;
        }}""".format(**locals()))
	return BUTTSTYLE