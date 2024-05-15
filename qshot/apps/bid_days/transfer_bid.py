from __future__ import division
import os, sys, datetime as dt

# --------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(os.path.abspath(__file__))
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	sys.path.insert(1, os.path.dirname(x))

import qshot
import qshot.constants
from qshot import api
from qshot.sql.model import Sequence, Shot
from qshot.sql.model import Project, Sequence, Shot, Task
if qshot._PY3:
	import qshot.apps.bid_days.apply_bid as apply_bid


def transfer_bid_days(step:str, seq1:int, seq2:int, days:float):
	"""
	Transfers bid days from one sequence to another by adjusting the `sec_per_day`
	value on all shots and then updating the corresponding sequence and shot tasks.
	The total bid days of the first sequence is decreased by given `value`, and the
	total bid days of the second sequence is increased by the same amount.
	"""
	seq1_db = api.resolve_one('Sequence', seq1, joined_load=['shots']) # type: Sequence
	seq2_db = api.resolve_one('Sequence', seq2, joined_load=['shots']) # type: Sequence
	seq1_data = seq1_db.extract()
	seq2_data = seq2_db.extract()
	seq1_task = api.find('Task', sequence_id=seq1, step=step) # type: api.TaskList[api.TaskEntity]
	seq2_task = api.find('Task', sequence_id=seq2, step=step) # type: api.TaskList[api.TaskEntity]

	if not seq1_task or not seq2_task:
		print("\nERROR: Could not find task for specified step in one or both sequences. Aborting...")
		return False
	print(seq1_db, seq1_task[0]) # handle multiple tasks per step here in the future, when we support that
	print(seq2_db, seq2_task[0])

	seq1_bid = seq1_task[0].bid_days # type: float
	seq2_bid = seq2_task[0].bid_days # type: float
	if seq1_bid - days < 0:
		print(
			f"{seq1_db['code']} only has {seq1_bid} {step} bid days."
			f" Cannot transfer {days} days from it."
		)
		return False

	backup = {
		'step': step,
		'transfer_days': days,
		'seq1': {
			'id': seq1_db.id,
			'sec_per_day': {s.id: s.sec_per_day for s in seq1_db.shots},
			'sec_per_day_layout': {s.id: s.sec_per_day_layout for s in seq1_db.shots},
			'seq_task_id': seq1_task[0].id,
			'bid_days': seq1_task[0].bid_days
		},
		'seq2': {
			'id': seq2_db.id,
			'sec_per_day': {s.id: s.sec_per_day for s in seq2_db.shots},
			'sec_per_day_layout': {s.id: s.sec_per_day_layout for s in seq2_db.shots},
			 'seq_task_id': seq2_task[0].id,
			'bid_days': seq2_task[0].bid_days
		}
	}
	from qshot.sql.model import Stuff
	backup_record = Stuff(
		code = (
			f"transfer_bid_{seq1_db['project']['code']}"
			f"_{seq1_db['code']}_{seq2_db['code']}_{step}_%s"
			% dt.datetime.now().strftime('%Y-%m-%d_%H:%M:%S')
		)
	)
	backup_record.set_data(backup)
	backup_record.add_to_session()
	backup_record.commit()

	qshot.sql.helpers.recycle_session() # just to be on the safe side
	print(
		f"Changing bid on first sequence ({seq1_data['code']})"
		f" from {seq1_bid} to {seq1_bid - days}"
	)
	apply_bid.set_sec_per_day(seq1_data['id'], step, seq1_bid - days, apply=True, verbosity=1)

	print(
		f"Changing bid on first sequence ({seq2_data['code']})"
		f" from {seq1_bid} to {seq2_bid - days}"
	)
	apply_bid.set_sec_per_day(seq2_data['id'], step, seq2_bid + days, apply=True, verbosity=1)

	print(f"Transfered {days} days from {seq1_data['code']} to {seq2_data['code']}")
	print('Please reload in Qshot and check that everything is correct.')
	print('Press 1, then Enter to restore the previous values, or just close this window.')
	if input(''):
		revert(backup)
	return True


def revert(backup_data: dict):
	for seqdata in (backup_data['seq1'], backup_data['seq2']):
		seq_task = Task.find_one(Task.id==seqdata['seq_task_id'])
		print(
			f"Restore `bid_days` on seq task {seq_task.code}/{seq_task.id}"
			f" from {seq_task.bid_days} to {seqdata['bid_days']}"
		)
		seq_task.bid_days = seqdata['bid_days']
		seq_shots = {
			s.id: s
			for s in Shot.find(Shot.sequence_id==seqdata['id'], joined_load=['tasks'])
		}

		column = 'sec_per_day' if backup_data['step']=='anim' else 'sec_per_day_layout'
		for shot_id, sec_per_day in seqdata[column].items():
			shot = seq_shots.get(shot_id)
			if shot:
				changed_shot = False
				current_value = shot[column]
				if current_value != sec_per_day:
					print(
						f"\n  Restore `{column}` on {shot.code}/{shot.id}"
						f" from {shot[column]} to {sec_per_day}",
						end='',
					)
					setattr(shot, column, sec_per_day)
					changed_shot = transfer_bid_days
				for t in shot.tasks:
					if t.step == backup_data['step']:
						#current_value = t[column]
						if t.bid_days != seqdata['bid_days']:
							and_or_restore = ", and " if changed_shot else "\n  Restore "
							print(
								f"{and_or_restore}"
								f"`bid_days` on shot task {t.code}/{t.id}"
								f" from {t.bid_days} to {seqdata['bid_days']}",
								end='',
							)
							t.bid_days = seqdata['bid_days']
	Shot.commit()

if __name__=='__main__':
	# -step layout -seq1 5076 -seq2  5077 -value 0.3 -testdb
##	qapp = qt.QApplication([])
##	widget = TransferBidDialog(None, 1476)
##	widget.show()
##	qapp.exec_()

	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-step', type=str, required=True)
	parser.add_argument('-seq1', type=int, required=True)
	parser.add_argument('-seq2', type=int, required=True)
	parser.add_argument('-value', type=float, required=True)
	parser.add_argument('-testdb', action='store_true')
	parser.add_argument('-api2', action='store_true')
	parser.add_argument('-keep_open', action='store_true')

	if 'dev' in __file__.lower():
		print('WINGDB_ACTIVE', os.getenv('WINGDB_ACTIVE'))
		qshot.wing()

	args = parser.parse_known_args()[0]
	result = transfer_bid_days(args.step, args.seq1, args.seq2, args.value)

	if args.keep_open:
		if result is False:
			input('')
		else:
			input('\nDone. Please reload the sequence list in Qshot\nYou can close this window now\n')
