# 🏙️ Richmond News Aggregator

**Automated daily news video creator for Richmond, VA**

Generate professional 60-90 second news videos automatically by scraping local Richmond news sources.

![Status](https://img.shields.io/badge/status-ready-green)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-blue)

## 🎯 What It Does

1. **Scrapes** Richmond Times-Dispatch, CBS 6, NBC12, and r/rva
2. **Selects** top 3-5 stories
3. **Generates** a natural 60-90 second news script
4. **Creates** professional audio using ElevenLabs TTS
5. **Produces** a shareable MP4 video file

**Perfect for:** Content creators, local news enthusiasts, social media managers

## ⚡ Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up API keys (see .env.example)
cp .env.example .env
# Edit .env with your API keys

# Create your first video!
python src/main.py --mode news --location richmond
```

**Output:** `output/richmond_news_2025-11-16.mp4` ✅

## 📋 Requirements

- Python 3.8+
- OpenWeather API key (FREE) - [Get it here](https://openweathermap.org/api)
- ElevenLabs API key (FREE tier available) - [Get it here](https://elevenlabs.io)

## 📖 Documentation

**Full documentation:** See [RICHMOND_NEWS.md](RICHMOND_NEWS.md)

### Key Commands

```bash
# Full pipeline (recommended)
python src/main.py --mode news --location richmond

# Scrape news only
python src/main.py --mode scrape

# Generate script only
python src/main.py --mode script

# Run tests
python test_richmond_news.py
```

## 📁 Project Structure

```
rva_news/
├── src/
│   ├── richmond_news_scraper.py   # News scraper
│   ├── news_script_generator.py   # Script formatter
│   ├── tts_generator.py           # Text-to-speech
│   ├── video_generator.py         # Video creator
│   ├── main.py                    # Main entry
│   └── config.py                  # Settings
├── output/                        # Generated videos
├── test_richmond_news.py          # Test suite
└── RICHMOND_NEWS.md               # Full docs
```

## 🎬 Example Output

**Script Format:**
```
Good morning Richmond! Here's what's happening today, November 16th, 2025.

Breaking news: [Top story summary]

Around town:
- [Local story 1]
- [Local story 2]
- [Local story 3]

Weather: High of 72 degrees with partly cloudy skies.

That's your Richmond in 60! Follow for tomorrow's update.
```

**Video:** 1920x1080, professional news anchor voice, ready to upload

## 🔧 Configuration

Edit `src/config.py` to customize:
- News sources
- Video dimensions
- TTS voice
- Script length
- Background colors

## 🧪 Testing

```bash
# Run full test suite
python test_richmond_news.py

# Test individual components
python src/richmond_news_scraper.py
python src/news_script_generator.py --test
python src/tts_generator.py
python src/video_generator.py
```

## 📊 API Usage

- **OpenWeather:** 1 call/day (free tier: 1,000/day) ✅
- **ElevenLabs:** ~1,200 chars/video (free tier: 10,000/month) ✅

## 🚀 Next Steps

1. ✅ Install and test
2. ✅ Generate first video
3. ✅ Review and customize
4. 📅 Set up automation (cron/Task Scheduler)
5. 📱 Share on social media!

## 🤝 Contributing

Contributions welcome! Test changes with `test_richmond_news.py` before submitting.

## 📄 License

MIT License - Free to use and modify

## 🆘 Support

- **Documentation:** [RICHMOND_NEWS.md](RICHMOND_NEWS.md)
- **Issues:** Check error messages and test suite
- **API Keys:** Verify in `.env` file

---

**Made with ❤️ for Richmond, VA**

Start creating your daily news videos today! 🎥
