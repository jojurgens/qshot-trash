import time
import qshot
import qshot.core.exceptions as exc
from qshot.lib.helpers import str_safe
from qshot.sql.model import User, Software, SoftwareAssignment
import qshot.sql.helpers as sqh

if __name__=='__main__':
	if 'api2' in __file__:
		import qshot.api2.software as this
	else:
		import qshot.api.software as this # api2 ok
	#this.maintenance()
	#users = User.find(User.login.in_([
	#	'raymond.kreppene', 'didrik.sorensen', 'Kristian.karijord'
	#]))
	#for user in users:
	#	print(user)
	#	for sw in this.get_user_software(user.id):
	#		if sw['assigned']:
	#			print('\t' + sw['code'])

	this.assign_user_software(
		[
			{'user_id': 15, 'software_id':  2, 'active': True},
			{'user_id': 15, 'software_id':  3, 'active': True},
			{'user_id': 15, 'software_id': 19, 'active': True}
		],
		rest = True
	)

	import sys
	sys.exit(0)

from .rest import util as rest_util



def maintenance(retire_long_gone=True, disable_inactive_users=True):
	software_assignments_query = (
        SoftwareAssignment.query(include_retired=True)
        .join(Software)
        .join(User, SoftwareAssignment.user_id == User.id)
        .filter(
            SoftwareAssignment.retired == False,
        )
    )
	for sw in software_assignments_query:
		if sw.user.long_gone and retire_long_gone and sw.active:
			print('user long gone: ', sw.code)
			sw.active = False
			sw.retired = True
			sw.status = 'User long gone'

		if not sw.user.active and disable_inactive_users and sw.active:
			print('user inactive: ', sw.code)
			sw.status = 'User inactive'
			sw.active = False

	SoftwareAssignment.commit()


def get_user_software(user_id):
	software = Software.find()

	software_assignments_query = (
        SoftwareAssignment.query()
        .join(User, SoftwareAssignment.user_id == User.id)
        .filter(
            User.id == user_id,
            SoftwareAssignment.retired == False,
            SoftwareAssignment.active==True
        )
    )
	assignments = {
        swa.software_id: swa for swa in software_assignments_query.all()
    }

	result = []

	for sw in software:
		entry = {
            'id':       sw.id,
            'code':     sw.code,
            'name':     sw.name,
            'assigned': sw.id in assignments,
			'cost':     sw.cost_nok or 0
        }
		result.append(entry)
	return sorted(result, key=lambda x: x['code'])


def assign_user_software(entries, rest=False):
	"""
	example: ::
	  assign_user_software([
		  {'user_id': 15, 'software_id': 2, 'active': True},
		  {'user_id': 15, 'software_id': 19, 'active': False}
	  ])
	"""
	tm = time.time()
	sqh.replace_sessions()

	changes = {
		'changed':   [],
		'new':       [],
		'no_change': [],
		'ignored':   []
	}
	all_assignments = []

	for entry in entries:
		assignments = SoftwareAssignment.find(
			SoftwareAssignment.user_id==entry['user_id'],
			SoftwareAssignment.software_id==entry['software_id'],
			precommit=False
		)
		if len(assignments)>1:
			raise exc.UniqueNameError(
				'Found more than one record matching clause'
				' user_id={user_id}, software_id={software_id}'.format(**entry)
			)
		else:
			assignment = assignments[0] if assignments else None

		if assignment:
			if  assignment.active == entry['active']:
				changes['no_change'].append(entry)
			else:
				assignment.active = entry['active']
				changes['changed'].append(entry)
			all_assignments.append(assignment.serialize())
		elif entry['active']:
			user = User.find_one(User.id==entry['user_id'], precommit=False)
			software = Software.find_one(Software.id==entry['software_id'], precommit=False)
			assignment = SoftwareAssignment(
				code = software.code + ' ' + user.shortname,
				user = user,
				_username = user.name,
				software = software,
				_softwarename = software.code,
				active = entry['active']
			)
			assignment.add_to_session(commit=False)
			changes['new'].append(entry)
			all_assignments.append(assignment.serialize())
		else:
			# not really any point in creating entries when status is inactive anyway
			changes['ignored'].append(entry)

	if changes['changed'] or changes['new']:
		SoftwareAssignment.commit()

	result = {
		'changes': changes,
		'time': time.time()-tm,
		'data': all_assignments
		}
	#if rest:
	#	result['data'] = [assignment.serialize() for assignment in all_assignments]
	result = rest_util.prepare_results(result, extra_data={'time': time.time()-tm})

	return result


