#!/usr/bin/env python3
"""
Real-Time Fake Tweet Analyzer Tool - Flask Backend
Advanced NLP and Machine Learning for Tweet Credibility Analysis
"""

import json
import os
import re
import nltk
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template_string, send_from_directory
from flask_cors import CORS
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pickle

# OpenAI integration
from openai import OpenAI

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize OpenAI client
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")  # Use reliable model

if OPENAI_API_KEY:
    try:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
        # Test the connection
        openai_client.models.list()
        print(f"✓ OpenAI integration enabled with model: {OPENAI_MODEL}")
    except Exception as e:
        openai_client = None
        print(f"Warning: OpenAI initialization failed: {e}. Features will be limited.")
else:
    openai_client = None
    print("Warning: OPENAI_API_KEY not found. OpenAI features will be limited.")

class FakeTweetAnalyzer:
    def __init__(self):
        self.vectorizer = None
        self.model = None
        self.suspicious_words = self._load_suspicious_words()
        self.initialize_model()
        self.download_nltk_data()
    
    def download_nltk_data(self):
        """Download required NLTK data"""
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            nltk.download('vader_lexicon', quiet=True)
            nltk.download('wordnet', quiet=True)
        except Exception as e:
            print(f"NLTK download error: {e}")
    
    def _load_suspicious_words(self):
        """Load list of words commonly found in fake tweets"""
        return [
            'breaking', 'urgent', 'shocking', 'unbelievable', 'amazing', 'incredible',
            'must see', 'you won\'t believe', 'scientists hate', 'doctors hate',
            'fake news', 'mainstream media', 'cover up', 'conspiracy', 'wake up',
            'sheeple', 'they don\'t want you to know', 'secret', 'hidden truth',
            'exposed', 'leaked', 'bombshell', 'explosive', 'game changer',
            'miracle cure', 'instant', 'guaranteed', 'proven', 'studies show',
            'experts say', 'sources confirm', 'insider reveals', 'exclusive',
            'just in', 'developing', 'alert', 'warning', 'danger', 'threat',
            'crisis', 'emergency', 'panic', 'fear', 'terror', 'devastating',
            'destruction', 'chaos', 'outbreak', 'epidemic', 'deadly',
            'confirmed', 'official', 'government', 'authorities', 'investigation',
            'report', 'study', 'research', 'data', 'statistics', 'numbers',
            'millions', 'thousands', 'hundreds', 'massive', 'huge', 'enormous'
        ]
    
    def initialize_model(self):
        """Initialize the ML model with comprehensive training data"""
        # Create comprehensive training data for fake tweet detection
        fake_tweets = [
            "BREAKING: Scientists discover miracle cure that Big Pharma doesn't want you to know!",
            "URGENT: Government conspiracy exposed! They've been hiding this from us!",
            "SHOCKING: Mainstream media won't report this incredible truth!",
            "You won't believe what doctors hate about this amazing discovery!",
            "ALERT: Explosive leaked documents reveal devastating cover-up!",
            "EXCLUSIVE: Insider sources confirm what authorities don't want public to know!",
            "WARNING: This miracle treatment is being suppressed by powerful interests!",
            "BOMBSHELL: Secret study proves everything we've been told is wrong!",
            "DEVELOPING: Crisis situation as government hides dangerous truth from citizens!",
            "CONFIRMED: Experts reveal shocking data about massive conspiracy!",
            "MUST SEE: This one weird trick will change your life forever!",
            "EXPOSED: The truth they don't want you to see about vaccines!",
            "INCREDIBLE: Lose 50 pounds in 5 days with this secret method!",
            "HIDDEN: Ancient cure that cures all diseases discovered!",
            "VIRAL: Celebrity death hoax spreads fake news everywhere!",
            "LEAKED: Government plans to control population revealed!",
            "AMAZING: Free energy device that oil companies hate!",
            "TERROR: Fake emergency alert causes mass panic!",
            "SCAM: Investment opportunity that guarantees instant wealth!",
            "HOAX: Fake scientific study claims earth is flat!"
        ]
        
        real_tweets = [
            "Today I learned something interesting about climate change research.",
            "Just finished reading a fascinating article about renewable energy developments.",
            "The weather has been quite unusual this week in our area.",
            "Looking forward to the upcoming conference on environmental science.",
            "Researchers published new findings in the journal today.",
            "Had a great discussion about sustainable technology with colleagues.",
            "The local university is hosting an interesting lecture series.",
            "Recent studies suggest that more research is needed in this area.",
            "Attended a workshop on data analysis methods yesterday.",
            "The scientific community continues to investigate these questions.",
            "Just had a great coffee this morning and looking forward to work.",
            "Enjoying a quiet evening reading a good book at home.",
            "Meeting friends for dinner at our favorite restaurant tonight.",
            "The new museum exhibit on local history is quite interesting.",
            "Planning to visit my family this weekend for a reunion.",
            "Completed my morning exercise routine and feel energized.",
            "Grateful for the support from my colleagues on this project.",
            "The community garden is looking beautiful this season.",
            "Looking forward to the weekend after a productive week.",
            "Reading an interesting biography about a historical figure."
        ]
        
        # Prepare training data
        tweets = fake_tweets + real_tweets
        labels = [0] * len(fake_tweets) + [1] * len(real_tweets)  # 0 = fake, 1 = real
        
        # Create TF-IDF vectorizer with enhanced parameters
        self.vectorizer = TfidfVectorizer(
            max_features=2000,
            stop_words='english',
            ngram_range=(1, 3),  # Include trigrams for better context
            lowercase=True,
            min_df=1,
            max_df=0.95
        )
        
        # Vectorize tweets
        X = self.vectorizer.fit_transform(tweets)
        
        # Train logistic regression model with better parameters
        self.model = LogisticRegression(
            random_state=42,
            C=1.0,
            max_iter=1000,
            class_weight='balanced'
        )
        self.model.fit(X, labels)
        
        print("Enhanced ML model initialized successfully")
    
    def preprocess_text(self, text):
        """Preprocess tweet text for analysis"""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove user mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    def detect_suspicious_words(self, text):
        """Detect suspicious words in the tweet"""
        text_lower = text.lower()
        found_words = []
        
        for word in self.suspicious_words:
            if word in text_lower:
                found_words.append(word)
        
        return found_words
    
    def calculate_credibility_score(self, text):
        """Calculate credibility score using enhanced ML model and multiple factors"""
        try:
            # Preprocess text
            processed_text = self.preprocess_text(text)
            
            # Check if model and vectorizer are initialized
            if self.vectorizer is None or self.model is None:
                raise ValueError("Model not properly initialized")
            
            # Vectorize
            text_vector = self.vectorizer.transform([processed_text])
            
            # Get probability of being real (credible) from ML model
            credibility_prob = self.model.predict_proba(text_vector)[0][1]
            
            # Enhanced scoring with multiple factors
            suspicious_words = self.detect_suspicious_words(text)
            
            # Calculate various credibility factors
            base_score = credibility_prob
            
            # Factor 1: Suspicious words penalty (more nuanced)
            suspicious_penalty = self._calculate_suspicious_penalty(suspicious_words, text)
            
            # Factor 2: Emotional language detection
            emotional_penalty = self._detect_emotional_language(text)
            
            # Factor 3: Source credibility indicators
            source_boost = self._detect_credible_indicators(text)
            
            # Factor 4: Text quality assessment
            quality_factor = self._assess_text_quality(text)
            
            # Combine all factors
            final_score = base_score - suspicious_penalty - emotional_penalty + source_boost + quality_factor
            final_score = max(0.0, min(1.0, final_score))  # Clamp between 0 and 1
            
            # Determine label with more granular categories
            if final_score >= 0.8:
                label = "Highly Credible"
            elif final_score >= 0.65:
                label = "Credible"
            elif final_score >= 0.5:
                label = "Moderately Credible"
            elif final_score >= 0.35:
                label = "Low Credibility"
            elif final_score >= 0.2:
                label = "Suspicious"
            else:
                label = "Likely Fake"
            
            return {
                'score': final_score,
                'label': label,
                'suspicious_words_count': len(suspicious_words)
            }
        
        except Exception as e:
            print(f"Error calculating credibility score: {e}")
            return {
                'score': 0.5,
                'label': "Unable to Analyze",
                'suspicious_words_count': 0
            }
    
    def _calculate_suspicious_penalty(self, suspicious_words, text):
        """Calculate penalty based on suspicious words with context awareness"""
        if not suspicious_words:
            return 0.0
        
        text_length = len(text.split())
        word_density = len(suspicious_words) / max(text_length, 1)
        
        # Higher penalty for higher density of suspicious words
        base_penalty = len(suspicious_words) * 0.08
        density_penalty = word_density * 0.3
        
        return min(0.5, base_penalty + density_penalty)
    
    def _detect_emotional_language(self, text):
        """Detect overly emotional or sensational language"""
        emotional_indicators = [
            '!', '!!!', 'amazing', 'incredible', 'shocking', 'devastating',
            'terrifying', 'unbelievable', 'outrageous', 'disgusting'
        ]
        
        text_lower = text.lower()
        emotional_count = sum(1 for indicator in emotional_indicators if indicator in text_lower)
        exclamation_count = text.count('!')
        
        # Penalty for excessive emotional language
        emotional_penalty = (emotional_count * 0.03) + (max(0, exclamation_count - 1) * 0.02)
        
        return min(0.2, emotional_penalty)
    
    def _detect_credible_indicators(self, text):
        """Detect indicators of credible content"""
        credible_indicators = [
            'study', 'research', 'according to', 'data shows', 'evidence',
            'published', 'peer reviewed', 'university', 'journal', 'analysis'
        ]
        
        text_lower = text.lower()
        credible_count = sum(1 for indicator in credible_indicators if indicator in text_lower)
        
        # Boost score for credible language
        return min(0.15, credible_count * 0.05)
    
    def _assess_text_quality(self, text):
        """Assess the overall quality and structure of the text"""
        # Check for proper capitalization (not all caps)
        if text.isupper() and len(text) > 20:
            return -0.1  # Penalty for all caps
        
        # Check for reasonable length
        word_count = len(text.split())
        if word_count < 5:
            return -0.05  # Very short texts are less informative
        
        # Check for balanced punctuation
        if text.count('!') > 3:
            return -0.05  # Too many exclamation marks
        
        return 0.0
    
    def analyze_sentiment_basic(self, text):
        """Basic sentiment analysis using NLTK VADER"""
        try:
            from nltk.sentiment import SentimentIntensityAnalyzer
            sia = SentimentIntensityAnalyzer()
            
            scores = sia.polarity_scores(text)
            compound_score = scores['compound']
            
            if compound_score >= 0.05:
                sentiment = 'positive'
            elif compound_score <= -0.05:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            confidence = abs(compound_score)
            
            return {
                'label': sentiment,
                'confidence': confidence,
                'scores': scores
            }
        
        except Exception as e:
            print(f"Error in sentiment analysis: {e}")
            return {
                'label': 'neutral',
                'confidence': 0.5,
                'scores': {}
            }
    
    def analyze_sentiment_openai(self, text):
        """Enhanced sentiment analysis using OpenAI"""
        if not openai_client:
            return self.analyze_sentiment_basic(text)
        
        try:
            response = openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a sentiment analysis expert. Analyze the sentiment of the text and provide a rating and confidence score. Respond with JSON in this format: {'sentiment': 'positive/negative/neutral', 'confidence': number_between_0_and_1, 'explanation': 'brief_explanation'}"
                    },
                    {
                        "role": "user", 
                        "content": text
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if content is None:
                raise ValueError("OpenAI response content is None")
            result = json.loads(content)
            
            return {
                'label': result.get('sentiment', 'neutral'),
                'confidence': result.get('confidence', 0.5),
                'explanation': result.get('explanation', '')
            }
            
        except Exception as e:
            print(f"OpenAI sentiment analysis error: {e}")
            return self.analyze_sentiment_basic(text)
    
    def generate_analysis_summary(self, text, credibility, sentiment, suspicious_words):
        """Generate a comprehensive analysis summary"""
        if openai_client:
            return self.generate_openai_summary(text, credibility, sentiment, suspicious_words)
        else:
            return self.generate_basic_summary(credibility, sentiment, suspicious_words)
    
    def generate_openai_summary(self, text, credibility, sentiment, suspicious_words):
        """Generate analysis summary using OpenAI"""
        try:
            if openai_client is None:
                return self.generate_basic_summary(credibility, sentiment, suspicious_words)
                
            prompt = f"""
            Analyze this tweet and provide a brief, professional summary of your findings:
            
            Tweet: "{text}"
            Credibility Score: {credibility['score']:.2f} ({credibility['label']})
            Sentiment: {sentiment['label']} (confidence: {sentiment['confidence']:.2f})
            Suspicious Words Found: {len(suspicious_words)}
            
            Provide a 2-3 sentence summary explaining the analysis results in simple terms.
            """
            
            response = openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.choices[0].message.content
            return content.strip() if content else self.generate_basic_summary(credibility, sentiment, suspicious_words)
            
        except Exception as e:
            print(f"OpenAI summary generation error: {e}")
            return self.generate_basic_summary(credibility, sentiment, suspicious_words)
    
    def generate_basic_summary(self, credibility, sentiment, suspicious_words):
        """Generate basic analysis summary"""
        summary_parts = []
        
        # Credibility assessment
        if credibility['score'] >= 0.7:
            summary_parts.append("This tweet appears to be highly credible with reliable content.")
        elif credibility['score'] >= 0.5:
            summary_parts.append("This tweet has moderate credibility but should be verified.")
        else:
            summary_parts.append("This tweet shows signs of potential misinformation and low credibility.")
        
        # Suspicious words assessment
        if len(suspicious_words) > 3:
            summary_parts.append(f"The text contains {len(suspicious_words)} suspicious words commonly found in misleading content.")
        elif len(suspicious_words) > 0:
            summary_parts.append(f"Found {len(suspicious_words)} words that may indicate sensationalized content.")
        else:
            summary_parts.append("No obviously suspicious language patterns detected.")
        
        # Sentiment note
        if sentiment['confidence'] > 0.6:
            summary_parts.append(f"The tweet expresses a clearly {sentiment['label']} sentiment.")
        
        return " ".join(summary_parts)
    
    def analyze_tweet(self, text):
        """Complete tweet analysis"""
        # Calculate credibility score
        credibility = self.calculate_credibility_score(text)
        
        # Analyze sentiment
        sentiment = self.analyze_sentiment_openai(text)
        
        # Detect suspicious words
        suspicious_words = self.detect_suspicious_words(text)
        
        # Generate summary
        summary = self.generate_analysis_summary(text, credibility, sentiment, suspicious_words)
        
        return {
            'original_text': text,
            'credibility': credibility,
            'sentiment': sentiment,
            'suspicious_words': suspicious_words,
            'summary': summary,
            'analysis_timestamp': pd.Timestamp.now().isoformat()
        }

# Initialize the analyzer
analyzer = FakeTweetAnalyzer()

@app.route('/')
def index():
    """Serve the main HTML page"""
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
         return f.read()
    except FileNotFoundError:
        return """
        <html>
        <head><title>Real-Time Fake Tweet Analyzer</title></head>
        <body>
        <h1>Real-Time Fake Tweet Analyzer Tool</h1>
        <p>Error: Frontend files not found. Please ensure index.html, style.css, and script.js are in the same directory.</p>
        </body>
        </html>
        """, 404

@app.route('/style.css')
def serve_css():
    """Serve CSS file"""
    try:
        with open('style.css', 'r', encoding='utf-8') as f:
         return f.read(), 200, {'Content-Type': 'text/css'}
    except FileNotFoundError:
        return "/* CSS file not found */", 404

@app.route('/script.js')
def serve_js():
    """Serve JavaScript file"""
    try:
        with open('script.js', 'r', encoding='utf-8') as f:
         return f.read(), 200, {'Content-Type': 'application/javascript'}
    except FileNotFoundError:
        return "// JavaScript file not found", 404

@app.route('/analyze', methods=['POST'])
def analyze_tweet():
    """Analyze tweet for credibility and sentiment"""
    try:
        data = request.get_json()
        
        if not data or 'tweet' not in data:
            return jsonify({'error': 'Tweet text is required'}), 400
        
        tweet_text = data['tweet'].strip()
        
        if len(tweet_text) < 5:
            return jsonify({'error': 'Tweet text is too short for analysis'}), 400
        
        if len(tweet_text) > 500:
            return jsonify({'error': 'Tweet text is too long for analysis'}), 400
        
        # Perform analysis
        results = analyzer.analyze_tweet(tweet_text)
        
        return jsonify(results)
    
    except Exception as e:
        print(f"Analysis error: {e}")
        return jsonify({'error': 'Internal server error during analysis'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': analyzer.model is not None,
        'openai_available': openai_client is not None,
        'timestamp': pd.Timestamp.now().isoformat()
    })

@app.route('/api/info', methods=['GET'])
def api_info():
    """API information endpoint"""
    return jsonify({
        'name': 'Real-Time Fake Tweet Analyzer API',
        'version': '1.0.0',
        'description': 'Advanced NLP and ML-powered tweet credibility analysis',
        'endpoints': {
            '/': 'Main application interface',
            '/analyze': 'POST - Analyze tweet credibility',
            '/health': 'GET - Health check',
            '/api/info': 'GET - API information'
        },
        'features': [
            'ML-based credibility scoring',
            'Sentiment analysis',
            'Suspicious word detection',
            'Real-time processing',
            'OpenAI integration'
        ]
    })

if __name__ == '__main__':
    print("Starting Real-Time Fake Tweet Analyzer Tool...")
    print("Initializing ML models and dependencies...")
    
    # Check if OpenAI is available
    if openai_client:
        print("✓ OpenAI integration enabled")
    else:
        print("⚠ OpenAI integration disabled (API key not found)")
    
    print("✓ Flask server ready")
    print("✓ ML models loaded")
    print("✓ NLTK dependencies ready")
    print("\n🚀 Server starting on http://0.0.0.0:5000")
    print("📱 Access the app at http://localhost:5000")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)