##from __future__ import division
####from qshot.sql.model import Task
####import tripletex_import2 as trip
####tasks = Task.find(Task.link_type=='Sequence',
####                  Task.projectname=='elias',
####                  Task.step.in_(['layout','anim']),
####                  joinedload=['sequence'])
####for t in tasks:
####	bid_days = t.sequence.cut_duration / 24 / trip.SEC_PER_DAY[t.step]
####	if t.bid_days:
####		if round(bid_days,3) != round(t.bid_days,3):
####			print t.code, t.bid_days, '>', bid_days
####			#print 'UPDATE Task SET bid_days=%s WHERE id=%i;' % (bid_days, t.id)
####			t.bid_days = bid_days
####
####	else:
####		print t.code, t.bid_days, '>', bid_days
####		t.bid_days = bid_days
####
#####trip.set_seq_length()
####Task.commit()
####
##from qshot.api import find, db, TaskEntity
##
##tasks = find('Task', [['link_type','is','Sequence'],
##                      ['projectname','is','elias'],
##                      ['step','is',['layout','anim']]])
##
##['link_type is Sequence',
## 'projectname is elias',
## 'step is layout',
## 'step is_not fin']
##
##excel_rows = []
##keys = ('id','code','step','status','usernames','bid_days','days_adjust','worked','remaining')
##
##print '"' + '"\t"'.join(keys) + '"'
##
##from qshot.lib.prettytable import PrettyTable
##table = PrettyTable(keys)
##for t in tasks:
##	isinstance(t, TaskEntity)
##	row = []
##	for k in keys:
##		v = t[k]
##		if v is None:
##			v = ''
##		if isinstance(v, float):
##			v = '%s' % round(v, 2)
##			v = v.replace('.',',')
##		excel_rows.append(row)
##		row.append(v)
##	print '"' + '"\t"'.join(map(str, row)) + '"'
##	table.add_row(row)
##
##
##import qshot.apps.print_list.export_excel as excel
##excel.write_excel(keys, excel_rows)
##
###print table