"""
Configuration settings for Richmond News Aggregator
"""
import os
from dotenv import load_dotenv

load_dotenv()

# News Sources
RICHMOND_NEWS_SOURCES = {
    'times_dispatch': 'https://richmond.com/news/',
    'cbs6': 'https://www.wtvr.com/news/local-news',
    'nbc12': 'https://www.nbc12.com/',
    'reddit': 'rva'
}

# API Keys
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY', '')

# Location Settings
RICHMOND_COORDS = {
    'lat': 37.5407,
    'lon': -77.4360
}

# News Video Settings
NEWS_VIDEO_LENGTH_TARGET = 60  # seconds
NEWS_SCRIPT_WORD_COUNT = (200, 250)  # Min, Max words for 60-90 seconds
NEWS_VOICE_ID = 'onwK4e9ZLuTAKqWW03F9'  # Professional news anchor voice (ElevenLabs)

# Scraping Settings
REQUEST_TIMEOUT = 10  # seconds
RATE_LIMIT_DELAY = 1  # seconds between requests
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'

# Video Settings
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
VIDEO_FPS = 30
VIDEO_BACKGROUND_COLOR = (20, 30, 50)  # Dark blue news background

# Output Settings
OUTPUT_DIR = 'output'
VIDEO_FORMAT = 'mp4'
