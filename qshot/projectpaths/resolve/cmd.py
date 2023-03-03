"""Resolve paths to Qshot entities on the commandline. Just a demo"""

import sys

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot.projectpaths import resolve

def main(what, path):
	import pprint
	if what.lower()=='project':
		result = resolve.resolve_project(path, entity=True).extract()
		[result.pop(k, '') for k in ('_thumbnail', '_thumbnail2')] # ok
		pprint.pprint(result)
	elif what.lower()=='split_projectdir':
		result = resolve.split_projectdir(path)
		print(result)
	elif what=='version':
		result = resolve.resolve_version(path).extract()
		[result.pop(k, '') for k in ('_thumbnail', '_thumbnail2')] # ok
		result['project'] = qshot._entity_hash(result['project'])
		pprint.pprint(result)
	else:
		raise NotImplemented(what)
