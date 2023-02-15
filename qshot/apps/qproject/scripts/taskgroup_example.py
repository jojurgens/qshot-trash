import os
from qshot.sql.model import TaskGroup

# We only use the test database (qshot4_dev) for the time being:
os.environ['QSHOT_TEST_DB'] = '1'

MAPPING = [
	['id',            'tb'],
	['AvsnittNavn',   'code'],
	['StartDato',     'start_date'],
	['FerdigDato',    'end_date'], # what's the difference between AvsluttetDato and FerdigDato?
	['Avsluttet',     'ended'], # what's the difference between Avsluttet and Ferdig?
	['Sortering',     'order'],
	['OpprettetDato', 'created_at'],
	#['???',            'nfi'], # Dont know which column to use from ProsjektLinje
	['SistEndretDato', 'created_at'],
	#['Opprettetav', 'updated_by']   need to resolve tb user to qs user. Deal with that later
	#['SistEndretAv', 'updated_at']  need to resolve tb user to qs user. Deal with that later
]

# Abbreviated ProsjektLinje record from TidsBankem.
# There's probably many more columns that we need to sync
TB_PROSJEKTLINJE = {
        "id": 70,
        "AvsnittNavn": "462033 - CHAR MODEL",
        "StartDato": "2023-02-09T00:00:00",
        "FerdigDato": "2023-02-09T00:00:00",
        "Avsluttet": False,
        "AvsluttetDato": "2023-02-09T00:00:00",
        "Sortering": 70,
        "Ferdig": False,
        "Startet": False,
        "Opprettetav": 100,
        "OpprettetDato": "2023-02-09T20:47:09",
        "SistEndretAv": 100,
        "SistEndretDato": "2023-02-09T20:47:09",
    }

taskgroups = TaskGroup.find(TaskGroup.tb==TB_PROSJEKTLINJE['id'])
if taskgroups:
	tgroup = taskgroups[0]
else:
	# Code must be passed when creatig recordk, but can be changed later
	tgroup = TaskGroup(code = TB_PROSJEKTLINJE['AvsnittNavn'])
	# All new SqlAlchemy records must be added to the database session,
	# or they won't be saved
	tgroup.add_to_session()

for tb_column, qs_column in MAPPING:
	tgroup[qs_column] = TB_PROSJEKTLINJE[tb_column]

# Save to database. Note that this saves ALL changes to any record in the
# current session, not just whichever record you call commit from
tgroup.commit()