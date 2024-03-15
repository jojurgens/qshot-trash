##if __name__=='__main__':
##	from os.path import dirname, basename, isfile, join
##	import glob
##	modules = glob.glob(join(dirname(__file__), "*.py"))
##	print('from . import ' + ', '.join(sorted([
##		basename(f)[:-3] for f in modules if isfile(f) and not f.endswith('__init__.py')
##	])))
##
##from . import activity_column, hour_column, qclock_columns, qclock_delegates, qclock_menu, qclock_page, qclock_sidebar, qclock_toolbar
##
