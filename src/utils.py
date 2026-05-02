import json
from datetime import datetime, timezone

ERROR_LOG = 'error.log'

def log_error(error_type, message):
    error = {
        'error_type': error_type,
        'message': message,
        'timestamp': datetime.now(timezone.utc).isoformat()
    }
    try:
        with open(ERROR_LOG, 'a') as f:
            f.write(json.dumps(error) + '\n')
    except Exception:
        print(json.dumps(error))
