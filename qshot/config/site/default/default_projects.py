import os
import qshot

# fixme: Can't actually know what id big_buck_bunny will have at other studios
#        Perhaps enforce it as id 1


default_projects = {
    'NO_PROJECT': qshot.sdict(**{'code': 'NO_PROJECT',
                                 'id': -1,
                                 'technique': 'NO_PROJECT',
                                 'config': {},
                                 'hello238': 'qshot.config.default_projects'}),

    'big_buck_bunny': {
        'code': 'big_buck_bunny',
        'id': 98,
        'name': 'Big Buck Bunny',
        'technique': '3d',
        'project_type': 'Commercial',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},
}

for x in default_projects.values():
	x['ID'] = {'code':x['code'],'id':x['id']}
default_projects['default'] = default_projects['big_buck_bunny']

if os.getenv('QSHOT_SQLITE'):
	default_projects['default'] = default_projects['big_buck_bunny']