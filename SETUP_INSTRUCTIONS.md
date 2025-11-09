# Real-Time Fake Tweet Analyzer Tool - Setup Instructions

## Step-by-Step Procedure to Run on Windows PC

### Prerequisites
1. **Python 3.11 or higher** installed
2. **Git** (optional, for downloading)
3. **OpenAI API Key** (optional, for enhanced features)

### Step 1: Download the Application Files
1. Download all project files to a folder on your computer:
   - `app.py` (Python backend)
   - `index.html` (Frontend interface)
   - `style.css` (Styling)
   - `script.js` (JavaScript functionality)

### Step 2: Install Python Dependencies
1. Open **Command Prompt** (cmd) or **PowerShell**
2. Navigate to the project folder:
   ```
   cd path\to\your\project\folder
   ```
3. Install required packages:
   ```
   pip install flask flask-cors nltk numpy pandas requests scikit-learn openai
   ```

### Step 3: Download NLTK Data (Required)
1. Open Python in command prompt:
   ```
   python
   ```
2. Run these commands:
   ```python
   import nltk
   nltk.download('punkt')
   nltk.download('stopwords')
   nltk.download('vader_lexicon')
   nltk.download('wordnet')
   exit()
   ```

### Step 4: Set Up OpenAI API Key (Optional but Recommended)
1. Create account at https://platform.openai.com/
2. Generate an API key in the API Keys section
3. Set environment variable:
   - **Windows Command Prompt:**
     ```
     set OPENAI_API_KEY=your_api_key_here
     ```
   - **Windows PowerShell:**
     ```
     $env:OPENAI_API_KEY="your_api_key_here"
     ```

### Step 5: Run the Application
1. In command prompt, navigate to project folder
2. Start the server:
   ```
   python app.py
   ```
3. You should see output like:
   ```
   ✓ OpenAI integration enabled (if API key provided)
   ✓ Flask server ready
   ✓ ML models loaded
   ✓ NLTK dependencies ready
   🚀 Server starting on http://0.0.0.0:5000
   ```

### Step 6: Access the Application
1. Open your web browser
2. Go to: `http://localhost:5000`
3. You should see the Real-Time Fake Tweet Analyzer interface

## How to Use the Tool

1. **Enter Tweet Text**: Paste or type a tweet in the text area
2. **Click "Analyze Tweet"**: The system will process the content
3. **View Results**: See credibility score, sentiment analysis, and suspicious words
4. **Review Analysis**: Read the detailed summary and highlighted suspicious content

## Features

- **Credibility Scoring**: ML-based analysis of tweet authenticity
- **Sentiment Analysis**: Determines positive, negative, or neutral sentiment
- **Suspicious Word Detection**: Highlights potentially misleading language
- **Real-time Processing**: Instant analysis results
- **Professional Interface**: User-friendly design for all skill levels

## Troubleshooting

### Port Already in Use
If port 5000 is busy, modify `app.py` line with `app.run()` to use different port:
```python
app.run(host='0.0.0.0', port=8080, debug=True)
```
Then access via `http://localhost:8080`

### Missing Dependencies
If you get import errors, install missing packages:
```
pip install package_name
```

### NLTK Download Issues
If NLTK data download fails, try downloading manually:
```python
import nltk
nltk.download('all')
```

## Security Notes
- This tool is for educational and research purposes
- The application includes security measures to prevent XSS attacks
- OpenAI API key is optional but enhances analysis accuracy
- Run only on trusted networks when using sensitive content

## System Requirements
- **RAM**: Minimum 4GB recommended
- **Storage**: ~500MB for dependencies
- **Network**: Internet connection for OpenAI features
- **OS**: Windows 10/11, macOS, or Linux