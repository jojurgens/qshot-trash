
.. _my-reference-label:

Using SqlLite for testing
-------------------------

.. WARNING::
   If you dont't do the following correctly following, you may DESTROY Qshot!

When using Qshot's model or api, by default, you are interacting directly with
Qshot's production database. So any mistake you make while learning how to use
SqlALchemy and Qshot could potentially lead to a lot of data being overwritten!

The solution is to either have a local install of MySQL, and work with a mirror
of the Qshot database, or to simply use an in-memory SqLite database. SqLite
comes bundled with Python, so you can start testing the database functionality
straight away without having to install anything.

Whereas a local MySQL setup will let you interact with all the data that exists
in Qshot, every time you run a script while using SqLite, it starts with an empty
database. It only exists in memory, and disappears into the ether, never to be
seen again, the moment the script finishes.

To switch from MySQL to SqLite, simply include the following at the beginning
of your script - before you import any other Qshot modules: ::

  import _qshot_bootstrap
  _qshot_bootstrap.setup_test_environment()

To use a local version of the MySql database, hack the
``_qshot_bootstrap.DatabaseConfig`` class. Read the code, Luke.