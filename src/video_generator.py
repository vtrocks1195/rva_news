"""
Video Generator
Creates news video from audio file with professional background
"""
import os
from pathlib import Path
from datetime import datetime
try:
    from moviepy.editor import (
        AudioFileClip,
        ColorClip,
        CompositeVideoClip,
        TextClip,
        concatenate_videoclips
    )
    from moviepy.video.fx import fadein, fadeout
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("⚠️  MoviePy not installed. Install with: pip install moviepy")

import config

class VideoGenerator:
    def __init__(self):
        self.width = config.VIDEO_WIDTH
        self.height = config.VIDEO_HEIGHT
        self.fps = config.VIDEO_FPS
        self.bg_color = config.VIDEO_BACKGROUND_COLOR

    def create_news_video(self, audio_file: str, output_file: str, title: str = "Richmond News") -> bool:
        """
        Create a news video with audio and visual background

        Args:
            audio_file: Path to audio file (MP3)
            output_file: Path to save video file (MP4)
            title: Title to display on video

        Returns:
            bool: True if successful, False otherwise
        """
        if not MOVIEPY_AVAILABLE:
            print("❌ MoviePy is required for video generation")
            print("   Install with: pip install moviepy")
            return False

        if not os.path.exists(audio_file):
            print(f"❌ Audio file not found: {audio_file}")
            return False

        print(f"🎬 Creating video...")
        print(f"   Audio: {audio_file}")
        print(f"   Output: {output_file}")

        try:
            # Load audio
            audio = AudioFileClip(audio_file)
            duration = audio.duration
            print(f"   ⏱️  Duration: {duration:.1f} seconds")

            # Create background clip (dark blue/news background)
            background = ColorClip(
                size=(self.width, self.height),
                color=self.bg_color,
                duration=duration
            )

            # Create title text
            title_text = TextClip(
                title,
                fontsize=80,
                color='white',
                font='Arial-Bold',
                size=(self.width - 100, None),
                method='caption',
                align='center'
            ).set_duration(duration).set_position(('center', 100))

            # Create date text
            date_str = datetime.now().strftime('%B %d, %Y')
            date_text = TextClip(
                date_str,
                fontsize=40,
                color='lightgray',
                font='Arial',
                size=(self.width - 100, None),
                method='caption',
                align='center'
            ).set_duration(duration).set_position(('center', 200))

            # Create branding/footer
            footer_text = TextClip(
                "Richmond in 60",
                fontsize=35,
                color='white',
                font='Arial-Bold'
            ).set_duration(duration).set_position(('center', self.height - 100))

            # Composite all elements
            video = CompositeVideoClip([
                background,
                title_text,
                date_text,
                footer_text
            ])

            # Add audio
            video = video.set_audio(audio)

            # Add fade in/out effects
            video = fadein(video, duration=0.5)
            video = fadeout(video, duration=0.5)

            # Write video file
            print(f"   🎬 Rendering video (this may take a minute)...")
            video.write_videofile(
                output_file,
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                logger=None  # Suppress moviepy progress bars
            )

            # Cleanup
            audio.close()
            video.close()

            # Get file size
            file_size = Path(output_file).stat().st_size / (1024 * 1024)  # MB
            print(f"   ✅ Video created successfully")
            print(f"   💾 File size: {file_size:.1f} MB")

            return True

        except Exception as e:
            print(f"   ❌ Error creating video: {e}")
            return False

    def create_simple_video(self, audio_file: str, output_file: str) -> bool:
        """
        Create a simple video with just background and audio (faster rendering)

        Args:
            audio_file: Path to audio file
            output_file: Path to save video file

        Returns:
            bool: True if successful
        """
        if not MOVIEPY_AVAILABLE:
            return False

        try:
            audio = AudioFileClip(audio_file)
            duration = audio.duration

            # Simple background only
            video = ColorClip(
                size=(self.width, self.height),
                color=self.bg_color,
                duration=duration
            ).set_audio(audio)

            video.write_videofile(
                output_file,
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                logger=None
            )

            audio.close()
            video.close()

            return True

        except Exception as e:
            print(f"❌ Error: {e}")
            return False

def main():
    """Test video generator"""
    import sys

    if not MOVIEPY_AVAILABLE:
        print("❌ MoviePy is not installed")
        print("   Install with: pip install moviepy")
        return

    # Check if test audio file exists
    test_audio = "output/test_news_audio.mp3"

    if not os.path.exists(test_audio):
        print(f"❌ Test audio file not found: {test_audio}")
        print("   Run tts_generator.py first to generate test audio")
        return

    generator = VideoGenerator()

    output_video = "output/test_news_video.mp4"
    print("🧪 Testing video generation...\n")

    success = generator.create_news_video(
        audio_file=test_audio,
        output_file=output_video,
        title="Richmond News Today"
    )

    if success:
        print("\n✅ Video test successful!")
        print(f"   Video saved: {output_video}")
    else:
        print("\n❌ Video test failed")

if __name__ == "__main__":
    main()
