"""
Richmond News Aggregator - Main Entry Point
Orchestrates news scraping, script generation, TTS, and video creation
"""
import argparse
import sys
import os
from datetime import datetime
from pathlib import Path
import json

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from richmond_news_scraper import RichmondNewsScraper
from news_script_generator import NewsScriptGenerator
from tts_generator import TTSGenerator
from video_generator import VideoGenerator
import config

class RichmondNewsAggregator:
    def __init__(self):
        self.scraper = RichmondNewsScraper()
        self.script_generator = NewsScriptGenerator()
        self.tts = TTSGenerator()
        self.video_gen = VideoGenerator()
        self.date_str = datetime.now().strftime('%Y-%m-%d')

    def run_full_pipeline(self, save_intermediate: bool = True) -> bool:
        """
        Run the complete news aggregation pipeline

        Args:
            save_intermediate: Whether to save intermediate files (JSON, script, audio)

        Returns:
            bool: True if successful, False otherwise
        """
        print("\n" + "="*70)
        print("🏙️  RICHMOND NEWS AGGREGATOR")
        print("="*70 + "\n")

        # Ensure output directory exists
        Path(config.OUTPUT_DIR).mkdir(exist_ok=True)

        # Step 1: Scrape news
        print("STEP 1: Scraping News Sources")
        print("-" * 70)
        news_data = self.scraper.aggregate_news()

        if save_intermediate:
            news_file = f"{config.OUTPUT_DIR}/richmond_news_{self.date_str}.json"
            with open(news_file, 'w') as f:
                json.dump(news_data, f, indent=2)
            print(f"\n💾 News data saved: {news_file}")

        # Step 2: Generate script
        print("\n" + "="*70)
        print("STEP 2: Generating News Script")
        print("-" * 70)
        script = self.script_generator.generate_script(news_data)

        print("\nGenerated Script:")
        print("-" * 70)
        print(script)
        print("-" * 70)

        if save_intermediate:
            script_file = f"{config.OUTPUT_DIR}/richmond_news_script_{self.date_str}.txt"
            self.script_generator.save_script(script, script_file)

        # Step 3: Generate audio (TTS)
        print("\n" + "="*70)
        print("STEP 3: Generating Audio (Text-to-Speech)")
        print("-" * 70)

        audio_file = f"{config.OUTPUT_DIR}/richmond_news_audio_{self.date_str}.mp3"
        audio_success = self.tts.generate_audio(script, audio_file)

        if not audio_success:
            print("\n❌ Failed to generate audio. Cannot proceed to video creation.")
            return False

        # Step 4: Create video
        print("\n" + "="*70)
        print("STEP 4: Creating Video")
        print("-" * 70)

        video_file = f"{config.OUTPUT_DIR}/richmond_news_{self.date_str}.mp4"
        video_success = self.video_gen.create_news_video(
            audio_file=audio_file,
            output_file=video_file,
            title="Richmond News Today"
        )

        if not video_success:
            print("\n❌ Failed to create video.")
            return False

        # Success!
        print("\n" + "="*70)
        print("✅ PIPELINE COMPLETE!")
        print("="*70)
        print(f"\n📹 Final Video: {video_file}")
        print(f"📊 News Data: {config.OUTPUT_DIR}/richmond_news_{self.date_str}.json")
        print(f"📝 Script: {config.OUTPUT_DIR}/richmond_news_script_{self.date_str}.txt")
        print(f"🎙️  Audio: {audio_file}")
        print("\nReady for manual upload! 🚀\n")

        return True

    def scrape_only(self) -> dict:
        """Run scraper only and return data"""
        print("Running news scraper only...\n")
        news_data = self.scraper.aggregate_news()

        # Save to file
        Path(config.OUTPUT_DIR).mkdir(exist_ok=True)
        output_file = f"{config.OUTPUT_DIR}/richmond_news_{self.date_str}.json"

        with open(output_file, 'w') as f:
            json.dump(news_data, f, indent=2)

        print(f"\n✅ News data saved to: {output_file}")
        return news_data

    def generate_script_only(self, news_file: str = None) -> str:
        """Generate script from existing news data"""
        print("Generating script only...\n")

        if news_file and os.path.exists(news_file):
            with open(news_file, 'r') as f:
                news_data = json.load(f)
        else:
            # Look for today's news file
            default_file = f"{config.OUTPUT_DIR}/richmond_news_{self.date_str}.json"
            if os.path.exists(default_file):
                with open(default_file, 'r') as f:
                    news_data = json.load(f)
            else:
                print(f"❌ No news data found. Run with --mode scrape first.")
                return ""

        script = self.script_generator.generate_script(news_data)

        # Save script
        Path(config.OUTPUT_DIR).mkdir(exist_ok=True)
        output_file = f"{config.OUTPUT_DIR}/richmond_news_script_{self.date_str}.txt"

        with open(output_file, 'w') as f:
            f.write(script)

        print(f"\n✅ Script saved to: {output_file}")
        print("\nScript Preview:")
        print("-" * 70)
        print(script)
        print("-" * 70)

        return script

def main():
    parser = argparse.ArgumentParser(
        description='Richmond News Aggregator - Create daily news videos'
    )

    parser.add_argument(
        '--mode',
        type=str,
        default='news',
        choices=['news', 'scrape', 'script', 'test'],
        help='Operating mode: news (full pipeline), scrape (scrape only), script (script only), test (run tests)'
    )

    parser.add_argument(
        '--location',
        type=str,
        default='richmond',
        help='Location for news (currently only richmond supported)'
    )

    parser.add_argument(
        '--input',
        type=str,
        help='Input file for script mode (JSON news data)'
    )

    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Don\'t save intermediate files (JSON, script, audio)'
    )

    args = parser.parse_args()

    # Validate location
    if args.location.lower() != 'richmond':
        print(f"⚠️  Location '{args.location}' not supported yet. Using Richmond, VA.")

    # Create aggregator instance
    aggregator = RichmondNewsAggregator()

    # Run based on mode
    if args.mode == 'news':
        # Full pipeline
        success = aggregator.run_full_pipeline(save_intermediate=not args.no_save)
        sys.exit(0 if success else 1)

    elif args.mode == 'scrape':
        # Scrape only
        aggregator.scrape_only()
        sys.exit(0)

    elif args.mode == 'script':
        # Generate script only
        aggregator.generate_script_only(news_file=args.input)
        sys.exit(0)

    elif args.mode == 'test':
        # Run tests
        print("Running system tests...\n")
        print("This will test:")
        print("1. Configuration loading")
        print("2. News scraper")
        print("3. Script generator")
        print("4. TTS (if API key available)")
        print("5. Video generation (if moviepy available)")
        print("\nStarting tests...\n")

        # Test 1: Configuration
        print("✓ Configuration loaded")
        print(f"  - News sources: {len(config.RICHMOND_NEWS_SOURCES)}")
        print(f"  - OpenWeather API: {'✓' if config.OPENWEATHER_API_KEY else '✗'}")
        print(f"  - ElevenLabs API: {'✓' if config.ELEVENLABS_API_KEY else '✗'}")

        # Test 2-3: Scrape and script
        print("\n📰 Testing news scraper and script generator...")
        success = aggregator.run_full_pipeline(save_intermediate=True)

        if success:
            print("\n✅ All tests passed!")
        else:
            print("\n⚠️  Some tests failed. Check errors above.")

        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
