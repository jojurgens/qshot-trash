from __future__ import absolute_import
from qshot.qsix import reload

def submit_to_qore(page, args):
	from qshot.apps.qclock_old.qclock_gui import submit_to_core
	slected = page.selectedEntities()[0]
	def callback():
		if hasattr(page.app18.window, 'showPopupThing'):
			page.showAppMessage('popup', '', 'Synced hours to Qore')
		else:
			page.showAppMessage('info', 'SyncaDoodleDey', 'Synced hours to Qore')

	submit_to_core(page.widget, slected['user_id'],
				   slected['date'], None, callback,
				   ('Do you want to submit the following entries for user %s on %s'
					% (slected['username'], slected['date'].strftime('%B %d'))))


def create_taskwork_entry(user, entity, step, date):
	import qshot.api.taskwork
	reload(qshot.api.taskwork)
	args = {
		'user': user['id'],
		'entity': {
			'entity_type': entity['entity_type'],
			'id': entity['id']},
		'step': step,
		'date': date
	}
	##LOG.debug("qshot.api.taskwork.create_taskwork(user={user},"
	##	  " entity={entity}, step='{step}')".format(**args), LOG)
	work, new = api.taskwork.find_or_create(return_type='entdict',
											debug={'return_new': True}, **args)
	##if new:
	##	_log2('Created new entry', LOG)
	##else:
	##	_log2('Entry already exists', LOG)
	return work, new
