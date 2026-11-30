import streamlit as st
import re
from googleapiclient.discovery import build
from textblob import TextBlob

# Website ki setting
st.set_page_config(page_title="YouTube Sentiment Analyzer", page_icon="📊")

# Apni API Key yahan dalein
API_KEY = "AIzaSyCFMMTgtvIc968C9CgyOpZge8Rbf7eQak8"

def extract_video_id(url):
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

# Website ka Title aur Description
st.title("📊 YouTube Comments Sentiment Analyzer")
st.write("Enter a YouTube video link below to analyze the sentiment of its comments.")

# User se URL lene ke liye input box
video_url = st.text_input("Paste the YouTube Video URL here:")

# Analyze ka button
if st.button("Analyze Comments"):
    if not video_url:
        st.warning("Please enter a URL first.")
    else:
        video_id = extract_video_id(video_url)
        if not video_id:
            st.error("Invalid URL. Please enter a valid YouTube link.")
        else:
            try:
                youtube = build('youtube', 'v3', developerKey=API_KEY)
                
                # Jab tak data aaye, loading spinner show karein
                with st.spinner("Fetching and analyzing comments... Please wait!"):
                    request = youtube.commentThreads().list(
                        part="snippet",
                        videoId=video_id,
                        maxResults=100
                    )
                    response = request.execute()
                    
                    good, bad, neutral = 0, 0, 0
                    comments_data = []
                    
                    for item in response['items']:
                        comment = item['snippet']['topLevelComment']['snippet']['textOriginal']
                        polarity = TextBlob(comment).sentiment.polarity
                        
                        if polarity > 0:
                            good += 1
                            sentiment = "Positive 😊"
                        elif polarity < 0:
                            bad += 1
                            sentiment = "Negative 😡"
                        else:
                            neutral += 1
                            sentiment = "Neutral 😐"
                            
                        # Clean comment formatting
                        clean_comment = comment.replace('\n', ' ').strip()
                        comments_data.append(f"**{sentiment}** | {clean_comment[:100]}...")
                        
                    # Final Results (Boxes ki shakal mein)
                    st.subheader("--- FINAL SENTIMENT ANALYSIS RESULT ---")
                    st.write(f"**Total Comments Analyzed:** {good + bad + neutral}")
                    
                    # 3 columns banakar result show karna
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Positive Comments", f"{good} 😊")
                    col2.metric("Negative Comments", f"{bad} 😡")
                    col3.metric("Neutral Comments", f"{neutral} 😐")
                    
                    # Kuch comments show karna
                    st.subheader("Sample Comments:")
                    for c in comments_data[:15]:  # Sirf pehle 15 comments website par show karega
                        st.write(c)
                        
            except Exception as e:
                st.error(f"An error occurred: {e}")