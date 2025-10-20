import logging
from datetime import datetime

logger = logging.getLogger('dotx')

class MonetizationChecker:
    def __init__(self, auth_manager):
        self.auth = auth_manager
    
    def check_status(self):
        try:
            if not self.auth.api:
                return {
                    'status': 'unavailable',
                    'message': 'API not initialized',
                    'timestamp': datetime.now().isoformat()
                }
            
            user = self.auth.api.verify_credentials()
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'user_info': {
                    'screen_name': user.screen_name,
                    'followers_count': user.followers_count,
                    'following_count': user.friends_count,
                    'tweets_count': user.statuses_count,
                    'verified': user.verified
                },
                'monetization_note': 'X API does not provide direct monetization data. Check X dashboard for earnings.',
                'api_status': 'connected'
            }
            
            logger.info(f"Monetization check completed: {result}")
            return result
        except Exception as e:
            logger.error(f"Monetization check failed: {str(e)}")
            return {
                'status': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }
