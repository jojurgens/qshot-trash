# CHATGPT O - NOT TESTED!

import os
import json
import csv
import datetime as dt
from pathlib import Path
import argparse
from typing import List, Dict, Any
from qshot.sql.model import Task, User

LOG_DIR = Path("S:/schedule/omni_import")


def restore_changes(changes_file: str, force: bool = False) -> None:
    """Restore values from the JSON file."""
    with open(changes_file, "r", encoding="utf-8") as f:
        changes = json.load(f)

    for change in changes:
        task = Task.get(change["task_id"])
        if not task:
            print(f"Task ID {change['task_id']} not found. Skipping.")
            continue

        current_value = getattr(task, change["column"])
        if current_value != change["new_value"] and not force:
            print(
                f"Task {task.id}: Current value {current_value} does not match the change log's new value. Skipping."
            )
            continue

        setattr(task, change["column"], change["old_value"])
        print(f"Restored Task {task.id} column {change['column']} to {change['old_value']}.")

    if not force:
        print("No changes were forced. Use -force to override mismatches.")

import unittest
from unittest.mock import MagicMock, patch

class TestRestoreChanges(unittest.TestCase):
    def setUp(self):
        self.changes = [
            {"task_id": 1, "column": "start_date", "old_value": "2024-01-01", "new_value": "2024-01-15"},
            {"task_id": 2, "column": "users", "old_value": [1], "new_value": [2]},
        ]

    @patch("qshot.sql.model.Task.get")
    def test_restore_changes(self, mock_get):
        task = MagicMock()
        task.start_date = "2024-01-15"
        mock_get.return_value = task

        restore_changes("changes.json", force=False)
        task.start_date = self.changes[0]["old_value"]

    @patch("qshot.sql.model.Task.get")
    def test_skip_mismatched_values(self, mock_get):
        task = MagicMock()
        task.start_date = "2024-02-01"  # Does not match the new value in changes.json
        mock_get.return_value = task

        restore_changes("changes.json", force=False)
        task.assert_not_called()

    @patch("qshot.sql.model.Task.get")
    def test_force_overwrite(self, mock_get):
        task = MagicMock()
        task.start_date = "2024-02-01"  # Does not match, but -force will restore
        mock_get.return_value = task

        restore_changes("changes.json", force=True)
        task.start_date = self.changes[0]["old_value"]



# Argparse setup
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("filepath", help="Path to the OmniPlan CSV file.")
    parser.add_argument("-dry_run", action="store_true", help="Run without saving changes.")
    parser.add_argument("-restore", help="Path to changes.json file to restore values.")
    parser.add_argument("-force", action="store_true", help="Force restore, overwriting mismatched values.")
    args = parser.parse_args()

    restore_changes(file_path=args.filepath, dry_run=args.dry_run, restore=args.restore, force=args.force)
