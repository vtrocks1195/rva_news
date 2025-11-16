"""
News Script Generator
Converts aggregated news data into a natural, conversational 60-90 second script
"""
import json
from datetime import datetime
from typing import Dict
import config

class NewsScriptGenerator:
    def __init__(self):
        self.target_words = config.NEWS_SCRIPT_WORD_COUNT

    def format_date(self, date_str: str) -> str:
        """Format date for natural speech (e.g., 'November 16th, 2025')"""
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        day = date_obj.day
        suffix = 'th' if 11 <= day <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(day % 10, 'th')
        return date_obj.strftime(f'%B {day}{suffix}, %Y')

    def clean_text_for_tts(self, text: str) -> str:
        """Clean text for TTS - remove emojis, special chars, etc."""
        # Remove common problematic characters
        text = text.replace('—', '-')
        text = text.replace(''', "'")
        text = text.replace('"', '"')
        text = text.replace('"', '"')
        text = text.replace('…', '...')

        # Remove any remaining emojis (basic cleanup)
        # Keep alphanumeric, punctuation, spaces
        cleaned = ''.join(char for char in text if ord(char) < 128 or char.isspace())

        return cleaned.strip()

    def summarize_story(self, story: Dict, max_words: int = 25) -> str:
        """Create a concise summary for a story"""
        summary = story.get('summary', story.get('headline', ''))

        # If summary is too long, truncate intelligently
        words = summary.split()
        if len(words) > max_words:
            summary = ' '.join(words[:max_words]) + '...'

        return self.clean_text_for_tts(summary)

    def generate_weather_sentence(self, weather: Dict) -> str:
        """Generate natural weather sentence"""
        high = weather.get('high', 70)
        condition = weather.get('description', weather.get('condition', 'partly cloudy'))
        precip = weather.get('precipitation_chance', 0)

        # Base weather statement
        weather_text = f"Expect a high of {high} degrees with {condition}"

        # Add precipitation if significant
        if precip > 30:
            weather_text += f", and a {precip} percent chance of rain"

        weather_text += "."

        return weather_text

    def generate_script(self, news_data: Dict) -> str:
        """Generate complete news script from aggregated data"""

        date = news_data.get('date', datetime.now().strftime('%Y-%m-%d'))
        formatted_date = self.format_date(date)

        top_story = news_data.get('top_story', {})
        local_stories = news_data.get('local_stories', [])
        weather = news_data.get('weather', {})

        # Build script sections
        script_parts = []

        # INTRO (5-10 seconds)
        intro = f"Good morning Richmond! Here's what's happening today, {formatted_date}."
        script_parts.append(intro)

        # BREAKING NEWS / TOP STORY (15-20 seconds)
        if top_story:
            top_headline = self.clean_text_for_tts(top_story.get('headline', ''))
            top_summary = self.summarize_story(top_story, max_words=30)

            breaking = f"Breaking news: {top_summary}"
            script_parts.append(breaking)

        # AROUND TOWN (30-40 seconds)
        if local_stories:
            script_parts.append("Around town:")

            # Include 2-3 stories for timing
            for story in local_stories[:3]:
                headline = self.clean_text_for_tts(story.get('headline', ''))
                # Make it concise - just the headline or very short summary
                story_text = self.summarize_story(story, max_words=15)
                script_parts.append(f"{story_text}")

        # WEATHER (10 seconds)
        weather_sentence = self.generate_weather_sentence(weather)
        script_parts.append(f"Weather: {weather_sentence}")

        # OUTRO (5 seconds)
        outro = "That's your Richmond in 60! Follow for tomorrow's update."
        script_parts.append(outro)

        # Combine all parts
        full_script = '\n\n'.join(script_parts)

        # Verify word count
        word_count = len(full_script.split())
        print(f"\n📝 Script generated: {word_count} words")

        if word_count < self.target_words[0]:
            print(f"   ⚠️ Script is short ({word_count} words, target {self.target_words[0]}-{self.target_words[1]})")
        elif word_count > self.target_words[1]:
            print(f"   ⚠️ Script is long ({word_count} words, target {self.target_words[0]}-{self.target_words[1]})")
        else:
            print(f"   ✓ Script length is good ({self.target_words[0]}-{self.target_words[1]} words)")

        return full_script

    def save_script(self, script: str, filename: str):
        """Save script to file"""
        with open(filename, 'w') as f:
            f.write(script)
        print(f"💾 Script saved to: {filename}")

def main():
    """Test script generator"""
    import sys

    # Sample test data
    test_data = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'top_story': {
            'headline': 'Major Development Planned for Downtown Richmond',
            'summary': 'City council approved a major mixed-use development project in downtown Richmond that will bring new apartments, retail space, and a public park to the area.',
            'source': 'Richmond Times-Dispatch',
            'url': 'https://richmond.com/news/test'
        },
        'local_stories': [
            {
                'headline': 'Richmond Public Schools Announces New STEM Initiative',
                'summary': 'RPS launches new science and technology programs across elementary schools.',
                'source': 'NBC12'
            },
            {
                'headline': 'Local Restaurant Week Returns Next Month',
                'summary': 'Over 50 Richmond restaurants will participate in the annual dining event.',
                'source': 'CBS 6 Richmond'
            },
            {
                'headline': 'VCU Receives Grant for Medical Research',
                'summary': 'Virginia Commonwealth University awarded 5 million dollars for cancer research.',
                'source': 'Richmond Times-Dispatch'
            }
        ],
        'weather': {
            'high': 72,
            'low': 55,
            'condition': 'Partly Cloudy',
            'description': 'partly cloudy skies',
            'precipitation_chance': 20
        }
    }

    generator = NewsScriptGenerator()

    # Check if using test data or loading from file
    if '--test' in sys.argv:
        print("🧪 Using test data...\n")
        news_data = test_data
    else:
        # Try to load latest news JSON
        try:
            date_str = datetime.now().strftime('%Y-%m-%d')
            input_file = f"output/richmond_news_{date_str}.json"
            print(f"📂 Loading news data from {input_file}...\n")

            with open(input_file, 'r') as f:
                news_data = json.load(f)
        except FileNotFoundError:
            print("⚠️  No news data found, using test data...\n")
            news_data = test_data

    # Generate script
    script = generator.generate_script(news_data)

    # Display script
    print("\n" + "="*60)
    print("GENERATED SCRIPT")
    print("="*60)
    print(script)
    print("="*60 + "\n")

    # Save script
    date_str = news_data.get('date', datetime.now().strftime('%Y-%m-%d'))
    output_file = f"output/richmond_news_script_{date_str}.txt"
    generator.save_script(script, output_file)

if __name__ == "__main__":
    main()
