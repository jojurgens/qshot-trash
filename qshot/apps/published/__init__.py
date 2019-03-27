__version__ = '2.3'

def launch():
	from manage import launch
	return launch()

# A lot of crashing started happening when auto selecting first row in grid after load
_CRAZYCRASH = True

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