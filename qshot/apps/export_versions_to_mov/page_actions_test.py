import unittest
from unittest.mock import MagicMock, patch
from qshot.apps.export_versions_to_mov.page_actions import _exportIndividualMovs

class TestExportIndividualMovs(unittest.TestCase):
    """
    ChatGPT tests. Not good for much, except asserting that nothing drastic makes whole script fail.
    """

    @patch('qshot.gui.pages.playback.do_rv')
    @patch('qshot.apps.export_versions_to_mov.page_actions._do_mov_submit')
    @patch('qshot.apps.export_versions_to_mov.page_actions.QtGui.QMessageBox.warning')
    def test_no_selected_rows(self, mock_warning, mock_submit, mock_do_rv):
        mock_page = MagicMock()
        mock_page.pageGrid.selectedItems.return_value = []
        mock_page.ENTITY_LIST2 = []
        mock_page.selectedEntities.return_value = []

        _exportIndividualMovs(mock_page, 'selected', 'h264', '/path/to/output', 'testfile', 'local', 'individual')

        mock_warning.assert_called_once()

    @patch('qshot.gui.pages.playback.do_rv')
    @patch('qshot.apps.export_versions_to_mov.page_actions._do_mov_submit')
    def test_export_individual_with_deadline(self, mock_submit, mock_do_rv):
        mock_page = MagicMock()
        mock_page.pageGrid.selectedItems.return_value = [MagicMock()]
        mock_page.ENTITY_LIST2 = [{'id': '123', 'code': 'test'}]
        mock_page.selectedEntities.return_value = [{'id': '123', 'code': 'test'}]

        mock_playlist = MagicMock()
        mock_playlist.cuts = [{
            '_entity': {
                'entity_type': 'Shot',
                'code': 'foo',
                },
            '_version': {
                'step': 'test_step',
                'width': 100,
                'height': 100
            }
        }]
        mock_do_rv.return_value.playlist.get_input.return_value = "/path/to/session"
        mock_do_rv.return_value.playlist = mock_playlist

        _exportIndividualMovs(mock_page, 'all', 'h264', '/path/to/output', 'testfile', 'deadline', 'individual')

        mock_submit.assert_called_once()

    @patch('qshot.gui.pages.playback.do_rv')
    @patch('qshot.apps.export_versions_to_mov.page_actions._do_mov_submit')
    def test_export_all_no_entities(self, mock_submit, mock_do_rv):
        mock_page = MagicMock()
        mock_page.ENTITY_LIST2 = []

        _exportIndividualMovs(mock_page, 'all', 'h264', '/path/to/output', 'testfile', 'local', 'individual')

    @patch('qshot.gui.pages.playback.do_rv')
    @patch('qshot.apps.export_versions_to_mov.page_actions._do_mov_submit')
    def test_export_mode_other_than_individual(self, mock_submit, mock_do_rv):
        mock_page = MagicMock()

        # Assuming a valid mode other than "individual" is "bulk"
        _exportIndividualMovs(mock_page, 'selected', 'h264', '/path/to/output', 'testfile', 'local', 'bulk')

        # Adjust the assertions based on how the function should behave in "bulk" mode
        mock_submit.assert_called_once()

if __name__ == '__main__':
    unittest.main()
