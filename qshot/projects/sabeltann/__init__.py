from set_sails import showSetSailsWindow

##from __future__ import division, print_function
##import sys
##sys.path.insert(1, r'C:\qvisten_pipeline\qshot_testing\qshot-3')
##from qshot.sql.model import Asset
##assets = Asset.find(Asset.projectname=='sabeltann', joinedload=['shots'])
##
##asstime = {}
##for ass in assets:
##	if ass.shots:
##		length = sum([s.cut_duration for s in ass.shots]) / 24 / 60
##		asstime[(ass.type, ass.code)] = (len(ass.shots), length)
##print('-'*80)
##print('Type\tName\tSeqCount\tMinutes')
##for typ, code in sorted(asstime):
##	print('{type}\t{code}\t{count}\t{length:.01f}'
##	      .format(type=typ, code=code,
##	              count=asstime[typ, code][0],
##	              length=asstime[typ, code][1]))