# Bid Management

## Table of Contents
- [Bid Management Module Documentation](#bid-management-module-documentation)
  - [Introduction](#introduction)
    - [What Are Bid Days?](#what-are-bid-days)
    - [Calculating Bid Days](#calculating-bid-days)
  - [Developer Documentation](#developer-documentation)
    - [API Usage Guide](#api-usage-guide)
      - [Example: Updating Bid Days for a Sequence](#example-updating-bid-days-for-a-sequence)
      - [Example: Transferring Bid Days Between Sequences](#example-transferring-bid-days-between-sequences)
    - [Detailed Function Reference](#detailed-function-reference)
      - [`set_sec_per_day`](#set_sec_per_day)
      - [`update_bid_days`](#update_bid_days)
      - [`transfer_bid_days`](#transfer_bid_days)
      - [`copy_seq_to_shot`](#copy_seq_to_shot)
      - [`set_sequence_length`](#set_sequence_length)

### What Are Bid Days?

**Bid days** represent the estimated amount of time, measured in workdays, required to complete a specific task or a sequence of tasks in animation production. They serve as a unit for planning and allocating resources, helping to ensure that the project stays on schedule and within budget.

### Calculating Bid Days

The calculation of bid days involves two primary factors:

1. **Shot Duration**: The length of a shot, usually measured in frames or seconds.
2. **Seconds per Day (`sec_per_day`)**: An estimate of how many seconds of animation can be completed by an artist in one working day for a specific task (e.g., layout, animation).

**Bid Days Calculation**:

- **For a Single Shot**:
  - Determine the shot's duration in seconds.
  - Divide the duration by the `sec_per_day` value.
  - The result is the number of bid days required for that shot.

- **For a Sequence**:
  - Calculate the bid days for each shot in the sequence.
  - Sum the bid days of all shots to get the total bid days for the sequence.

**Example**:

**Calculations**:

1. Convert frames to seconds:
   - Shot A: 50 ÷ 25 = 2 seconds
   - Shot B: 150 ÷ 25 = 6 seconds
   - Shot C: 200 ÷ 25 = 8 seconds
2. Calculate bid days for each shot:
   - Shot A: 2 ÷ 8 = 0.25 bid days
   - Shot B: 6 ÷ 8 = 0.75 bid days
   - Shot C: 8 ÷ 8 = 1.0 bid days
3. Total bid days for the sequence:
   - 0.25 + 0.75 + 1.0 = 2.0 bid days

---



## API Usage Guide

#### Example: Updating Bid Days for a Sequence

```python
from qshot.apps.bid_days import update_bid_days

# Define project and sequence identifiers
project_id = 1234
sequence_list = ['SequenceA', 'SequenceB']

# Update bid days for the 'animation' step
update_bid_days(
    project=project_id,
    step='anim',
    sequences=sequence_list,
    update_sequence_length=True,
    echo=True,
    commit=True
)
```

#### Example: Transferring Bid Days Between Sequences

```python
from qshot.apps.bid_days import transfer_bid_days

# Transfer 1.5 bid days from SequenceA to SequenceB in the 'layout' step
transfer_bid_days(
    step='layout',
    seq1='SequenceA',
    seq2='SequenceB',
    bid_days_to_transfer=1.5
)
```

---- [Bid Management Module Documentation](#bid-management-module-documentation)
  - [Table of Contents](#table-of-contents)
  - [Introduction](#introduction)
    - [What Are Bid Days?](#what-are-bid-days)
    - [Calculating Bid Days](#calculating-bid-days)
  - [Developer Documentation](#developer-documentation)
    - [API Usage Guide](#api-usage-guide)
      - [Example: Updating Bid Days for a Sequence](#example-updating-bid-days-for-a-sequence)
      - [Example: Transferring Bid Days Between Sequences](#example-transferring-bid-days-between-sequences)
    - [Detailed Function Reference](#detailed-function-reference)
      - [`set_sec_per_day`](#set_sec_per_day)
      - [`update_bid_days`](#update_bid_days)
      - [`transfer_bid_days`](#transfer_bid_days)
      - [`copy_seq_to_shot`](#copy_seq_to_shot)
      - [`set_sequence_length`](#set_sequence_length)
  - [Conclusion](#conclusion)

## Function Reference

### `set_sec_per_day`

Adjusts the `sec_per_day` for each shot in a sequence to align the total bid days with a target value.

- **Parameters**:
  - `seq` *ResolvableSequence*: The sequence to adjust.
  - `step` *str*: The production step ('anim' or 'layout').
  - `total_bid` *Optional[float]*: Target total bid days for the sequence.
  - `deduct_value` *Optional[bool]*: Whether to deduct the value.
  - `apply` *bool*: If `True`, changes are applied.
  - `verbosity` *int*: Level of detail in output (0 for minimal output).

---

### `update_bid_days`

Updates bid days for sequences and their shots based on the current `sec_per_day` values.

- **Parameters**:
  - `project` *ResolvableProject*: The project containing the sequences.
  - `step` *str*: The production step ('anim' or 'layout').
  - `sequences` *Optional[List[ResolvableSequence]]*: List of sequences to update.
  - `update_sequence_length` *bool*: If `True`, updates sequence length based on shots.
  - `echo` *bool*: If `True`, prints progress messages.
  - `commit` *bool*: If `True`, commits changes.
  - `get_calculations` *bool*: If `True`, returns calculations without updating.
  - `dry_run` *bool*: If `True`, simulates changes without applying them.

---

### `transfer_bid_days`

Transfers bid days from one sequence to another by adjusting the `sec_per_day` values.

- **Parameters**:
  - `step` *str*: The production step ('anim' or 'layout').
  - `seq1` *int*: The ID of the source sequence.
  - `seq2` *int*: The ID of the target sequence.
  - `days` *float*: The number of bid days to transfer.


---

### `copy_seq_to_shot`

Copies sequence bid day values to corresponding shot tasks.

- **Parameters**:
  - `projectname` *str*: The name of the project.
  - `seqname` *Optional[str]*: The name of the sequence. If `None`, applies to all sequences.
  - `commit` *bool*: If `True`, commits changes.

---

#### `set_sequence_length`

Sets the combined length of all shots as the sequence length.

- **Parameters**:
  - `projectname` *Optional[str]*: The name of the project.
  - `seqs` *Optional[List[Sequence]]*: List of sequences.
  - `commit` *bool*: If `True`, commits changes.
  - `precommit` *bool*: If `True`, pre-commits changes.
  - `dry_run` *bool*: If `True`, simulates changes without applying them.
  - `randomize` *bool*: If `True`, randomizes sequence lengths (for testing).

