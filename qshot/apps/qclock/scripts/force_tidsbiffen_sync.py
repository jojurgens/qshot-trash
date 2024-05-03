import os
import pprint
from qshot import request
from qshot.sql.model import TidsBiffen, TaskWork


def force_sync(date, force=False):
	poof = request('qsync/tidsbanken/compare-qclock', date=date)
	if not poof['incorrect_records']:
		print("No differences found on " + date)
		return

	failwhales = poof['incorrect_records'][date]

	# erite fails to file
	failwhalefile = r'C:\qvisten_pipeline\qshot_dump\tidsbiff_sync_errors_%s.txt' % date
	if os.path.exists(failwhalefile):
		if not force:
			print(f"Skip {date}")
			return
	else:
		with open(failwhalefile, 'w') as f:
			f.write(pprint.pformat(failwhales))

	# Failwhales looks look this:
	# key is made up of values from user's SqlAlchemy record -  '{user.id.}: {user.name} [TB {user.tb}]'

	for user_key, user_data in failwhales.items():
		user_id = int(user_key.split(':')[0])
		user_name = user_key.split(':')[1].split('[')[0].strip()
		# The Tidsbiffen record must be connected to a Taskwork in order for sync to work,
		#so just connect it to any taskwork on the user/date in question
		taskworks = TaskWork.find(TaskWork.date==date, TaskWork.user_id==user_id)
		if not taskworks:
			print(f"No TaskWork found for {user_name} on date {date}")
			continue

		tb = TidsBiffen(
			code = f'Force sync on {user_name}/{date}',
			column = 'FORCE SYNC',
			value = "Qshot: {total_hours_qclock}, TisseTanten: {total_hours_tidsbanken}".format(**user_data),
			taskwork_id = taskworks[0].id,
			user_id = user_id,
		)
		tb.add_to_session(commit=True)
		print(f'Added {tb.code}/{tb.id}')

if __name__ == '__main__':
	# Do all of April
	for i in range(1, 31):
		force_sync('2024-04-%02d' % i, force=1)
