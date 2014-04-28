#if __name__=='__main__':
sys.path.append(r'C:\Users\joju\Google Drive\qScripts_jj2\qscripts\apps\nuke')
#import wing
sys.path.append(r'C:\Users\joju\Google Drive\qScripts_jj2\qscripts\packages\qshot\qshot_2_0')
sys.path.append(r'S:\pipeline\external\python\site-packages-64')
sys.path.append(r'C:\Python26\Lib\site-packages')

import qshot.gui.main
gui = qshot.gui.main.QshotWindow()
gui.gui.top_navBar_scrollArea.hide()
gui.gui.infoBox.hide()
wm = hiero.ui.windowManager()
wm.addWindow( gui )