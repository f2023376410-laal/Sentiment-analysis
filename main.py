import re
from googleapiclient.discovery import build
from textblob import TextBlob

# Paste your API Key here
API_KEY = "AIzaSyCFMMTgtvIc968C9CgyOpZge8Rbf7eQak8"

youtube = build('youtube', 'v3', developerKey=API_KEY)

def extract_video_id(url):
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

def get_comments(video_url):
    video_id = extract_video_id(video_url)
    if not video_id:
        print("Invalid URL. Please enter a valid YouTube link.")
        return

    print("\nFetching comments... Please wait!\n")
    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100
        )
        response = request.execute()
        
        good, bad, neutral = 0, 0, 0
        
        for item in response['items']:
            comment = item['snippet']['topLevelComment']['snippet']['textOriginal']
            polarity = TextBlob(comment).sentiment.polarity
            
            # Formatting comment text to remove new lines for cleaner output
            clean_comment = comment.replace('\n', ' ').strip()
            
            if polarity > 0:
                good += 1
                print(f"Positive 😊 | {clean_comment[:70]}...")
            elif polarity < 0:
                bad += 1
                print(f"Negative 😡 | {clean_comment[:70]}...")
            else:
                neutral += 1
                print(f"Neutral 😐  | {clean_comment[:70]}...")
                
        print("\n--- FINAL SENTIMENT ANALYSIS RESULT ---")
        print(f"Total Comments Analyzed: {good + bad + neutral}")
        print(f"Positive Comments: {good} | Negative Comments: {bad} | Neutral Comments: {neutral}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    url = input("Paste the YouTube Video URL: ")
    get_comments(url)