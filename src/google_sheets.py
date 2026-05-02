
import gspread
from google.oauth2.service_account import Credentials
import os
from utils import log_error


class GoogleSheets:
    def __init__(self, error_notifier=None):
        self.error_notifier = error_notifier
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds_path = os.getenv('GOOGLE_SERVICE_ACCOUNT_JSON')
        self.creds = Credentials.from_service_account_file(creds_path, scopes=scope)
        self.client = gspread.authorize(self.creds)

    def _open_sheet(self, sheet_key, page_id):
        table = self.client.open_by_key(sheet_key)
        sheet = table.get_worksheet_by_id(page_id)
        return sheet

    async def add_row(self, data):
        try:
            sheet = self._open_sheet(data['sheet_key'], data['page_id'])
            row_data = data.get('row_data', [])
            row_number = data.get('row_number')
            if row_number:
                sheet.insert_row(row_data, row_number, value_input_option="USER_ENTERED")
            else:
                sheet.append_row(row_data, value_input_option="USER_ENTERED")
        except Exception as e:
            log_error('GoogleSheetsAddError', str(e))
            if self.error_notifier:
                await self.error_notifier(f"GoogleSheetsAddError: {str(e)}")
            raise

    async def update_row(self, data):
        try:
            sheet = self._open_sheet(data['sheet_key'], data['page_id'])
            row_data = data.get('row_data', [])
            row_number = data.get('row_number')
            if row_number:
                sheet.delete_row(row_number)
                sheet.insert_row(row_data, row_number, value_input_option="USER_ENTERED")
            else:
                raise ValueError('row_number is required for update')
        except Exception as e:
            log_error('GoogleSheetsUpdateError', str(e))
            if self.error_notifier:
                await self.error_notifier(f"GoogleSheetsUpdateError: {str(e)}")
            raise

    async def delete_row(self, data):
        try:
            sheet = self._open_sheet(data['sheet_key'], data['page_id'])
            row_number = data.get('row_number')
            if row_number:
                sheet.delete_row(row_number)
            else:
                raise ValueError('row_number is required for delete')
        except Exception as e:
            log_error('GoogleSheetsDeleteError', str(e))
            if self.error_notifier:
                await self.error_notifier(f"GoogleSheetsDeleteError: {str(e)}")
            raise
