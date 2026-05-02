from google_sheets import GoogleSheets
from utils import log_error

class Dispatcher:
    def __init__(self, error_notifier=None):
        self.sheets = GoogleSheets(error_notifier=error_notifier)

    async def handle(self, data):
        try:
            cmd = data.get('command_type')
            if cmd == 'add':
                await self.sheets.add_row(data)
            elif cmd == 'update':
                await self.sheets.update_row(data)
            elif cmd == 'delete':
                await self.sheets.delete_row(data)
            else:
                raise ValueError(f"Unknown command_type: {cmd}")
        except Exception as e:
            log_error('DispatchError', str(e))
            raise
