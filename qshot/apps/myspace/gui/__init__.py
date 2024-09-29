if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(os.path.abspath(__file__))
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)