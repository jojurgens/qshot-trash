#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function
import os,sys
from qshot.qsix import raw_input
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot.api as api

if __name__=='__main__':
	shots = api._fnd('Shot',
	                  projectname='solan3',
##		              dialogue==''None,
		              linked = {
		                  'Task': {'conditions': [
		                      {'conditions': [
		                          ['status', 'is', ['ip','rev','apr','fin']],
		                          ['step', 'is', 'xsheet'],
		                          ['projectname', 'is', u'solan3'],
		                          ['link_type', 'is', 'Shot']],
		                       'operator': 'and'}],
		                    'operator': 'all'}})
	import qshot.programs.dragon.paths as takepaths
	import qshot.programs.dragon.xml_read as xml_read

	for s in shots.records:
		paths = takepaths.get_paths(**s.extract())
		xsheet = paths['xsheet']
		xml = xml_read.read(xsheet)
		if not xml:
			continue

		norwegian = []
		english = []
		frames = []
		for f in sorted(xml['notes']['norwegian'].keys()):
			f = int(f)
			if f not in frames:
				norwegian.append(xml['notes']['norwegian'][f])
			frames.append(f)
		frames = []
		for f in sorted(xml['notes']['english'].keys()):
			f = int(f)
			if f not in frames:
				english.append(xml['notes']['english'][f])
			frames.append(f)
		#print '\n',s
		#print xml['notes']['norwegian']
		norwegian =  (' '.join(norwegian)).replace('  ',' ')
		english   =  (' '.join(english)).replace('  ',' ')
		#print '   ',' '.join(norwegian)
		#print '   ',' '.join(english)

		if s.dialogue != norwegian:
			s.dialogue = norwegian
			print('Update %s Norwegian' % s.code)
		if s.dialogue_english != english:
			s.dialogue_english = english
			print('Update %s English' % s.code)
		if s.dialogue == norwegian and s.dialogue_english == english:
			print('Same:', s.code)
	s.commit()
	raw_input('Done')
