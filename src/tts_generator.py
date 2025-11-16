"""
Text-to-Speech Generator using ElevenLabs API
Converts news scripts into natural-sounding audio
"""
import requests
import config
from pathlib import Path

class TTSGenerator:
    def __init__(self, voice_id: str = None):
        self.api_key = config.ELEVENLABS_API_KEY
        self.voice_id = voice_id or config.NEWS_VOICE_ID
        self.base_url = "https://api.elevenlabs.io/v1"

    def generate_audio(self, text: str, output_file: str) -> bool:
        """
        Generate audio from text using ElevenLabs API

        Args:
            text: The script text to convert to speech
            output_file: Path to save the audio file

        Returns:
            bool: True if successful, False otherwise
        """
        if not self.api_key:
            print("❌ No ElevenLabs API key found in .env file")
            print("   Get your free API key at: https://elevenlabs.io")
            return False

        print(f"🎙️  Generating audio with voice ID: {self.voice_id}...")

        try:
            url = f"{self.base_url}/text-to-speech/{self.voice_id}"

            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }

            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                    "style": 0.0,
                    "use_speaker_boost": True
                }
            }

            response = requests.post(url, json=data, headers=headers, timeout=30)

            if response.status_code == 200:
                # Save audio file
                with open(output_file, 'wb') as f:
                    f.write(response.content)

                print(f"   ✓ Audio generated successfully")
                print(f"   💾 Saved to: {output_file}")

                # Get file size
                file_size = Path(output_file).stat().st_size / 1024  # KB
                print(f"   📊 File size: {file_size:.1f} KB")

                return True
            else:
                print(f"   ❌ API Error (status {response.status_code}): {response.text}")
                return False

        except Exception as e:
            print(f"   ❌ Error generating audio: {e}")
            return False

    def list_available_voices(self):
        """List available ElevenLabs voices"""
        if not self.api_key:
            print("❌ No ElevenLabs API key found")
            return

        try:
            url = f"{self.base_url}/voices"
            headers = {"xi-api-key": self.api_key}

            response = requests.get(url, headers=headers)

            if response.status_code == 200:
                voices = response.json()['voices']
                print("\n🎙️  Available Voices:")
                print("=" * 60)
                for voice in voices:
                    print(f"Name: {voice['name']}")
                    print(f"ID: {voice['voice_id']}")
                    print(f"Category: {voice.get('category', 'N/A')}")
                    print("-" * 60)
            else:
                print(f"❌ Error fetching voices: {response.status_code}")

        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    """Test TTS generator"""
    import sys

    tts = TTSGenerator()

    # Check if user wants to list voices
    if '--list-voices' in sys.argv:
        tts.list_available_voices()
        return

    # Test with sample script
    test_script = """
    Good morning Richmond! Here's what's happening today, November 16th, 2025.

    Breaking news: City council approved a major mixed-use development project in downtown Richmond
    that will bring new apartments, retail space, and a public park to the area.

    Around town:
    Richmond Public Schools launches new science and technology programs across elementary schools.
    Over 50 Richmond restaurants will participate in the annual dining event.
    Virginia Commonwealth University awarded 5 million dollars for cancer research.

    Weather: Expect a high of 72 degrees with partly cloudy skies.

    That's your Richmond in 60! Follow for tomorrow's update.
    """

    output_file = "output/test_news_audio.mp3"
    print("🧪 Testing TTS with sample script...\n")

    success = tts.generate_audio(test_script, output_file)

    if success:
        print("\n✅ TTS test successful!")
        print(f"   Play audio: {output_file}")
    else:
        print("\n❌ TTS test failed")

if __name__ == "__main__":
    main()
