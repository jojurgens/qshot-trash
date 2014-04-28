import time
import qshot.sql.model as m

from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.save').debug
__critical = register_logger('qshot.sql.save').critical

def save_task(ids, artist=-1, status=-1, comment=-1,
              comment_status=-1, meta_override=None):
	tm = time.time()
	message = ("save_task(%(ids)s, artist='%(artist)s', status='%(status)s', "
	           "comment='%(comment)s', comment_status='%(comment_status)s')") % locals()
	print message
	__critical(message)
	del(message)

	TASKS = m.Task.query().filter(m.Task.id.in_(ids)).all()

	updated = []
	for task in TASKS:
		if artist != -1 and artist != task.usernames:
			task.usernames = artist
			updated.append(task)
		if status != -1 and status != task.status:
			task.status = status
			updated.append(task)
		if comment != -1 and comment != task.comment:
			task.comment = comment
			updated.append(task)
		if comment_status != -1 and comment_status != task.comment_status:
			task.comment_status = comment_status
			updated.append(task)

	m.Task.session.commit() # RAISE DATABASE HERE

	message = 'Saved %i records in %s seconds\n' % (len(set(updated)), time.time()-tm)
	__critical(message)
	print message

	return list(set(updated))


def _save_task__get_shot_meta(colname, override):
	fuckshitcunt= {
            colname: {
                'author': override.get('user',
                                os.getenv('USERNAME', os.getenv('USER'))),
                'date':   override.get('date',
                                dt.datetime.now()),
            }}
	return fuckshitcunt