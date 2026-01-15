#!/usr/bin/env python3
"""
Flask API Server für Bundesanzeiger Scraper
Ermöglicht HTTP-basierten Zugriff für n8n und andere Tools
"""

from flask import Flask, jsonify, request
import subprocess
import os
import json
from datetime import datetime
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/scrape', methods=['POST'])
def scrape():
    """
    Trigger scraping endpoint

    Optional JSON body:
    {
        "max_entries": 100,
        "spreadsheet_id": "optional_override",
        "worksheet_name": "optional_override"
    }
    """
    try:
        # Get optional parameters from request
        data = request.get_json() or {}
        max_entries = data.get('max_entries', os.getenv('MAX_ENTRIES', '100'))
        spreadsheet_id = data.get('spreadsheet_id', os.getenv('GOOGLE_SPREADSHEET_ID', ''))
        worksheet_name = data.get('worksheet_name', os.getenv('WORKSHEET_NAME', 'Bundesanzeiger Data'))

        if not spreadsheet_id:
            return jsonify({
                'success': False,
                'error': 'GOOGLE_SPREADSHEET_ID is required'
            }), 400

        logger.info(f"Starting scrape with max_entries={max_entries}")

        # Prepare environment variables
        env = os.environ.copy()
        env['MAX_ENTRIES'] = str(max_entries)
        env['GOOGLE_SPREADSHEET_ID'] = spreadsheet_id
        env['WORKSHEET_NAME'] = worksheet_name

        # Run the scraper
        result = subprocess.run(
            ['python', 'bundesanzeiger_scraper.py'],
            capture_output=True,
            text=True,
            env=env,
            timeout=300  # 5 minutes timeout
        )

        success = result.returncode == 0

        response = {
            'success': success,
            'timestamp': datetime.now().isoformat(),
            'output': result.stdout,
            'exit_code': result.returncode
        }

        if not success:
            response['error'] = result.stderr
            logger.error(f"Scraping failed: {result.stderr}")
            return jsonify(response), 500

        logger.info("Scraping completed successfully")
        return jsonify(response), 200

    except subprocess.TimeoutExpired:
        logger.error("Scraping timeout")
        return jsonify({
            'success': False,
            'error': 'Scraping timeout (exceeded 5 minutes)'
        }), 504

    except Exception as e:
        logger.error(f"Error during scraping: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/latest-data', methods=['GET'])
def get_latest_data():
    """
    Get the latest scraped data from JSON backup
    """
    try:
        # Find the latest JSON file
        files = [f for f in os.listdir('.') if f.startswith('bundesanzeiger_data_') and f.endswith('.json')]

        if not files:
            return jsonify({
                'success': False,
                'error': 'No data files found'
            }), 404

        latest_file = sorted(files)[-1]

        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return jsonify({
            'success': True,
            'file': latest_file,
            'entry_count': len(data),
            'data': data
        }), 200

    except Exception as e:
        logger.error(f"Error reading latest data: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # Load environment variables from .env if python-dotenv is available
    try:
        from dotenv import load_dotenv
        load_dotenv()
        logger.info("Loaded environment variables from .env")
    except ImportError:
        logger.warning("python-dotenv not installed, using system environment variables")

    # Get configuration
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', '5000'))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    logger.info(f"Starting Flask server on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
