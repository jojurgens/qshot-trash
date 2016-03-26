##import win32gui, win32ui, win32con, win32api
##hwin = win32gui.GetDesktopWindow()
##width = win32api.GetSystemMetrics(win32con.SM_CXVIRTUALSCREEN)
##height = win32api.GetSystemMetrics(win32con.SM_CYVIRTUALSCREEN)
##left = win32api.GetSystemMetrics(win32con.SM_XVIRTUALSCREEN)
##top = win32api.GetSystemMetrics(win32con.SM_YVIRTUALSCREEN)
##hwindc = win32gui.GetWindowDC(hwin)
##srcdc = win32ui.CreateDCFromHandle(hwindc)
##memdc = srcdc.CreateCompatibleDC()
##bmp = win32ui.CreateBitmap()
##bmp.CreateCompatibleBitmap(srcdc, width, height)
##memdc.SelectObject(bmp)
##memdc.BitBlt((0, 0), (width, height), srcdc, (left, top), win32con.SRCCOPY)
##bmp.SaveBitmapFile(memdc, 'd:/screenshot.bmp')


import sys
from PyQt4.QtGui import QPixmap, QApplication
from datetime import datetime

date = datetime.now()
filename = date.strftime('%Y-%m-%d_%H-%M-%S.jpg')
app = QApplication(sys.argv)
QPixmap.grabWindow(QApplication.desktop().winId()).save('C:\qvisten_pipeline\qshot-dev\work\splosh.jpg', 'jpg')