// Real-Time Fake Tweet Analyzer - Frontend JavaScript
class TweetAnalyzer {
    constructor() {
        this.initializeElements();
        this.attachEventListeners();
        this.setupCharacterCounter();
    }

    initializeElements() {
        // Input elements
        this.tweetInput = document.getElementById('tweetInput');
        this.analyzeBtn = document.getElementById('analyzeBtn');
        this.charCount = document.getElementById('charCount');
        
        // Section elements
        this.loadingSection = document.getElementById('loadingSection');
        this.resultsSection = document.getElementById('resultsSection');
        
        // Result elements
        this.credibilityScore = document.getElementById('credibilityScore');
        this.credibilityLabel = document.getElementById('credibilityLabel');
        this.sentimentEmoji = document.getElementById('sentimentEmoji');
        this.sentimentLabel = document.getElementById('sentimentLabel');
        this.sentimentConfidence = document.getElementById('sentimentConfidence');
        this.highlightedText = document.getElementById('highlightedText');
        this.suspiciousWordsList = document.getElementById('suspiciousWordsList');
        this.analysisSummary = document.getElementById('analysisSummary');
        
        // Action buttons
        this.newAnalysisBtn = document.getElementById('newAnalysisBtn');
        this.shareResultsBtn = document.getElementById('shareResultsBtn');
    }

    attachEventListeners() {
        this.analyzeBtn.addEventListener('click', () => this.analyzeTweet());
        this.newAnalysisBtn.addEventListener('click', () => this.resetAnalyzer());
        this.shareResultsBtn.addEventListener('click', () => this.shareResults());
        
        // Enable analysis on Enter key
        this.tweetInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                this.analyzeTweet();
            }
        });
        
        // Auto-resize textarea
        this.tweetInput.addEventListener('input', () => {
            this.autoResizeTextarea();
            this.updateAnalyzeButton();
        });
    }

    setupCharacterCounter() {
        this.tweetInput.addEventListener('input', () => {
            const length = this.tweetInput.value.length;
            this.charCount.textContent = length;
            
            // Update character counter color based on length
            if (length > 240) {
                this.charCount.style.color = '#e1306c';
            } else if (length > 200) {
                this.charCount.style.color = '#fd7e14';
            } else {
                this.charCount.style.color = '#657786';
            }
        });
    }

    autoResizeTextarea() {
        this.tweetInput.style.height = 'auto';
        this.tweetInput.style.height = Math.min(this.tweetInput.scrollHeight, 200) + 'px';
    }

    updateAnalyzeButton() {
        const hasText = this.tweetInput.value.trim().length > 0;
        this.analyzeBtn.disabled = !hasText;
    }

    async analyzeTweet() {
        const tweetText = this.tweetInput.value.trim();
        
        if (!tweetText) {
            this.showAlert('Please enter a tweet to analyze.', 'warning');
            return;
        }

        if (tweetText.length < 10) {
            this.showAlert('Tweet text is too short for meaningful analysis.', 'warning');
            return;
        }

        try {
            this.showLoading();
            
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ tweet: tweetText })
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();
            this.displayResults(data);
            
        } catch (error) {
            console.error('Analysis error:', error);
            this.hideLoading();
            this.showAlert('Failed to analyze tweet. Please try again.', 'error');
        }
    }

    showLoading() {
        this.loadingSection.style.display = 'block';
        this.resultsSection.style.display = 'none';
        this.analyzeBtn.disabled = true;
        
        // Scroll to loading section
        this.loadingSection.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });
    }

    hideLoading() {
        this.loadingSection.style.display = 'none';
        this.analyzeBtn.disabled = false;
    }

    displayResults(data) {
        this.hideLoading();
        
        // Update credibility score
        this.updateCredibilityScore(data.credibility);
        
        // Update sentiment analysis
        this.updateSentimentAnalysis(data.sentiment);
        
        // Update highlighted text and suspicious words
        this.updateSuspiciousWords(data.suspicious_words, data.original_text);
        
        // Update analysis summary
        this.updateAnalysisSummary(data.summary);
        
        // Show results section
        this.resultsSection.style.display = 'block';
        
        // Scroll to results
        this.resultsSection.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start' 
        });
    }

    updateCredibilityScore(credibility) {
        const score = Math.round(credibility.score * 100);
        const scoreCircle = document.querySelector('.score-circle');
        
        this.credibilityScore.textContent = `${score}%`;
        this.credibilityLabel.textContent = credibility.label;
        
        // Update score circle color based on score
        scoreCircle.className = 'score-circle';
        if (score >= 70) {
            scoreCircle.classList.add('high');
        } else if (score >= 40) {
            scoreCircle.classList.add('medium');
        } else {
            scoreCircle.classList.add('low');
        }
    }

    updateSentimentAnalysis(sentiment) {
        this.sentimentLabel.textContent = sentiment.label;
        this.sentimentConfidence.textContent = `${Math.round(sentiment.confidence * 100)}%`;
        
        // Update emoji based on sentiment
        const emojiMap = {
            'positive': '😊',
            'negative': '😔',
            'neutral': '😐',
            'mixed': '🤔'
        };
        
        this.sentimentEmoji.textContent = emojiMap[sentiment.label.toLowerCase()] || '😐';
    }

    updateSuspiciousWords(suspiciousWords, originalText) {
        // Safely create highlighted text to prevent XSS
        this.highlightedText.innerHTML = ''; // Clear previous content
        
        if (suspiciousWords && suspiciousWords.length > 0) {
            // Use the optimized highlighting method
            this.createHighlightedText(originalText, suspiciousWords);
            
            // Create suspicious words tags safely
            this.suspiciousWordsList.innerHTML = '';
            suspiciousWords.forEach(word => {
                const span = document.createElement('span');
                span.className = 'suspicious-tag';
                span.textContent = word;
                this.suspiciousWordsList.appendChild(span);
            });
        } else {
            this.highlightedText.textContent = originalText;
            const noWordsSpan = document.createElement('span');
            noWordsSpan.style.color = '#28a745';
            noWordsSpan.textContent = 'No suspicious words detected';
            this.suspiciousWordsList.innerHTML = '';
            this.suspiciousWordsList.appendChild(noWordsSpan);
        }
    }

    createHighlightedText(originalText, suspiciousWords) {
        this.highlightedText.innerHTML = '';
        
        if (!suspiciousWords || suspiciousWords.length === 0) {
            this.highlightedText.textContent = originalText;
            return;
        }
        
        // Create a regex pattern for all suspicious words
        const patterns = suspiciousWords.map(word => this.escapeRegExp(word));
        const regex = new RegExp(`\\b(${patterns.join('|')})\\b`, 'gi');
        
        // Split text by suspicious words while keeping the separators
        const parts = originalText.split(regex);
        
        parts.forEach((part, index) => {
            if (part) {
                const isSuspicious = suspiciousWords.some(word => 
                    word.toLowerCase() === part.toLowerCase()
                );
                
                if (isSuspicious) {
                    const span = document.createElement('span');
                    span.className = 'suspicious-word';
                    span.textContent = part;
                    this.highlightedText.appendChild(span);
                } else {
                    this.highlightedText.appendChild(document.createTextNode(part));
                }
            }
        });
    }

    updateAnalysisSummary(summary) {
        // Safely update summary to prevent XSS
        this.analysisSummary.textContent = summary || 'Analysis completed successfully.';
    }

    escapeRegExp(string) {
        return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }

    resetAnalyzer() {
        this.tweetInput.value = '';
        this.charCount.textContent = '0';
        this.charCount.style.color = '#657786';
        this.resultsSection.style.display = 'none';
        this.loadingSection.style.display = 'none';
        this.analyzeBtn.disabled = true;
        
        // Scroll back to input
        this.tweetInput.focus();
        document.querySelector('.input-section').scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });
    }

    async shareResults() {
        const credibilityScore = this.credibilityScore.textContent;
        const sentimentLabel = this.sentimentLabel.textContent;
        
        const shareText = `Tweet Analysis Results:\n🛡️ Credibility: ${credibilityScore}\n💭 Sentiment: ${sentimentLabel}\n\nAnalyzed with Fake Tweet Analyzer Tool`;
        
        if (navigator.share) {
            try {
                await navigator.share({
                    title: 'Tweet Analysis Results',
                    text: shareText,
                    url: window.location.href
                });
            } catch (error) {
                this.copyToClipboard(shareText);
            }
        } else {
            this.copyToClipboard(shareText);
        }
    }

    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.showAlert('Results copied to clipboard!', 'success');
        } catch (error) {
            console.error('Copy failed:', error);
            this.showAlert('Failed to copy results.', 'error');
        }
    }

    showAlert(message, type = 'info') {
        // Create alert element
        const alert = document.createElement('div');
        alert.className = `alert alert-${type}`;
        alert.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 10px;
            color: white;
            font-weight: 500;
            z-index: 1000;
            min-width: 300px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            transform: translateX(100%);
            transition: transform 0.3s ease;
        `;
        
        // Set background color based on type
        const colors = {
            success: '#28a745',
            error: '#dc3545',
            warning: '#ffc107',
            info: '#17a2b8'
        };
        
        alert.style.backgroundColor = colors[type] || colors.info;
        alert.textContent = message;
        
        // Add to page
        document.body.appendChild(alert);
        
        // Animate in
        setTimeout(() => {
            alert.style.transform = 'translateX(0)';
        }, 100);
        
        // Remove after 4 seconds
        setTimeout(() => {
            alert.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (alert.parentNode) {
                    alert.parentNode.removeChild(alert);
                }
            }, 300);
        }, 4000);
    }
}

// Initialize the analyzer when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new TweetAnalyzer();
});

// Add some additional utility functions
window.TweetAnalyzer = TweetAnalyzer;