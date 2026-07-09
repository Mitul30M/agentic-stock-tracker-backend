
from agents import function_tool
import requests
from agentic_stock_tracker.config import settings

pushover_url = 'https://api.pushover.net/1/messages.json'

@function_tool
def send_push_notification(news: str, report: str) -> dict:
    """
    Send a push notification via Pushover with news and report as two
    separate messages (Pushover has a 1024 char per message limit).

    Args:
        news (str): Top 5 news headlines formatted for mobile reading.
        report (str): Full recommendation report.

    Returns:
        dict: success or error status.
    """
    def _send(title: str, message: str) -> None:
        r = requests.post(
            pushover_url,
            data={
                'token':   settings.pushover_app_token,
                'user':    settings.pushover_user_api_key,
                'title':   title,
                'message': message[:1024],   # hard cap at Pushover limit
            },
            timeout=10,
        )
        r.raise_for_status()

    try:
        _send('📰 News', news)
        _send('📊 Report', report)
        return {'status': 'success'}
    except requests.RequestException as e:
        return {'status': 'error', 'message': str(e)}