import qshot.api._base
import qshot.api.asset
import qshot.api.note

MYSQL = False
qshot.api._base._run_tests(MYSQL)
qshot.api.asset._run_tests(MYSQL)
qshot.api.note._run_tests(MYSQL)