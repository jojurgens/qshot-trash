

def list_callable2(filepath):
	import imp
	module = imp.load_source('module', __file__)

	def _do_print(module):
		md = module.__dict__
		names = [md[c].__name__ for c in md
                 if (callable(md[c])
                     and md[c].__module__ == module.__name__
                     and md[c].__name__[0]!='_')]
		print module.__name__, '-', ', '.join(sorted(names))
		return sorted(names)

	globs = globals().copy()
	for k in sorted(globs.keys()):
		v = globs[k]
		if k!='_do_print' and not k.startswith('_'):
			try:
				_do_print(v)
			except AttributeError:
				pass




IMPORTS = []
import inspect
def _track_imports():
	import __builtin__
	original_import_builtin = __builtin__.__import__
	def newimp(name, *x):
		tm = time.time()
		caller = inspect.currentframe().f_back
		imported = original_import_builtin(name, *x)
		IMPORTS.append([time.time()-tm, name, caller.f_globals.get('__name__')])
		#print round(time.time()-tm, 3), name, caller.f_globals.get('__name__')
		return imported

	__builtin__.__import__ = newimp

if __name__=='__main__':
	_track_imports()

	import projex.sorting
	import projex.enum
	import projex.text

	import projexui.resources
	import projexui.xexporter
	##from projexui.widgets.xpopupwidget import XPopupWidget
	import projexui.xpainter
	from projexui.widgets.xtreewidget import *

	for import_time, name, caller in sorted(IMPORTS):
		print round(import_time, 3), name, caller

if __name__=='__main__':
	for f in __list_pyfiles():
		text = f.read()
		has_log = False
		debug_lines = []
		for i, line in enumerate(f.lines()):
			starts = ['self.__debug','self.__info','self._debug','self.__log']
			linex = line.strip()
			if any([linex.startswith(x) for x in starts]):
				has_log = True
				if not linex.endswith(')'):
					debug_lines.append([i, linex])
		if debug_lines:
			print f
			for lineno, text in debug_lines:
				print lineno, text
			print '-'*100

if __name__=='__main__':
	from inspect import getmembers, isfunction, isclass
	import activity as mod
	print [o[0] for o in getmembers(mod) if (isfunction(o[1] or isclass(o[1])) and not o[0].startswith('_'))]
##	import qshot.lib.helpers as h
##	print sorted([k for k,x in globals().items()
##	              if not k.startswith('_') and callable(x) and k not in ('Path','ProjectCache')])



# find debug statements w line breaks. Partly outdated, since we now use
#self.log.debug/self._log.debug, not self.__debug

if __name__=='__main__':
	for f in __list_pyfiles():
		text = f.read()
		has_log = False
		debug_lines = []
		for i, line in enumerate(f.lines()):
			starts = ['self.__debug','self.__info','self._debug','self.__log']
			linex = line.strip()
			if any([linex.startswith(x) for x in starts]):
				has_log = True
				if not linex.endswith(')'):
					debug_lines.append([i, linex])
		if debug_lines:
			print f
			for lineno, text in debug_lines:
				print lineno, text
			print '-'*100