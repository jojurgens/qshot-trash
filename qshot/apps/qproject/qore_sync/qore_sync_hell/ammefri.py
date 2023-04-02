#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot.sql.model import Project, TaskGroup, Task, TaskWork

project = Project('ferie_fravaer', name=u'Ferie, fravær, ammefri, etc', project_type='1 Qvisten', status='Active')
project.add_to_session()

SKIP = [
	'1 Egen sykdom (egenmelding) (hele dager)',
	'2 Egen sykdom (sykemelding)',
	'3 Sykt barn',
	'4 Ferie (Permanent employees only)',
	'5 Ferie (Freelancers)',
	'6 Godkjent avspasering (hele dager)',
	'7 Godkjent permisjon (uten lønn)',
	'8 Godkjent permisjon m/lønn',
	'9 Ammefri'
	'10 Ikke godkjent fravær (trekk i lønn)',
	'11 Off Work (freelancer)',
 ]

groups = [
	TaskGroup(code='sykdom_egenmelding',    fm=1,  category='Ferie, syk, etc', label='1 Egen sykdom (egenmelding) (hele dager)', project=project),
	TaskGroup(code='sykdom_sykenmelding',   fm=2,  category='Ferie, syk, etc', label='2 Egen sykdom (sykemelding)',              project=project),
	TaskGroup(code='sykt_barn',             fm=3,  category='Ferie, syk, etc', label='3 Sykt barn',                              project=project),
	TaskGroup(code='ferie_employees',       fm=4,  category='Ferie, syk, etc', label='4 Ferie (Permanent employees only)',       project=project),
	TaskGroup(code='ferie_freelancers',     fm=5,  category='Ferie, syk, etc', label='5 Ferie (Freelancers)',                    project=project),
	TaskGroup(code='avspasering',           fm=6,  category='Ferie, syk, etc', label='6 Godkjent avspasering (hele dager)',      project=project),
	TaskGroup(code='permisjon_u_loenn',     fm=7,  category='Ferie, syk, etc', label='7 Godkjent permisjon (uten lønn)',         project=project),
	TaskGroup(code='permisjon_m_loenn',     fm=8,  category='Ferie, syk, etc', label='8 Godkjent permisjon m/lønn',              project=project),
	TaskGroup(code='ammefri',               fm=9,  category='Ferie, syk, etc', label='9 Ammefri',                                project=project),
	TaskGroup(code='ikke_godkjent_fravaer', fm=10, category='Ferie, syk, etc', label='10 Ikke godkjent fravær (trekk i lønn)',   project=project),
	TaskGroup(code='off_work_freelancer',   fm=11, category='Ferie, syk, etc', label='11 Off Work (freelancer)',                 project=project),
]

project.commit()