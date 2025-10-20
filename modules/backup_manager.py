import os
import json
import logging
import requests
from datetime import datetime
import time

logger = logging.getLogger('dotx')

class BackupManager:
    def __init__(self, auth_manager):
        self.auth = auth_manager
        self.backup_dir = None
    
    def _create_backup_directory(self):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.backup_dir = f"backups/{timestamp}"
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(f"{self.backup_dir}/tweets", exist_ok=True)
        os.makedirs(f"{self.backup_dir}/media", exist_ok=True)
        logger.info(f"Created backup directory: {self.backup_dir}")
        return self.backup_dir
    
    def backup_tweets(self):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        tweets_data = []
        try:
            logger.info("Starting tweet backup")
            tweets = self.auth.api.user_timeline(count=200, tweet_mode='extended')
            
            for tweet in tweets:
                tweet_dict = {
                    'id': tweet.id,
                    'created_at': str(tweet.created_at),
                    'text': tweet.full_text,
                    'retweet_count': tweet.retweet_count,
                    'favorite_count': tweet.favorite_count,
                    'is_retweet': hasattr(tweet, 'retweeted_status'),
                    'is_reply': tweet.in_reply_to_status_id is not None
                }
                tweets_data.append(tweet_dict)
                self.auth.adaptive_delay('fetch')
            
            tweets_file = f"{self.backup_dir}/tweets/tweets.json"
            with open(tweets_file, 'w', encoding='utf-8') as f:
                json.dump(tweets_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Backed up {len(tweets_data)} tweets")
            return len(tweets_data)
        except Exception as e:
            logger.error(f"Tweet backup failed: {str(e)}")
            raise
    
    def backup_media(self):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        media_count = 0
        try:
            logger.info("Starting media backup")
            tweets = self.auth.api.user_timeline(count=200, tweet_mode='extended')
            
            for tweet in tweets:
                if hasattr(tweet, 'extended_entities'):
                    media_list = tweet.extended_entities.get('media', [])
                    for media in media_list:
                        media_url = media.get('media_url_https')
                        if media_url:
                            try:
                                response = requests.get(media_url, timeout=30)
                                if response.status_code == 200:
                                    filename = media_url.split('/')[-1]
                                    filepath = f"{self.backup_dir}/media/{filename}"
                                    with open(filepath, 'wb') as f:
                                        f.write(response.content)
                                    media_count += 1
                                    logger.info(f"Downloaded media: {filename}")
                            except Exception as e:
                                logger.warning(f"Failed to download media {media_url}: {str(e)}")
                
                self.auth.adaptive_delay('fetch')
            
            logger.info(f"Backed up {media_count} media files")
            return media_count
        except Exception as e:
            logger.error(f"Media backup failed: {str(e)}")
            return media_count
    
    def backup_all(self, include_media=True):
        self._create_backup_directory()
        
        result = {
            'backup_dir': self.backup_dir,
            'timestamp': datetime.now().isoformat(),
            'tweets_count': 0,
            'media_count': 0
        }
        
        try:
            result['tweets_count'] = self.backup_tweets()
            
            if include_media:
                result['media_count'] = self.backup_media()
            
            summary_file = f"{self.backup_dir}/backup_summary.json"
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2)
            
            logger.info(f"Backup completed: {result}")
            return result
        except Exception as e:
            logger.error(f"Backup process failed: {str(e)}")
            raise
