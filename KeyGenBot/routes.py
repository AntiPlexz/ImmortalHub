import os
from flask import render_template, request, jsonify, flash, redirect, url_for
from app import app, db
from models import Key, KeyUsage
from key_manager import KeyManager
from datetime import datetime
import logging

key_manager = KeyManager()

@app.route('/')
def index():
    """Main page showing key management interface"""
    total_keys = Key.query.count()
    active_keys = Key.query.filter_by(is_active=True).count()
    total_uses = db.session.query(db.func.sum(Key.uses_count)).scalar() or 0
    
    recent_keys = Key.query.order_by(Key.created_at.desc()).limit(10).all()
    
    return render_template('index.html', 
                         total_keys=total_keys,
                         active_keys=active_keys, 
                         total_uses=total_uses,
                         recent_keys=recent_keys)

# API Routes for Roblox integration
@app.route('/api/validate/<key_value>', methods=['GET'])
def validate_key_api(key_value):
    """API endpoint to validate a key (for Roblox scripts)"""
    try:
        # Get client information
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        roblox_user_id = request.args.get('roblox_user_id')
        
        # Validate the key
        key = Key.query.filter_by(key_value=key_value, is_active=True).first()
        
        if not key:
            return jsonify({
                'valid': False,
                'message': 'Invalid or inactive key',
                'error_code': 'KEY_NOT_FOUND'
            }), 404
        
        # Update key usage
        key.uses_count += 1
        key.last_used = datetime.utcnow()
        if roblox_user_id:
            key.roblox_user_id = roblox_user_id
        
        # Log usage
        usage = KeyUsage()
        usage.key_id = key.id
        usage.roblox_user_id = roblox_user_id
        usage.ip_address = ip_address
        usage.user_agent = user_agent
        
        db.session.add(usage)
        db.session.commit()
        
        logging.info(f"Key {key_value} validated successfully for Roblox user {roblox_user_id}")
        
        return jsonify({
            'valid': True,
            'message': 'Key is valid',
            'key_info': {
                'discord_username': key.discord_username,
                'created_at': key.created_at.isoformat(),
                'uses_count': key.uses_count
            }
        })
        
    except Exception as e:
        logging.error(f"Error validating key {key_value}: {e}")
        return jsonify({
            'valid': False,
            'message': 'Internal server error',
            'error_code': 'SERVER_ERROR'
        }), 500

@app.route('/api/key/<key_value>/info', methods=['GET'])
def get_key_info_api(key_value):
    """API endpoint to get key information"""
    try:
        key = Key.query.filter_by(key_value=key_value).first()
        
        if not key:
            return jsonify({
                'found': False,
                'message': 'Key not found'
            }), 404
        
        return jsonify({
            'found': True,
            'key_info': key.to_dict()
        })
        
    except Exception as e:
        logging.error(f"Error getting key info for {key_value}: {e}")
        return jsonify({
            'found': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/keys', methods=['GET'])
def list_keys_api():
    """API endpoint to list all keys (admin use)"""
    try:
        # Simple authentication - in production, use proper authentication
        api_key = request.headers.get('X-API-Key')
        if api_key != os.environ.get('ADMIN_API_KEY', 'admin123'):
            return jsonify({'message': 'Unauthorized'}), 401
        
        keys = Key.query.order_by(Key.created_at.desc()).all()
        return jsonify({
            'keys': [key.to_dict() for key in keys],
            'total_count': len(keys)
        })
        
    except Exception as e:
        logging.error(f"Error listing keys: {e}")
        return jsonify({'message': 'Internal server error'}), 500

@app.route('/api/stats', methods=['GET'])
def system_stats_api():
    """API endpoint for system statistics"""
    try:
        stats = key_manager.get_system_stats()
        return jsonify(stats)
        
    except Exception as e:
        logging.error(f"Error getting system stats: {e}")
        return jsonify({'message': 'Internal server error'}), 500

# Web interface routes
@app.route('/revoke/<key_value>', methods=['POST'])
def revoke_key_web(key_value):
    """Web interface to revoke a key"""
    try:
        key = Key.query.filter_by(key_value=key_value).first()
        if key:
            key.is_active = False
            db.session.commit()
            flash(f'Key {key_value} has been revoked.', 'success')
        else:
            flash(f'Key {key_value} not found.', 'error')
    except Exception as e:
        logging.error(f"Error revoking key {key_value}: {e}")
        flash('Failed to revoke key.', 'error')
    
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found_error(error):
    return jsonify({'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'message': 'Internal server error'}), 500
