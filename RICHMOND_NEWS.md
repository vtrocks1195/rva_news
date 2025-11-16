# Richmond News Aggregator

Automatically create daily news videos for Richmond, VA.

## Overview

This system scrapes multiple Richmond news sources, generates a professional 60-90 second news script, converts it to audio using text-to-speech, and creates a shareable video file.

**Features:**
- 📰 Scrapes 4+ Richmond news sources (Times-Dispatch, CBS 6, NBC12, r/rva)
- 🌤️ Fetches current Richmond weather
- 🎙️ Professional news anchor voice (ElevenLabs TTS)
- 🎬 Automated video generation
- 💾 Saves all intermediate files (JSON, script, audio, video)

## Quick Start

### 1. Installation

```bash
# Clone or download the repository
cd rva_news

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
```

### 2. Get API Keys

#### OpenWeather API (FREE - for weather data)
1. Sign up at https://openweathermap.org/api
2. Get your free API key
3. Add to `.env`: `OPENWEATHER_API_KEY=your_key_here`

#### ElevenLabs API (for professional TTS)
1. Sign up at https://elevenlabs.io
2. Get your API key (free tier available)
3. Add to `.env`: `ELEVENLABS_API_KEY=your_key_here`

### 3. Run the Pipeline

```bash
# Full pipeline (scrape → script → audio → video)
python src/main.py --mode news --location richmond

# Output: output/richmond_news_2025-11-16.mp4
```

## Usage

### Full News Video Pipeline
```bash
python src/main.py --mode news --location richmond
```

This will:
1. Scrape Richmond news sources
2. Generate 60-90 second script
3. Create audio with TTS
4. Generate final video
5. Save to `output/richmond_news_[date].mp4`

### Scrape News Only
```bash
python src/main.py --mode scrape
# Output: output/richmond_news_[date].json
```

### Generate Script Only
```bash
python src/main.py --mode script
# Uses existing JSON from scrape
# Output: output/richmond_news_script_[date].txt
```

### Test Everything
```bash
python src/main.py --mode test
# Runs full pipeline and validates all components
```

## Manual Testing

### Test Individual Components

```bash
# Test news scraper
python src/richmond_news_scraper.py

# Test script generator
python src/news_script_generator.py --test

# Test TTS
python src/tts_generator.py

# Test video generation
python src/video_generator.py

# Run full test suite
python test_richmond_news.py
```

## Script Format

The generated script follows this structure:

```
Good morning Richmond! Here's what's happening today, [Date].

Breaking news: [top story summary - 15 seconds]

Around town:
- [local story 1 - one sentence]
- [local story 2 - one sentence]
- [local story 3 - one sentence]

Weather: [temperature and conditions]

That's your Richmond in 60! Follow for tomorrow's update.
```

**Target:** 200-250 words (60-90 seconds when spoken)

## Configuration

Edit `src/config.py` to customize:

```python
# News sources
RICHMOND_NEWS_SOURCES = {
    'times_dispatch': 'https://richmond.com/news/',
    'cbs6': 'https://www.wtvr.com/news/local-news',
    'nbc12': 'https://www.nbc12.com/',
    'reddit': 'rva'
}

# Video settings
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
VIDEO_FPS = 30

# Script settings
NEWS_SCRIPT_WORD_COUNT = (200, 250)  # Min, Max

# Voice settings
NEWS_VOICE_ID = 'onwK4e9ZLuTAKqWW03F9'  # ElevenLabs voice ID
```

## Output Files

All files are saved to the `output/` directory:

```
output/
├── richmond_news_2025-11-16.json          # Raw news data
├── richmond_news_script_2025-11-16.txt    # Generated script
├── richmond_news_audio_2025-11-16.mp3     # TTS audio
└── richmond_news_2025-11-16.mp4           # Final video ⭐
```

## Troubleshooting

### "No ElevenLabs API key found"
- Add your API key to `.env` file
- Get free key at https://elevenlabs.io

### "MoviePy not installed"
```bash
pip install moviepy
```

### "No news stories found"
- Check internet connection
- News sites may have changed their HTML structure
- Check `src/richmond_news_scraper.py` for updates

### "Script is too short/long"
- Script generator auto-adjusts based on available stories
- Typical range: 200-250 words (60-90 seconds)
- Edit `src/news_script_generator.py` to customize

### Scraper fails for specific source
- System gracefully handles failures
- Will continue with other sources
- Check rate limiting (adjust `RATE_LIMIT_DELAY` in config)

## Customization

### Change TTS Voice

1. List available voices:
```bash
python src/tts_generator.py --list-voices
```

2. Update `src/config.py`:
```python
NEWS_VOICE_ID = 'your_voice_id_here'
```

### Add New News Source

Edit `src/richmond_news_scraper.py`:

```python
def scrape_new_source(self) -> List[Dict]:
    """Scrape new news source"""
    stories = []
    # Your scraping logic here
    return stories

# Add to aggregate_news():
all_stories.extend(self.scrape_new_source())
```

### Customize Video Background

Edit `src/video_generator.py`:

```python
# Change background color
self.bg_color = (20, 30, 50)  # RGB

# Add images/logos
# Use moviepy's ImageClip to add graphics
```

## Automation (Future)

To automate daily video creation:

### Using Cron (Linux/Mac)
```bash
# Edit crontab
crontab -e

# Add daily job at 6 AM
0 6 * * * cd /path/to/rva_news && python src/main.py --mode news
```

### Using Task Scheduler (Windows)
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at 6:00 AM
4. Action: Start a program
5. Program: `python`
6. Arguments: `src/main.py --mode news`
7. Start in: `C:\path\to\rva_news`

## Best Practices

1. **Run daily in the morning** (6-8 AM) for fresh news
2. **Review script before posting** - automated content should be checked
3. **Save API quota** - ElevenLabs free tier has limits
4. **Respect robots.txt** - scraper includes rate limiting
5. **Monitor for source changes** - news sites may update HTML structure

## API Usage & Costs

### OpenWeather API (FREE)
- 1,000 calls/day on free tier
- 1 call per video = 30 calls/month
- Well within free limits ✓

### ElevenLabs TTS
- Free tier: 10,000 characters/month
- Average script: ~1,200 characters
- ~8 videos/month on free tier
- Paid plans available for daily use

## Project Structure

```
rva_news/
├── src/
│   ├── config.py                    # Configuration settings
│   ├── richmond_news_scraper.py     # News scraping logic
│   ├── news_script_generator.py     # Script formatting
│   ├── tts_generator.py             # Text-to-speech (ElevenLabs)
│   ├── video_generator.py           # Video creation (MoviePy)
│   └── main.py                      # Main entry point
├── output/                          # Generated files
├── test_richmond_news.py            # Test suite
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template
└── RICHMOND_NEWS.md                 # This file
```

## Contributing

To add features or fix bugs:

1. Test your changes: `python test_richmond_news.py`
2. Update documentation if needed
3. Ensure all components still work together

## Support

For issues or questions:
- Check this documentation
- Review error messages in console
- Test individual components
- Check API key validity

## License

MIT License - Free to use and modify

---

**Ready to create your first Richmond news video?**

```bash
python src/main.py --mode news --location richmond
```

🎬 Happy broadcasting! 🏙️
