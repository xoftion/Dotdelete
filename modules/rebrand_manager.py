import logging
from datetime import datetime

logger = logging.getLogger('dotx')

class RebrandManager:
    def __init__(self, auth_manager):
        self.auth = auth_manager
    
    def update_profile(self, display_name=None, bio=None, location=None, website=None):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        try:
            logger.info("Starting profile update")
            
            updates = {}
            if display_name:
                updates['name'] = display_name
            if bio:
                updates['description'] = bio
            if location:
                updates['location'] = location
            if website:
                updates['url'] = website
            
            if not updates:
                raise ValueError("No profile updates provided")
            
            user = self.auth.api.update_profile(**updates)
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'updated_fields': list(updates.keys()),
                'current_profile': {
                    'name': user.name,
                    'description': user.description,
                    'location': user.location,
                    'url': user.url
                }
            }
            
            logger.info(f"Profile updated successfully: {result}")
            self.auth.adaptive_delay('update')
            
            return result
        except Exception as e:
            logger.error(f"Profile update failed: {str(e)}")
            raise
    
    def update_profile_image(self, image_path):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        try:
            logger.info(f"Updating profile image: {image_path}")
            self.auth.api.update_profile_image(image_path)
            logger.info("Profile image updated successfully")
            self.auth.adaptive_delay('update')
            return {'status': 'success', 'image_path': image_path}
        except Exception as e:
            logger.error(f"Profile image update failed: {str(e)}")
            raise
    
    def update_profile_banner(self, banner_path):
        if not self.auth.api:
            raise Exception("API not initialized")
        
        try:
            logger.info(f"Updating profile banner: {banner_path}")
            self.auth.api.update_profile_banner(banner_path)
            logger.info("Profile banner updated successfully")
            self.auth.adaptive_delay('update')
            return {'status': 'success', 'banner_path': banner_path}
        except Exception as e:
            logger.error(f"Profile banner update failed: {str(e)}")
            raise
