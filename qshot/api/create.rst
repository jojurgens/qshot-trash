qshot.api.create()
***********************

Create and return a new record of the specified entity type. This function handles all entity types
supported by Qshot and runs various vvalidator on the provided data. ::

   >>> from qshot import api
   >>> project = api.find('Project', code='big_buck_bunny')
   >>> project
   <ProjectEntity big_buck_bunny (98)>
   >>> asset = api.create('Asset', code='buck', type='prop', project=project)
   >>> asset
   <AssetEntity buck (3981)>

The `create` function accepts a variable number of keyword arguments, where the argument names 
correspond to columns on the entity. You can use ``api.schema()`` to get a list of all available columns: ::

   >>> api.schema('Project', names_only=True)
   ['_thumbnail', 'agency', 'assetfiles', 'assets', 'brand', 'campaign', 'code', 'columnschemas', 'created_at' ...]

Next, create an asset that is linked to the project we just created: ::

   >>> asset = qshot.api.create(
   ...    'Asset', code='myAsset', project=project, description='Such a nice asset'
   ... )
   >>> asset
   <AssetEntity myAsset (8762)>
   >>> asset.project
   <ProjectEntity mymovie (1761)>

The ``create`` function does a lot of error checking on the provided data, and raises various exceptions if validation fails.

   >>> project = api.create('Project', code='MyMovie',)
   Traceback (most recent call last):
   ...
   qshot.api.validators.ValidationError: department; project_type

In the example above, Qshot refused to create a new project because the required columns
*department* and *project_type* were missing. Try again with the required columns: ::

   >>> qshot.api.create('Project', code='MyMovie', department=1, project_type='Feature')
   <ProjectEntity mymovie (1761)>

Much better. Note that the *department* argument currently has to be an integer. This will be fixed in a future version



The default behavior of `create` is to return the newly created entity as an instance of the corresponding
``qshot.api.Entity`` type. We can also specify return type as *record*, in which case we get an SqlAlchemy instance: ::

    >>> qshot.api.create(
	...    'Asset', code='MyAsset', project=project, description='Such a nice asset',
	...    return_type='record'
	... )
	<qshot.sql.model.Asset object at 0x7f8a1c0b2a90>

.. warning::
  While it's perfectly possible to create entities using SqlAlchemy directly, this is not reccomended, as you will
  bypass all validators and a lot more secret sauce. Further handling of records using SqlAlchemy, like linking stuff
  together, is fine - as long as you know what you're doing!

:
Finally, we can specify *dict*  as return type, in which case we get - you know - a dict: ::

   >>> qshot.api.create('Asset',  ... return_type='dict')
   {'code': 'MyAsset', 'description': 'Such a nice asset', 'id': 1763, 'project_id': 1761 ...}

Creating entities through QApi is kind'a supported, but not fully implemented yet.
Use https://api.qvisten.no/qapi-livedev/v1/qshot/create with a POST body that looks something like this: ::

	{
	  "entity_type": "Asset",
	  "code": "MyAsset",
	  "project": 1761,
	  "description": "Such a nice asset"
	}

Validation
.............

.. _validators_module:

Validators Module
-----------------

In addition to the core entity creation functionality, `qshot.api.create` extensively utilizes the `validators` module to ensure data integrity and compliance with the system's rules and constraints.

The `validators` module performs several key functions:

- **Entity Validation**: Before creating or updating an entity, `validate_entity` is called to perform a series of checks. This includes verifying the presence of required fields, ensuring the uniqueness of certain attributes (like `code`), and validating the data types of provided values.

- **MegaValidator Class**: Central to the module, `MegaValidator` orchestrates various validation checks. It examines the provided data against predefined rules and constraints specific to each entity type. Any validation errors are accumulated and can be raised as a single `ValidationError`.

- **Custom Exceptions**: Custom exceptions, such as `RequiredValueMissing` and `ValidationError`, are defined to handle specific error scenarios. These exceptions provide clear and actionable feedback to the API users when data does not meet the system's requirements.

- **Code Validation**: `validate_code` ensures that the entity code adheres to the format rules defined for each entity type. For example, an asset might require a unique code within its project, while a project code must be in a specific character set.

- **Required Columns**: The module checks for the presence of required columns (`required_columns`) for each entity type, as defined in the `REQUIRED_COLUMNS` dictionary. Missing required fields are reported as errors.

- **Schema Compliance**: Validators also check if the provided data conforms to the database schema (`validate_columns_exist`). This includes checking for unknown columns and validating if the provided data types align with the schema definitions.

.. note::
   While `qshot.api.create` handles most of the validation logic internally, developers can also use the `validators` module directly for custom validation scenarios or for pre-validating data before calling the `create` function.

.. caution::
   Bypassing the `validators` module by directly manipulating entities using SQLAlchemy might lead to data inconsistencies or violations of the system's business logic. It is strongly recommended to use the provided API functions that automatically handle these validations.

Example of Using Validators:
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Here's an example of how validators work in practice:

.. code-block:: python

   from qshot.api import create
   from qshot.api.validators import validate_entity, ValidationError

   try:
       # Attempting to create a project without required columns
       project_data = {'code': 'NewProject', 'status': 'Active'}
       validate_entity('Project', project_data)
       project = create('Project', **project_data)
   except ValidationError as e:
       print(f"Validation Error: {e}")

In this example, attempting to create a project without specifying all required columns would result in a `ValidationError`, which can be caught and handled appropriately.

By integrating these validators, QShot ensures that all data conforms to the system's requirements, enhancing data integrity and reliability.

.. list-table:: QShot Validators
   :widths: 1 65 25
   :header-rows: 1

   * - Validator Name/Function
     - Checks
     - Exception Raised
   * - **unique_code** (``assert_unique_entity_code``)
     - Ensures the uniqueness of an entity's code, particularly within the scope of a project.
     - ``UniqueNameError``
   * - **validate_code** (``validate_code``)
     - Checks if the entity code adheres to format rules specific to each entity type.
     - ``ValidationError``
   * - **validate_code**  ``validate_asset_code``
     - Additional validation specific to asset codes, including checks for spaces, underscores, starting digits, and illegal characters.
     - No specific exception (logs warnings and errors)
   * - **columns_exist** (``validate_columns_exist``)
     - Verifies if the provided columns exist in the database schema.
     - ``SchemaError``
   * - **required_columns** (``validate_required_columns``)
     - Ensures that all required columns for an entity type are present in the data.
     - ``RequiredValueMissing``
   * - ``validate_types``
     - Validates if the provided values match the expected data types in the database schema. *NOT SUPPORTED YET!*
     - No specific exception (raises general errors)


The ``MegaValidator`` class is used internally to run all validators and handle whether
errors should be raised or returned.  Use the individual validators directly for more
fine grained control. 

To avoid running certain validators, pass list of validator names
through the `skip_validators` argument to ``create``. This part isnt
completely done yet, so expect bugs. But it works something like this: ::

	# Fails because code contains illegal characters:
	qshot.api.create('Asset', code='ÆØÅ', ... skip_validators=['validate_code'])
	
	# Accepted:
	qshot.api.create('Asset', code='ÆØÅ', ... skip_validators=['validate_code'])

	# Fails due to missing project argument
	qshot.api.create('Asset', code='ÆØÅ', ...  force=True)

	# This can only be bypassed by passing argument `force`, in which case all validators are ignored.
	qshot.api.create('Asset', code='ÆØÅ', ...  force=True)

	# Fails due to column that isn't part of the entity's schema:
	create('Asset', code='foo', project=123, dreskiption='Nice!')``

	# Accepted:
	create('Asset', code='foo', project=123, skip_validators=['columns_exist'])


.. list-table:: Project Validators in QShot
   :widths: 25 35 25 15
   :header-rows: 1

   * - Validator Method
     - Checks Performed
     - Conditions for Enforcement
     - Always Enforced
   * - ``validate_code``
     - Checks if the project code is present, lowercase, unique, doesn't start with a number, and contains only legal characters.
     - When `validate_code` is True in `validate` method.
     - No
   * - ``validate_name``
     - Ensures the project name is present. It allows a broader range of characters than the code.
     - When `validate_name` is True in `validate` method.
     - No
   * - ``validate_department``
     - Checks if the department value is provided.
     - Always
     - Yes
   * - ``validate_year``
     - Validates the year format to be a four-digit number starting with 19 or 20.
     - Always
     - Yes
   * - ``validate_brand``
     - Ensures a brand value is provided, except for feature or short films.
     - Based on project type and server folder presence.
     - No
   * - ``validate_fps``
     - Checks if the frames per second (fps) value is provided for relevant project types or techniques.
     - For specific project types or techniques.
     - No
   * - ``validate_resolution``
     - Similar to `validate_fps`, but checks for resolution.
     - For specific project types or techniques.
     - No
   * - ``validate_others``
     - Validates the presence of project type and status; adds warnings for missing TB id and minor problems.
     - Always for project type and status; others based on project specifics.
     - Partially
   * - ``check_similar_names``
     - Returns a list of existing projects with similar names or codes.
     - On demand, typically for checking against existing projects.
     - No
