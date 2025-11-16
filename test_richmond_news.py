"""
Test script for Richmond News Aggregator
Tests all components of the pipeline
"""
import sys
import os
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        import config
        from richmond_news_scraper import RichmondNewsScraper
        from news_script_generator import NewsScriptGenerator
        from tts_generator import TTSGenerator
        from video_generator import VideoGenerator
        print("  ✓ All modules imported successfully\n")
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}\n")
        return False

def test_configuration():
    """Test configuration settings"""
    print("Testing configuration...")
    try:
        import config

        print(f"  ✓ News sources configured: {len(config.RICHMOND_NEWS_SOURCES)}")
        print(f"  ✓ Video dimensions: {config.VIDEO_WIDTH}x{config.VIDEO_HEIGHT}")
        print(f"  ✓ Target script words: {config.NEWS_SCRIPT_WORD_COUNT[0]}-{config.NEWS_SCRIPT_WORD_COUNT[1]}")

        # Check API keys
        if config.OPENWEATHER_API_KEY:
            print(f"  ✓ OpenWeather API key found")
        else:
            print(f"  ⚠️  OpenWeather API key not found (weather will use fallback)")

        if config.ELEVENLABS_API_KEY:
            print(f"  ✓ ElevenLabs API key found")
        else:
            print(f"  ⚠️  ElevenLabs API key not found (TTS will fail)")

        print()
        return True
    except Exception as e:
        print(f"  ✗ Configuration error: {e}\n")
        return False

def test_news_scraper():
    """Test news scraping functionality"""
    print("Testing news scraper...")
    try:
        from richmond_news_scraper import RichmondNewsScraper

        scraper = RichmondNewsScraper()

        # Test individual scrapers
        print("  Testing individual scrapers:")

        # Times-Dispatch
        stories_td = scraper.scrape_times_dispatch()
        print(f"    ✓ Times-Dispatch: {len(stories_td)} stories")

        # CBS 6
        stories_cbs = scraper.scrape_cbs6()
        print(f"    ✓ CBS 6: {len(stories_cbs)} stories")

        # NBC12
        stories_nbc = scraper.scrape_nbc12()
        print(f"    ✓ NBC12: {len(stories_nbc)} stories")

        # Reddit
        stories_reddit = scraper.scrape_reddit_rva()
        print(f"    ✓ Reddit r/rva: {len(stories_reddit)} posts")

        # Weather
        weather = scraper.get_weather()
        if weather:
            print(f"    ✓ Weather: {weather['condition']}, {weather['high']}°F")
        else:
            print(f"    ⚠️  Weather: Using fallback data")

        # Full aggregation
        print("\n  Testing full aggregation:")
        news_data = scraper.aggregate_news()

        print(f"    ✓ Top story: {news_data['top_story']['headline'][:50]}...")
        print(f"    ✓ Local stories: {len(news_data['local_stories'])}")
        print(f"    ✓ Weather included: {news_data['weather']['condition']}")

        print()
        return True

    except Exception as e:
        print(f"  ✗ Scraper error: {e}\n")
        import traceback
        traceback.print_exc()
        return False

def test_script_generator():
    """Test script generation"""
    print("Testing script generator...")
    try:
        from news_script_generator import NewsScriptGenerator

        generator = NewsScriptGenerator()

        # Sample news data
        test_data = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'top_story': {
                'headline': 'Test Breaking News Story',
                'summary': 'This is a test summary of the breaking news story.',
                'source': 'Test Source',
                'url': 'https://example.com'
            },
            'local_stories': [
                {'headline': 'Local Story 1', 'summary': 'Summary 1', 'source': 'Source 1'},
                {'headline': 'Local Story 2', 'summary': 'Summary 2', 'source': 'Source 2'},
                {'headline': 'Local Story 3', 'summary': 'Summary 3', 'source': 'Source 3'},
            ],
            'weather': {
                'high': 75,
                'low': 60,
                'condition': 'Sunny',
                'description': 'sunny',
                'precipitation_chance': 10
            }
        }

        script = generator.generate_script(test_data)

        word_count = len(script.split())
        print(f"  ✓ Script generated: {word_count} words")

        if 150 <= word_count <= 300:
            print(f"  ✓ Word count in acceptable range")
        else:
            print(f"  ⚠️  Word count outside typical range (150-300)")

        # Check for key components
        if "Good morning Richmond" in script:
            print(f"  ✓ Intro present")
        if "Breaking" in script or "news" in script.lower():
            print(f"  ✓ Breaking news section present")
        if "Weather" in script:
            print(f"  ✓ Weather section present")
        if "Richmond in 60" in script:
            print(f"  ✓ Outro present")

        print()
        return True

    except Exception as e:
        print(f"  ✗ Script generator error: {e}\n")
        import traceback
        traceback.print_exc()
        return False

def test_tts():
    """Test TTS generation (requires API key)"""
    print("Testing TTS generator...")
    try:
        from tts_generator import TTSGenerator
        import config

        if not config.ELEVENLABS_API_KEY:
            print("  ⚠️  ElevenLabs API key not found - skipping TTS test")
            print("     (This is optional for testing)\n")
            return True

        tts = TTSGenerator()

        test_text = "This is a test of the Richmond News text to speech system."
        output_file = "output/test_tts.mp3"

        # Ensure output dir exists
        Path("output").mkdir(exist_ok=True)

        success = tts.generate_audio(test_text, output_file)

        if success and os.path.exists(output_file):
            file_size = os.path.getsize(output_file) / 1024
            print(f"  ✓ TTS audio generated: {file_size:.1f} KB")
            print()
            return True
        else:
            print(f"  ✗ TTS generation failed\n")
            return False

    except Exception as e:
        print(f"  ✗ TTS error: {e}\n")
        return False

def test_video_generator():
    """Test video generation (requires moviepy)"""
    print("Testing video generator...")
    try:
        from video_generator import VideoGenerator, MOVIEPY_AVAILABLE

        if not MOVIEPY_AVAILABLE:
            print("  ⚠️  MoviePy not installed - skipping video test")
            print("     Install with: pip install moviepy\n")
            return True

        # Check if test audio exists
        test_audio = "output/test_tts.mp3"
        if not os.path.exists(test_audio):
            print("  ⚠️  Test audio file not found - skipping video test")
            print("     Run TTS test first to generate audio\n")
            return True

        video_gen = VideoGenerator()
        output_file = "output/test_video.mp4"

        print("  (Video rendering may take 30-60 seconds...)")
        success = video_gen.create_news_video(
            audio_file=test_audio,
            output_file=output_file,
            title="Test News Video"
        )

        if success and os.path.exists(output_file):
            file_size = os.path.getsize(output_file) / (1024 * 1024)
            print(f"  ✓ Video generated: {file_size:.1f} MB")
            print()
            return True
        else:
            print(f"  ✗ Video generation failed\n")
            return False

    except Exception as e:
        print(f"  ✗ Video generator error: {e}\n")
        import traceback
        traceback.print_exc()
        return False

def test_full_pipeline():
    """Test complete pipeline"""
    print("Testing full pipeline integration...")
    try:
        from main import RichmondNewsAggregator

        aggregator = RichmondNewsAggregator()

        print("  Running complete news aggregation pipeline...")
        print("  (This will take several minutes)\n")

        success = aggregator.run_full_pipeline(save_intermediate=True)

        if success:
            print("  ✓ Full pipeline executed successfully\n")
            return True
        else:
            print("  ✗ Pipeline failed\n")
            return False

    except Exception as e:
        print(f"  ✗ Pipeline error: {e}\n")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("="*70)
    print("RICHMOND NEWS AGGREGATOR - TEST SUITE")
    print("="*70 + "\n")

    results = {}

    # Run tests
    results['imports'] = test_imports()
    results['config'] = test_configuration()
    results['scraper'] = test_news_scraper()
    results['script'] = test_script_generator()
    results['tts'] = test_tts()
    results['video'] = test_video_generator()

    # Optional: Full pipeline test
    print("\n" + "="*70)
    run_full = input("Run full pipeline test? (takes 2-3 minutes) [y/N]: ")
    if run_full.lower() == 'y':
        results['pipeline'] = test_full_pipeline()
    else:
        print("Skipping full pipeline test.\n")

    # Summary
    print("="*70)
    print("TEST SUMMARY")
    print("="*70)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name.upper():20s} {status}")

    print("-"*70)
    print(f"Results: {passed}/{total} tests passed\n")

    if passed == total:
        print("🎉 All tests passed! System is ready to use.\n")
        return 0
    else:
        print("⚠️  Some tests failed. Check errors above.\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
