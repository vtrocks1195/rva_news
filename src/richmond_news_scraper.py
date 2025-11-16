"""
Richmond News Scraper
Scrapes multiple Richmond, VA news sources and aggregates top stories
"""
import requests
from bs4 import BeautifulSoup
import praw
import time
from datetime import datetime
import json
import sys
from typing import Dict, List, Optional
import config

class RichmondNewsScraper:
    def __init__(self):
        self.headers = {'User-Agent': config.USER_AGENT}
        self.stories = []

    def scrape_times_dispatch(self) -> List[Dict]:
        """Scrape Richmond Times-Dispatch"""
        print("📰 Scraping Richmond Times-Dispatch...")
        stories = []

        try:
            # Try RSS feed first (more reliable)
            url = "https://richmond.com/search/?f=rss&t=article&c=news*,sports*&l=25&s=start_time&sd=desc"
            response = requests.get(url, headers=self.headers, timeout=config.REQUEST_TIMEOUT)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                items = soup.find_all('item')[:5]  # Get top 5

                for item in items:
                    try:
                        headline = item.find('title').text.strip()
                        description = item.find('description').text.strip() if item.find('description') else ''
                        link = item.find('link').text.strip() if item.find('link') else ''

                        # Clean up description (remove HTML if present)
                        desc_soup = BeautifulSoup(description, 'html.parser')
                        description = desc_soup.get_text().strip()[:200]

                        stories.append({
                            'headline': headline,
                            'summary': description,
                            'source': 'Richmond Times-Dispatch',
                            'url': link
                        })
                    except Exception as e:
                        print(f"  ⚠️ Error parsing item: {e}")
                        continue

                print(f"  ✓ Found {len(stories)} stories from Times-Dispatch")
            else:
                print(f"  ✗ Failed to fetch (status {response.status_code})")

        except Exception as e:
            print(f"  ✗ Error scraping Times-Dispatch: {e}")

        time.sleep(config.RATE_LIMIT_DELAY)
        return stories

    def scrape_cbs6(self) -> List[Dict]:
        """Scrape CBS 6 Richmond"""
        print("📰 Scraping CBS 6 Richmond...")
        stories = []

        try:
            url = "https://www.wtvr.com/news/local-news"
            response = requests.get(url, headers=self.headers, timeout=config.REQUEST_TIMEOUT)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Look for article elements (structure may vary)
                articles = soup.find_all('article', limit=5)

                if not articles:
                    # Try alternative selectors
                    articles = soup.find_all('div', class_='card', limit=5)

                for article in articles:
                    try:
                        # Try to find headline
                        headline_elem = article.find(['h1', 'h2', 'h3', 'h4'])
                        if not headline_elem:
                            continue

                        headline = headline_elem.get_text().strip()

                        # Try to find link
                        link_elem = article.find('a', href=True)
                        link = link_elem['href'] if link_elem else ''
                        if link and not link.startswith('http'):
                            link = f"https://www.wtvr.com{link}"

                        # Try to find summary
                        summary_elem = article.find('p')
                        summary = summary_elem.get_text().strip()[:200] if summary_elem else headline

                        if headline:
                            stories.append({
                                'headline': headline,
                                'summary': summary,
                                'source': 'CBS 6 Richmond',
                                'url': link
                            })
                    except Exception as e:
                        print(f"  ⚠️ Error parsing article: {e}")
                        continue

                print(f"  ✓ Found {len(stories)} stories from CBS 6")
            else:
                print(f"  ✗ Failed to fetch (status {response.status_code})")

        except Exception as e:
            print(f"  ✗ Error scraping CBS 6: {e}")

        time.sleep(config.RATE_LIMIT_DELAY)
        return stories

    def scrape_nbc12(self) -> List[Dict]:
        """Scrape NBC12 Richmond"""
        print("📰 Scraping NBC12...")
        stories = []

        try:
            url = "https://www.nbc12.com/news/"
            response = requests.get(url, headers=self.headers, timeout=config.REQUEST_TIMEOUT)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Look for article elements
                articles = soup.find_all('article', limit=5)

                if not articles:
                    # Try alternative selectors
                    articles = soup.find_all('div', class_=['article', 'story'], limit=5)

                for article in articles:
                    try:
                        headline_elem = article.find(['h1', 'h2', 'h3', 'h4'])
                        if not headline_elem:
                            continue

                        headline = headline_elem.get_text().strip()

                        link_elem = article.find('a', href=True)
                        link = link_elem['href'] if link_elem else ''
                        if link and not link.startswith('http'):
                            link = f"https://www.nbc12.com{link}"

                        summary_elem = article.find('p')
                        summary = summary_elem.get_text().strip()[:200] if summary_elem else headline

                        if headline:
                            stories.append({
                                'headline': headline,
                                'summary': summary,
                                'source': 'NBC12',
                                'url': link
                            })
                    except Exception as e:
                        print(f"  ⚠️ Error parsing article: {e}")
                        continue

                print(f"  ✓ Found {len(stories)} stories from NBC12")
            else:
                print(f"  ✗ Failed to fetch (status {response.status_code})")

        except Exception as e:
            print(f"  ✗ Error scraping NBC12: {e}")

        time.sleep(config.RATE_LIMIT_DELAY)
        return stories

    def scrape_reddit_rva(self) -> List[Dict]:
        """Scrape r/rva subreddit top posts"""
        print("📰 Scraping r/rva subreddit...")
        stories = []

        try:
            # Use Reddit JSON API (no auth required for public posts)
            url = "https://www.reddit.com/r/rva/hot.json?limit=10"
            response = requests.get(url, headers={'User-Agent': config.USER_AGENT}, timeout=config.REQUEST_TIMEOUT)

            if response.status_code == 200:
                data = response.json()
                posts = data['data']['children']

                for post in posts[:5]:
                    try:
                        post_data = post['data']
                        title = post_data.get('title', '')
                        selftext = post_data.get('selftext', '')[:200]
                        url = f"https://reddit.com{post_data.get('permalink', '')}"

                        # Filter out stickied posts and low engagement
                        if post_data.get('stickied') or post_data.get('score', 0) < 10:
                            continue

                        stories.append({
                            'headline': title,
                            'summary': selftext if selftext else title,
                            'source': 'r/rva',
                            'url': url
                        })
                    except Exception as e:
                        print(f"  ⚠️ Error parsing post: {e}")
                        continue

                print(f"  ✓ Found {len(stories)} posts from r/rva")
            else:
                print(f"  ✗ Failed to fetch (status {response.status_code})")

        except Exception as e:
            print(f"  ✗ Error scraping r/rva: {e}")

        time.sleep(config.RATE_LIMIT_DELAY)
        return stories

    def get_weather(self) -> Optional[Dict]:
        """Get Richmond weather from OpenWeather API"""
        print("🌤️  Fetching Richmond weather...")

        if not config.OPENWEATHER_API_KEY:
            print("  ✗ No OpenWeather API key found in .env")
            return None

        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                'lat': config.RICHMOND_COORDS['lat'],
                'lon': config.RICHMOND_COORDS['lon'],
                'appid': config.OPENWEATHER_API_KEY,
                'units': 'imperial'  # Fahrenheit
            }

            response = requests.get(url, params=params, timeout=config.REQUEST_TIMEOUT)

            if response.status_code == 200:
                data = response.json()

                weather = {
                    'high': int(data['main']['temp_max']),
                    'low': int(data['main']['temp_min']),
                    'condition': data['weather'][0]['main'],
                    'description': data['weather'][0]['description'],
                    'precipitation_chance': int(data.get('clouds', {}).get('all', 0))
                }

                print(f"  ✓ Weather: {weather['condition']}, High {weather['high']}°F")
                return weather
            else:
                print(f"  ✗ Failed to fetch weather (status {response.status_code})")
                return None

        except Exception as e:
            print(f"  ✗ Error fetching weather: {e}")
            return None

    def aggregate_news(self) -> Dict:
        """Aggregate news from all sources"""
        print("\n🔍 Starting Richmond news aggregation...\n")

        all_stories = []

        # Scrape all sources
        all_stories.extend(self.scrape_times_dispatch())
        all_stories.extend(self.scrape_cbs6())
        all_stories.extend(self.scrape_nbc12())
        all_stories.extend(self.scrape_reddit_rva())

        # Get weather
        weather = self.get_weather()

        # Select top story and supporting stories
        if len(all_stories) == 0:
            print("\n⚠️  No stories found! Using placeholder content.")
            all_stories = [{
                'headline': 'Richmond News Update',
                'summary': 'Stay tuned for the latest Richmond news.',
                'source': 'Placeholder',
                'url': ''
            }]

        # Prioritize traditional news sources for top story
        traditional_sources = [s for s in all_stories if s['source'] != 'r/rva']
        reddit_sources = [s for s in all_stories if s['source'] == 'r/rva']

        top_story = traditional_sources[0] if traditional_sources else all_stories[0]

        # Get 3-4 additional stories
        remaining = [s for s in all_stories if s != top_story]
        local_stories = remaining[:4]

        result = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'top_story': top_story,
            'local_stories': local_stories,
            'weather': weather or {
                'high': 70,
                'low': 50,
                'condition': 'Partly Cloudy',
                'description': 'partly cloudy',
                'precipitation_chance': 0
            }
        }

        print(f"\n✅ Aggregation complete!")
        print(f"   Top story: {top_story['headline'][:60]}...")
        print(f"   Additional stories: {len(local_stories)}")
        print(f"   Weather: {result['weather']['condition']}\n")

        return result

def main():
    """Run scraper standalone"""
    scraper = RichmondNewsScraper()
    news_data = scraper.aggregate_news()

    # Save to JSON
    output_file = f"output/richmond_news_{news_data['date']}.json"
    with open(output_file, 'w') as f:
        json.dump(news_data, f, indent=2)

    print(f"📁 Saved to: {output_file}")
    print("\nNews Data:")
    print(json.dumps(news_data, indent=2))

if __name__ == "__main__":
    main()
