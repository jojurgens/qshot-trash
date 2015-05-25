'''Set up WingIDE as Python debugger'''
import os, sys
if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
    sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
else:
    sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')

try:
    import wingdbstub
    Ensure = wingdbstub.Ensure
    Ensure()
except Exception as err:
    print 'CONNECTING TO WING FAILED:'
    print repr(err)
    def Ensure():
        print 'fail whale'
