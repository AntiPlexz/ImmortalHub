import threading
import time
import logging
from app import app
from bot import run_discord_bot

def run_flask_server():
    """Run the Flask server"""
    logging.info("Starting Flask server on port 5000")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def main():
    """Main function to run both Flask server and Discord bot"""
    logging.info("Starting Discord Key System...")
    
    # Start Flask server in a separate thread
    flask_thread = threading.Thread(target=run_flask_server, daemon=True)
    flask_thread.start()
    
    # Give Flask a moment to start
    time.sleep(2)
    logging.info("Flask server started, now starting Discord bot...")
    
    # Run Discord bot (this will block)
    run_discord_bot()

if __name__ == "__main__":
    main()
