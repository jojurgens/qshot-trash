from qshot.sql.helpers import execute_query

tgd = execute_query('SELECT * FROM TaskGroupDefault')
for tg in tgd:
	num = tg['category'].split(' ')[0]
	stmnt = ('UPDATE TaskGroupDefault SET category_number=%s WHERE id=%s'
			 % (num, tg['id']))
	execute_query(stmnt)


