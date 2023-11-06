import qshot
import qshot.core.exceptions as exc
from qshot.lib.helpers import str_safe
from qshot.sql.model import User, Software, SoftwareAssignment

if __name__=='__main__':
	if 'api2' in __file__:
		import qshot.api2.computer as this
	else:
		import qshot.api.computer as this
	this._maintenance()
	#users = User.find(User.login.in_([
	#	'raymond.kreppene', 'didrik.sorensen', 'Kristian.karijord'
	#]))
	#for user in users:
	#	print(user)
	#	for sw in this.get_user_software(user.id):
	#		if sw['assigned']:
	#			print('\t' + sw['code'])

	this.assign_user_software(19, 15, False, True)
	import sys
	sys.exit(0)

from .rest import util as rest_util



def _maintenance():
	from qshot.sql.model import Computer
	pooters = Computer.find(joined_load=['user'])
	for poot in pooters:
		print(poot, poot.user, poot.last_login)


def get_computers(user_id):
	from qshot.sql.model import Computer
	pooters = Computer.find(joined_load=['user'])
	result = []
	for poot in pooters:
		#print(poot, poot.user, poot.last_login)
		entry = {k: poot[k] for k in [
			'code', 'id', 'category', 'gpu', 'ram', 'last_login', 'last_login_registered',
			'location', 'manufacturer', 'monthly_price', 'processor_type'
		]}
		entry['user'] = qshot._entity_hash(poot.user)

	assignments = {
        swa.software_id: swa for swa in software_assignments_query.all()
    }

	result = []

	for sw in software:
		entry = {
            'id':       sw.id,
            'code':     sw.code,
            'assigned': sw.id in assignments,
			'cost':     sw.cost_nok or 0
        }
		result.append(entry)
	return sorted(result, key=lambda x: x['code'])


def assign_user_software(user_id, software_ids, active, rest=False):
	if isinstance(software_ids, (int, tuple)):
		software_ids = [software_ids]
	softwares = Software.find(Software.id.in_(software_ids))
	user = User.find_one(User.id==user_id)

	assignments = []
	for software in softwares:
		assignment = SoftwareAssignment.find(
			SoftwareAssignment.user_id==user.id,
			SoftwareAssignment.software_id==software.id,
			include_retired = True
		)
		if len(assignment)>1:
			raise exc.UniqueNameError('Found more than one record matching clause')
		else:
			assignment = assignment[0] if assignment else None

		if assignment:
			if assignment.retired:
				print('Unretired existing entry')
				assignment.retired = False
			assignment.active = active
			assignment.commit()
		else:
			assignment = SoftwareAssignment(
				code = software.code + ' ' + user.shortname,
				user = user,
				_username = user.name,
				software = software,
				_softwarename = software.code,
				active = active
			)
			assignment.add_to_session(commit=True)
			print(u'Created %s' % assignment)
		assignments.append(assignment)
	return assignments
