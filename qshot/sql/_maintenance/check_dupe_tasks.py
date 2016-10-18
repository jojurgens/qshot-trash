# ------------------------------------------------------------------------------
import os,sys
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot.sql.helpers as sqh
import qshot.api.db as db
import qshot.sql.model as m

if __name__=='__main__':
	check_dupes = db.execute(("SELECT COUNT(CODE), CODE FROM  task "
	                           "WHERE projectname='knutsen' AND LINK_TYPE='Shot' "
	                           "AND shot_id IS NOT NULL "
	                           "GROUP BY CODE"))
	dupes = []
	for c in check_dupes:
		if c['COUNT(CODE)'] > 1:
			dupes.append(str(c['CODE']))
	shots = m.Task.find(m.Task.projectname=='elias', m.Task.code.in_(dupes))
	if dupes:
		print '-'*50
		print 'DUPLICATE TASKS:'
		print '\n'.join(dupes)
		#raise Exception('Found duplicate tasks')

##		from qshot.lib.gmail import GMail, Message
##		gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
##		message = Message(to = 'jo@qvisten.no,jojurgens@gmail.com',
##			              subject = 'QSHOT ERROR: Duplicate Tasks',
##			              text = ('This is an auto generated massage from your friend Python.\n\n'
##		                          'There are duplicate tasks in the database. Please do something!\n\n'+\
##		                          '\n'.join(dupes)),
##			              sender = 'Qshot <qshotmail@gmail.com>')
##		gmail.send(message)
