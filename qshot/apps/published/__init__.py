__version__ = 'beta 4b'

# to run in Maya:
'''
"""
import sys, time
import pymel.all as p

tm = time.time()
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')
import qshot.apps.published.published_window as pub
print 'imports',round(time.time()-tm, 3)

reload(pub)
pub.refresh()

"""

appx = pub.PublishApp()
appx.show()
'''
