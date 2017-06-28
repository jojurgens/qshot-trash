import os, sys

def wing():
	'''Set up WingIDE as Python debugger'''
	if all(['Wing' not in p for p in sys.path]):
		if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
			sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
		else:
			sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')

	#if not force and not ENABLE_WING:
	#	return

	try:
		import wingdbstub
		Ensure = wingdbstub.Ensure
		Ensure()
	except Exception as err:
		print 'CONNECTING TO WING FAILED:'
		print repr(err)
		def Ensure():
			print 'wing.Ensure() failed'

if __name__=='__main__':
	wing()