import os
import time
import tweepy
import logging
from datetime import datetime, timedelta

logger = logging.getLogger('dotx')

class AuthManager:
    def __init__(self):
        self.api_key = os.getenv('X_API_KEY')
        self.api_secret = os.getenv('X_API_SECRET')
        self.access_token = os.getenv('X_ACCESS_TOKEN')
        self.access_secret = os.getenv('X_ACCESS_SECRET')
        self.bearer_token = os.getenv('X_BEARER_TOKEN')
        
        self.client = None
        self.api = None
        self._initialize_client()
    
    def has_credentials(self):
        return all([self.api_key, self.api_secret, self.access_token, self.access_secret]) and \
               not any([
                   'your_' in str(self.api_key).lower(),
                   'your_' in str(self.api_secret).lower(),
                   'your_' in str(self.access_token).lower(),
                   'your_' in str(self.access_secret).lower()
               ])
    
    def _initialize_client(self):
        try:
            if not self.has_credentials():
                logger.warning("X API credentials not fully configured")
                return
            
            auth = tweepy.OAuth1UserHandler(
                self.api_key,
                self.api_secret,
                self.access_token,
                self.access_secret
            )
            
            self.api = tweepy.API(auth, wait_on_rate_limit=True)
            
            if self.bearer_token:
                self.client = tweepy.Client(
                    bearer_token=self.bearer_token,
                    consumer_key=self.api_key,
                    consumer_secret=self.api_secret,
                    access_token=self.access_token,
                    access_token_secret=self.access_secret,
                    wait_on_rate_limit=True
                )
            
            logger.info("X API authentication initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize X API client: {str(e)}")
    
    def is_authenticated(self):
        try:
            if self.api:
                self.api.verify_credentials()
                return True
            return False
        except Exception as e:
            logger.error(f"Authentication check failed: {str(e)}")
            return False
    
    def get_rate_limits(self):
        try:
            if not self.api:
                return {"error": "API not initialized"}
            
            limits = self.api.rate_limit_status()
            
            resources = limits.get('resources', {})
            statuses = resources.get('statuses', {})
            
            return {
                "user_timeline": statuses.get('/statuses/user_timeline', {}),
                "mentions_timeline": statuses.get('/statuses/mentions_timeline', {}),
                "retweets_of_me": statuses.get('/statuses/retweets_of_me', {}),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to get rate limits: {str(e)}")
            return {"error": str(e)}
    
    def adaptive_delay(self, operation_type='default'):
        import random
        
        base_delays = {
            'delete': (2, 5),
            'update': (3, 6),
            'fetch': (1, 3),
            'default': (1, 2)
        }
        
        delay_range = base_delays.get(operation_type, base_delays['default'])
        delay = random.uniform(*delay_range)
        
        logger.debug(f"Applying adaptive delay: {delay:.2f}s for {operation_type}")
        time.sleep(delay)
        
        return delay
