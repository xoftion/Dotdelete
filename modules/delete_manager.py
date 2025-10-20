import logging
import json
import os
from datetime import datetime

logger = logging.getLogger('dotx')

class DeleteManager:
    def __init__(self, auth_manager):
        self.auth = auth_manager
        self.progress_file = 'logs/delete_progress.json'
    
    def _save_progress(self, deleted_ids):
        try:
            with open(self.progress_file, 'w') as f:
                json.dump({
                    'deleted_ids': list(deleted_ids),
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save progress: {str(e)}")
    
    def _load_progress(self):
        try:
            if os.path.exists(self.progress_file):
                with open(self.progress_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('deleted_ids', []))
        except Exception as e:
            logger.warning(f"Failed to load progress: {str(e)}")
        return set()
    
    def delete_tweets(self):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        deleted_ids = self._load_progress()
        deleted_count = 0
        
        try:
            logger.info("Starting tweet deletion")
            tweets = self.auth.api.user_timeline(count=200, tweet_mode='extended')
            
            for tweet in tweets:
                if tweet.id in deleted_ids:
                    logger.debug(f"Skipping already deleted tweet: {tweet.id}")
                    continue
                
                try:
                    is_retweet = hasattr(tweet, 'retweeted_status')
                    is_reply = tweet.in_reply_to_status_id is not None
                    
                    if not is_retweet and not is_reply:
                        self.auth.api.destroy_status(tweet.id)
                        deleted_ids.add(tweet.id)
                        deleted_count += 1
                        logger.info(f"Deleted tweet {tweet.id} ({deleted_count} total)")
                        
                        self.auth.adaptive_delay('delete')
                        
                        if deleted_count % 10 == 0:
                            self._save_progress(deleted_ids)
                except Exception as e:
                    logger.error(f"Failed to delete tweet {tweet.id}: {str(e)}")
            
            self._save_progress(deleted_ids)
            logger.info(f"Tweet deletion completed: {deleted_count} tweets deleted")
            return deleted_count
        except Exception as e:
            logger.error(f"Tweet deletion failed: {str(e)}")
            self._save_progress(deleted_ids)
            raise
    
    def delete_retweets(self):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        deleted_count = 0
        
        try:
            logger.info("Starting retweet deletion")
            tweets = self.auth.api.user_timeline(count=200, tweet_mode='extended')
            
            for tweet in tweets:
                try:
                    if hasattr(tweet, 'retweeted_status'):
                        self.auth.api.destroy_status(tweet.id)
                        deleted_count += 1
                        logger.info(f"Deleted retweet {tweet.id} ({deleted_count} total)")
                        self.auth.adaptive_delay('delete')
                except Exception as e:
                    logger.error(f"Failed to delete retweet {tweet.id}: {str(e)}")
            
            logger.info(f"Retweet deletion completed: {deleted_count} retweets deleted")
            return deleted_count
        except Exception as e:
            logger.error(f"Retweet deletion failed: {str(e)}")
            raise
    
    def delete_replies(self):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        deleted_count = 0
        
        try:
            logger.info("Starting reply deletion")
            tweets = self.auth.api.user_timeline(count=200, tweet_mode='extended')
            
            for tweet in tweets:
                try:
                    if tweet.in_reply_to_status_id is not None:
                        self.auth.api.destroy_status(tweet.id)
                        deleted_count += 1
                        logger.info(f"Deleted reply {tweet.id} ({deleted_count} total)")
                        self.auth.adaptive_delay('delete')
                except Exception as e:
                    logger.error(f"Failed to delete reply {tweet.id}: {str(e)}")
            
            logger.info(f"Reply deletion completed: {deleted_count} replies deleted")
            return deleted_count
        except Exception as e:
            logger.error(f"Reply deletion failed: {str(e)}")
            raise
    
    def delete_content(self, delete_tweets=True, delete_retweets=True, delete_replies=True):
        result = {
            'timestamp': datetime.now().isoformat(),
            'tweets_deleted': 0,
            'retweets_deleted': 0,
            'replies_deleted': 0
        }
        
        try:
            if delete_retweets:
                result['retweets_deleted'] = self.delete_retweets()
            
            if delete_replies:
                result['replies_deleted'] = self.delete_replies()
            
            if delete_tweets:
                result['tweets_deleted'] = self.delete_tweets()
            
            logger.info(f"Deletion completed: {result}")
            return result
        except Exception as e:
            logger.error(f"Deletion process failed: {str(e)}")
            raise
