# We've gotten quite a lot of duplicate columns in som association tables.
# This causes problems when deleting things, as sqlalchemy.orm.dependency.ManyToManyDP._run_crud()
# barfs when more than one row matches values each side's primary key

# eg DELETE FROM "x_Note_Task" WHERE "x_Note_Task"."Note_id" = :Note_id AND "x_Note_Task"."Task_id" = :Task_id
# fails when theres more  than one maytching row in association table
from __future__ import print_function

from qshot3.api import execute, find
if __name__=='__main__':
	rows = execute("""
		SELECT
		    `Note_id`, COUNT(Note_id),
		    `Task_id`, COUNT(Task_id)
		FROM
		    `x_note_task`
		GROUP BY  Note_id, Task_id
		HAVING (COUNT(Note_id) > 1) AND  (COUNT(Task_id) > 1)""")

	megaquery = []#['SELECT * FROM x_note_task WHERE']
	megakill = []
	for row in rows:
		megaquery.append('Note_id={Note_id} AND Task_id={Task_id}'.format(**row))
		megakill.append('DELETE FROM x_note_task WHERE Note_id={Note_id} AND Task_id={Task_id} LIMIT 1;'.format(**row))
	megaquery = 'SELECT * FROM x_note_task WHERE ' + ('\nOR '.join(megaquery))
	megakill = sorted(set(megakill))
	print('\n'.join(megakill))
	megaquery