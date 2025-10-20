import os
import logging
from flask import Flask, jsonify, request
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

from modules.auth_manager import AuthManager
from modules.backup_manager import BackupManager
from modules.delete_manager import DeleteManager
from modules.rebrand_manager import RebrandManager
from modules.monetization_checker import MonetizationChecker
from modules.logger_config import setup_logger

load_dotenv()

app = Flask(__name__)
logger = setup_logger()

auth_manager = AuthManager()
backup_manager = BackupManager(auth_manager)
delete_manager = DeleteManager(auth_manager)
rebrand_manager = RebrandManager(auth_manager)
monetization_checker = MonetizationChecker(auth_manager)

start_time = datetime.now()
heartbeat_count = 0

def heartbeat_task():
    global heartbeat_count
    heartbeat_count += 1
    logger.info(f"Heartbeat ping #{heartbeat_count} - System alive and running")
    try:
        import requests
        render_url = os.getenv('RENDER_EXTERNAL_URL')
        if render_url:
            requests.get(f"{render_url}/heartbeat", timeout=5)
    except Exception as e:
        logger.warning(f"Heartbeat self-ping failed: {str(e)}")

if os.getenv('WERKZEUG_RUN_MAIN') != 'true' or os.getenv('gunicorn'):
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=heartbeat_task, trigger="interval", minutes=7)
    scheduler.start()
    logger.info("Background scheduler started")

def check_credentials():
    if not auth_manager.has_credentials():
        return False, {
            "status": "error",
            "message": "X API credentials not configured. Please set environment variables: X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET with valid values (not placeholder text)"
        }, 400
    if not auth_manager.api:
        return False, {
            "status": "error",
            "message": "X API client initialization failed. Check your credentials and try again."
        }, 400
    return True, None, None

@app.route('/')
def index():
    return jsonify({
        "service": "DotX",
        "status": "running",
        "description": "X Account Management Platform",
        "endpoints": [
            "/heartbeat",
            "/backup",
            "/delete",
            "/rebrand",
            "/monetization",
            "/rate-limits"
        ]
    })

@app.route('/heartbeat')
def heartbeat():
    uptime = datetime.now() - start_time
    uptime_str = str(uptime).split('.')[0]
    
    rate_limits = auth_manager.get_rate_limits()
    
    return jsonify({
        "status": "alive",
        "uptime": uptime_str,
        "heartbeat_count": heartbeat_count,
        "timestamp": datetime.now().isoformat(),
        "api_connected": auth_manager.is_authenticated(),
        "rate_limits": rate_limits
    })

@app.route('/backup', methods=['POST'])
def backup():
    has_creds, error_response, status_code = check_credentials()
    if not has_creds:
        return jsonify(error_response), status_code
    
    try:
        data = request.get_json() or {}
        include_media = data.get('include_media', True)
        
        logger.info("Starting backup operation")
        result = backup_manager.backup_all(include_media=include_media)
        
        return jsonify({
            "status": "success",
            "message": "Backup completed",
            "result": result
        })
    except Exception as e:
        logger.error(f"Backup failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/delete', methods=['POST'])
def delete():
    has_creds, error_response, status_code = check_credentials()
    if not has_creds:
        return jsonify(error_response), status_code
    
    try:
        data = request.get_json() or {}
        confirmation = data.get('confirm', False)
        
        if not confirmation:
            return jsonify({
                "status": "error",
                "message": "Confirmation required. Set 'confirm': true in request body"
            }), 400
        
        delete_tweets = data.get('delete_tweets', True)
        delete_retweets = data.get('delete_retweets', True)
        delete_replies = data.get('delete_replies', True)
        
        logger.info("Starting deletion operation")
        result = delete_manager.delete_content(
            delete_tweets=delete_tweets,
            delete_retweets=delete_retweets,
            delete_replies=delete_replies
        )
        
        return jsonify({
            "status": "success",
            "message": "Deletion completed",
            "result": result
        })
    except Exception as e:
        logger.error(f"Deletion failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/rebrand', methods=['POST'])
def rebrand():
    has_creds, error_response, status_code = check_credentials()
    if not has_creds:
        return jsonify(error_response), status_code
    
    try:
        data = request.get_json() or {}
        
        display_name = data.get('display_name')
        bio = data.get('bio')
        location = data.get('location')
        website = data.get('website')
        
        logger.info("Starting rebrand operation")
        result = rebrand_manager.update_profile(
            display_name=display_name,
            bio=bio,
            location=location,
            website=website
        )
        
        return jsonify({
            "status": "success",
            "message": "Profile updated",
            "result": result
        })
    except Exception as e:
        logger.error(f"Rebrand failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/monetization', methods=['GET'])
def monetization():
    try:
        logger.info("Checking monetization status")
        result = monetization_checker.check_status()
        
        return jsonify({
            "status": "success",
            "result": result
        })
    except Exception as e:
        logger.error(f"Monetization check failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/rate-limits', methods=['GET'])
def rate_limits():
    try:
        limits = auth_manager.get_rate_limits()
        return jsonify({
            "status": "success",
            "rate_limits": limits
        })
    except Exception as e:
        logger.error(f"Rate limit check failed: {str(e)}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
