import os
import re
import argparse
import ast
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict, Counter
import subprocess
import sys

# Install required packages
def install_required_packages():
    """Install required packages for sentiment analysis"""
    packages = ['vaderSentiment', 'textblob', 'nltk', 'adjustText', 'pdfplumber', 'pdfminer.six']
    for package in packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"{package} already installed")
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"{package} installed successfully")

def setup_nltk():
    """Download required NLTK data"""
    try:
        import nltk
        nltk.download('punkt', quiet=True)
        nltk.download('vader_lexicon', quiet=True)
        print("NLTK data downloaded")
    except Exception as e:
        print(f"NLTK setup error: {e}")

class PhilosophicalSentimentAnalyzer:
    """Enhanced sentiment analyzer with philosophical lexicon and gender analysis"""
    
    def __init__(self):
        install_required_packages()
        setup_nltk()
        
        # Import after installation
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        from textblob import TextBlob
        
        self.vader = SentimentIntensityAnalyzer()
        self.textblob = TextBlob
        self.base_dir = r"c:\Users\amals\Downloads\all the books"
        
        # Enhanced philosophical lexicon
        self.philosophical_positive = {
            'brilliant', 'genius', 'profound', 'insightful', 'original', 'innovative',
            'groundbreaking', 'revolutionary', 'masterful', 'exceptional', 'outstanding',
            'remarkable', 'influential', 'seminal', 'pioneering', 'enlightening',
            'illuminating', 'penetrating', 'acute', 'subtle', 'sophisticated',
            'rigorous', 'systematic', 'comprehensive', 'thorough', 'meticulous',
            'precise', 'clear', 'lucid', 'eloquent', 'persuasive', 'compelling',
            'cogent', 'logical', 'rational', 'reasonable', 'sound', 'valid',
            'important', 'significant', 'valuable', 'essential', 'fundamental',
            'great', 'excellent', 'superior', 'distinguished', 'eminent', 'renowned',
            'celebrated', 'famous', 'notable', 'prominent', 'leading', 'foremost',
            'authoritative', 'definitive', 'classic', 'timeless', 'enduring',
            'wisdom', 'knowledge', 'understanding', 'insight', 'truth', 'reality'
        }
        
        self.philosophical_negative = {
            'confused', 'muddled', 'obscure', 'unclear', 'vague', 'ambiguous',
            'contradictory', 'inconsistent', 'illogical', 'irrational', 'absurd',
            'nonsensical', 'meaningless', 'trivial', 'superficial', 'shallow',
            'naive', 'simplistic', 'crude', 'primitive', 'backward', 'outdated',
            'obsolete', 'irrelevant', 'unimportant', 'insignificant', 'minor',
            'flawed', 'defective', 'inadequate', 'insufficient', 'incomplete',
            'limited', 'narrow', 'biased', 'prejudiced', 'dogmatic', 'rigid',
            'stubborn', 'arrogant', 'pompous', 'pretentious', 'verbose', 'wordy',
            'tedious', 'boring', 'dull', 'dry', 'academic', 'scholastic',
            'theoretical', 'abstract', 'speculative', 'hypothetical', 'unproven',
            'doubtful', 'questionable', 'suspicious', 'problematic', 'troubling',
            'dangerous', 'harmful', 'destructive', 'corrupting', 'misleading',
            'deceptive', 'false', 'wrong', 'incorrect', 'mistaken', 'error'
        }
        
        # Gender-specific terms that might indicate bias
        self.gender_indicators = {
            'female_terms': ['woman', 'lady', 'female', 'she', 'her', 'hers', 'daughter', 'wife', 'mother'],
            'male_terms': ['man', 'gentleman', 'male', 'he', 'him', 'his', 'son', 'husband', 'father'],
            'diminutive_terms': ['little', 'young', 'pretty', 'charming', 'delicate', 'fragile'],
            'authority_terms': ['master', 'authority', 'expert', 'scholar', 'thinker', 'sage', 'wise']
        }
        
        # Female philosophers list (expanded)
        self.female_philosophers = [
            'Hypatia', 'Theodora', 'Harriet Martineau', 'Mary Whiton Calkins', 
            'George Eliot', 'Catherine of Siena', 'Simone de Beauvoir',
            'Hannah Arendt', 'Mary Wollstonecraft', 'Simone Weil', 'Edith Stein',
            'Ayn Rand', 'Martha Nussbaum', 'Judith Butler', 'bell hooks',
            'Susan Sontag', 'Iris Murdoch', 'Elizabeth Anscombe', 'Philippa Foot',
            'G.E.M. Anscombe', 'Mary Midgley', 'Cora Diamond', 'Onora O\'Neill'
        ]
        
        # Male philosophers list
        self.male_philosophers = [
            'Aristotle', 'Plato', 'Socrates', 'Kant', 'Hegel', 'Descartes', 
            'Hume', 'Spinoza', 'Locke', 'Leibniz', 'Fichte', 'Hobbes', 
            'Berkeley', 'Schelling', 'Mill', 'Nietzsche', 'Russell', 'Bergson', 
            'Marx', 'Bentham', 'Peirce', 'Dewey', 'Aquinas', 'Augustine',
            'Wittgenstein', 'Heidegger', 'Sartre', 'Camus', 'Foucault', 'Derrida'
        ]
    
    def extract_philosopher_contexts(self, text, philosopher_name, context_window=200):
        """Extract contexts around philosopher mentions"""
        contexts = []
        pattern = re.compile(rf'\b{re.escape(philosopher_name)}\b', re.IGNORECASE)
        
        for match in pattern.finditer(text):
            start = max(0, match.start() - context_window)
            end = min(len(text), match.end() + context_window)
            context = text[start:end]
            contexts.append({
                'context': context,
                'position': match.start(),
                'philosopher': philosopher_name
            })
        
        return contexts
    
    def analyze_sentiment_enhanced(self, text):
        """Enhanced sentiment analysis using VADER + philosophical lexicon"""
        # VADER sentiment
        vader_scores = self.vader.polarity_scores(text)
        
        # TextBlob sentiment
        blob = self.textblob(text)
        textblob_polarity = blob.sentiment.polarity
        textblob_subjectivity = blob.sentiment.subjectivity
        
        # Philosophical lexicon analysis
        words = re.findall(r'\b\w+\b', text.lower())
        pos_count = sum(1 for word in words if word in self.philosophical_positive)
        neg_count = sum(1 for word in words if word in self.philosophical_negative)
        
        # Calculate philosophical sentiment score
        total_phil_words = pos_count + neg_count
        if total_phil_words > 0:
            phil_sentiment = (pos_count - neg_count) / total_phil_words
        else:
            phil_sentiment = 0
        
        # Gender indicator analysis
        gender_analysis = self.analyze_gender_indicators(text)
        
        return {
            'vader_compound': vader_scores['compound'],
            'vader_positive': vader_scores['pos'],
            'vader_negative': vader_scores['neg'],
            'vader_neutral': vader_scores['neu'],
            'textblob_polarity': textblob_polarity,
            'textblob_subjectivity': textblob_subjectivity,
            'philosophical_sentiment': phil_sentiment,
            'phil_positive_words': pos_count,
            'phil_negative_words': neg_count,
            'gender_indicators': gender_analysis,
            'text_length': len(text)
        }
    
    def analyze_gender_indicators(self, text):
        """Analyze gender-related language patterns"""
        text_lower = text.lower()
        indicators = {}
        
        for category, terms in self.gender_indicators.items():
            count = sum(text_lower.count(term) for term in terms)
            indicators[category] = count
        
        return indicators
    
    def process_book_sentiment(self, file_path, book_name):
        """Process a single book for sentiment analysis"""
        print(f"Processing: {book_name}")
        
        # Read text
        try:
            if file_path.endswith('.pdf'):
                text = self.convert_pdf_to_text(file_path)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
        except Exception as e:
            print(f"Error reading {book_name}: {e}")
            return []
        
        if not text or len(text) < 1000:
            print(f"Insufficient text in {book_name}")
            return []
        
        # Extract year from filename
        year_match = re.search(r'(\d{4})', book_name)
        year = int(year_match.group(1)) if year_match else 1900
        
        results = []
        all_philosophers = self.female_philosophers + self.male_philosophers
        
        for philosopher in all_philosophers:
            contexts = self.extract_philosopher_contexts(text, philosopher)
            
            if not contexts:
                continue
            
            # Analyze each context
            for context_data in contexts:
                sentiment = self.analyze_sentiment_enhanced(context_data['context'])
                
                # Determine gender
                gender = 'female' if philosopher in self.female_philosophers else 'male'
                
                results.append({
                    'book': book_name,
                    'year': year,
                    'philosopher': philosopher,
                    'gender': gender,
                    'context': context_data['context'],
                    'position': context_data['position'],
                    **sentiment
                })
        
        return results
    
    def convert_pdf_to_text(self, pdf_path):
        """Convert PDF to text with fallback to pdfminer if needed"""
        text = ""
        # First try pdfplumber
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    try:
                        page_text = page.extract_text() or ""
                        if page_text:
                            text += page_text + "\n"
                    except Exception:
                        continue
            print(f"pdfplumber extracted length: {len(text)} characters")
        except Exception as e:
            print(f"pdfplumber error: {e}")
        # Fallback to pdfminer if very short
        if len(text) < 2000:
            try:
                from pdfminer.high_level import extract_text as pdfminer_extract_text
                mined = pdfminer_extract_text(pdf_path) or ""
                if len(mined) > len(text):
                    text = mined
                print(f"pdfminer extracted length: {len(mined)} characters (chosen: {len(text)})")
            except Exception as e:
                print(f"pdfminer extraction error: {e}")
        return text
    
    def analyze_all_books(self):
        """Analyze all specified books"""
        base_dir = self.base_dir
        
        # Books to analyze
        books_to_analyze = [
            # From cleaned_books folder
            "cleaned_books/cleaned_1893_WINDELBAND_AHistoryOfPhilosophy.txt",
            "cleaned_books/cleaned_1900_Hoffding_01.txt",
            "cleaned_books/cleaned_1900_Hoffding_02.txt",
            "cleaned_books/cleaned_1900_HUNTER_HistoryOfPhilosophy.txt",
            "cleaned_books/cleaned_1901_ROGERS_AStudentsHistory.txt",
            "cleaned_books/cleaned_1903_TURNER_HistoryOfPhilosophy.txt",
            "cleaned_books/cleaned_1907_Arch.txt",
            "cleaned_books/cleaned_1907_CALKINS_PersistentProblemsOfPhilosophy.txt",
            "cleaned_books/cleaned_1911_CUSHMAN_BeginnersHistoryOfPhilosophy_Vol1.txt",
            "cleaned_books/cleaned_1911_CUSHMAN_BeginnersHistoryOfPhilosophy_Vol2.txt",
            "cleaned_books/cleaned_1912_Benn.txt",
            "cleaned_books/cleaned_1914_THILLY_AHistoryOfPhilosophy.txt",
            "cleaned_books/cleaned_1915_Webb.txt",
            "cleaned_books/cleaned_1920_Pim.txt",
            "cleaned_books/cleaned_1920_SORLEY_AHistoryOfEnglishPhilosophy.txt",
            "cleaned_books/cleaned_1945_Russel.txt",
            
            # Specific books mentioned
            "1547 Bauldwin - A treatise of morall phylosophie.pdf",
            "1766_FORMEY_ConciseHistoryOfPhilosophyAndPhilosophers.txt",
            "1832_JOHNSON_AManualOfTheHistoryOfPhilosophy.txt",
            "1865_SCHWEGLER_AHistory.txt",
            "1993 Copleston - A History Of Philosophy I-IX.pdf"
        ]
        
        all_results = []
        
        for book_path in books_to_analyze:
            full_path = os.path.join(base_dir, book_path)
            if os.path.exists(full_path):
                results = self.process_book_sentiment(full_path, os.path.basename(book_path))
                all_results.extend(results)
            else:
                print(f"File not found: {book_path}")
        
        return pd.DataFrame(all_results)

    def augment_with_copleston_1993(self, df: pd.DataFrame) -> pd.DataFrame:
        """Append contexts from the 1993 Copleston PDF to an existing dataframe"""
        pdf_name = "1993 Copleston - A History Of Philosophy I-IX.pdf"
        pdf_path = os.path.join(self.base_dir, pdf_name)
        if not os.path.exists(pdf_path):
            print(f"1993 PDF not found at: {pdf_path}")
            return df
        print(f"Augmenting with 1993 Copleston PDF: {pdf_name}")
        # Try cached text to speed up repeated runs
        cache_path = os.path.join(self.base_dir, "1993_Copleston_cached.txt")
        results = []
        try:
            if os.path.exists(cache_path) and os.path.getsize(cache_path) > 1000:
                print(f"Using cached text: {cache_path} ({os.path.getsize(cache_path)} bytes)")
                results = self.process_book_sentiment(cache_path, pdf_name)
            else:
                text = self.convert_pdf_to_text(pdf_path)
                if len(text) > 1000:
                    with open(cache_path, 'w', encoding='utf-8') as f:
                        f.write(text)
                    print(f"Cached 1993 text saved: {cache_path} ({len(text)} chars)")
                    results = self.process_book_sentiment(cache_path, pdf_name)
                else:
                    # Fallback: process PDF directly
                    print("Extracted text too short; attempting direct PDF processing")
                    results = self.process_book_sentiment(pdf_path, pdf_name)
        except Exception as e:
            print(f"Caching error, processing PDF directly: {e}")
            results = self.process_book_sentiment(pdf_path, pdf_name)
        if not results:
            print("No contexts extracted from 1993 PDF.")
            return df
        add_df = pd.DataFrame(results)
        print(f"Added {len(add_df)} contexts from 1993 PDF; years: {sorted(add_df['year'].unique())}")
        # Optional: save augmented CSV for inspection
        try:
            combined_preview = pd.concat([df, add_df], ignore_index=True)
            combined_preview.to_csv('philosophical_sentiment_analysis_plus_1993.csv', index=False)
            print("Saved augmented CSV: philosophical_sentiment_analysis_plus_1993.csv")
        except Exception:
            pass
        # Concatenate and return
        combined = pd.concat([df, add_df], ignore_index=True)
        return combined
    
    def create_sentiment_analysis_report(self, df):
        """Create comprehensive sentiment analysis report"""
        if df.empty:
            print("No data to analyze")
            return
        
        print("\n" + "="*80)
        print("PHILOSOPHICAL SENTIMENT ANALYSIS REPORT")
        print("="*80)
        
        # Overall statistics
        total_contexts = len(df)
        female_contexts = len(df[df['gender'] == 'female'])
        male_contexts = len(df[df['gender'] == 'male'])
        
        print(f"\nOVERVIEW:")
        print(f"Total philosopher contexts analyzed: {total_contexts:,}")
        print(f"Female philosopher contexts: {female_contexts:,} ({female_contexts/total_contexts*100:.1f}%)")
        print(f"Male philosopher contexts: {male_contexts:,} ({male_contexts/total_contexts*100:.1f}%)")
        
        # Sentiment comparison by gender
        print(f"\nSENTIMENT COMPARISON BY GENDER:")
        print("-" * 60)
        
        gender_sentiment = df.groupby('gender').agg({
            'vader_compound': ['mean', 'std', 'count'],
            'textblob_polarity': ['mean', 'std'],
            'philosophical_sentiment': ['mean', 'std'],
            'phil_positive_words': 'mean',
            'phil_negative_words': 'mean'
        }).round(3)
        
        print(gender_sentiment)
        
        # Statistical significance test
        from scipy import stats
        
        male_scores = df[df['gender'] == 'male']['vader_compound']
        female_scores = df[df['gender'] == 'female']['vader_compound']
        
        if len(male_scores) > 0 and len(female_scores) > 0:
            t_stat, p_value = stats.ttest_ind(male_scores, female_scores)
            print(f"\nStatistical Test (VADER Compound Scores):")
            print(f"T-statistic: {t_stat:.3f}")
            print(f"P-value: {p_value:.3f}")
            print(f"Significant difference: {'Yes' if p_value < 0.05 else 'No'}")
        
        # Top positive and negative contexts
        print(f"\nTOP POSITIVE CONTEXTS (Female Philosophers):")
        print("-" * 60)
        female_positive = df[df['gender'] == 'female'].nlargest(5, 'vader_compound')
        for _, row in female_positive.iterrows():
            print(f"\n{row['philosopher']} ({row['book']}):")
            print(f"Score: {row['vader_compound']:.3f}")
            print(f"Context: {row['context'][:200]}...")
        
        print(f"\nTOP NEGATIVE CONTEXTS (Female Philosophers):")
        print("-" * 60)
        female_negative = df[df['gender'] == 'female'].nsmallest(5, 'vader_compound')
        for _, row in female_negative.iterrows():
            print(f"\n{row['philosopher']} ({row['book']}):")
            print(f"Score: {row['vader_compound']:.3f}")
            print(f"Context: {row['context'][:200]}...")

        # Male contexts: top positive and negative
        print(f"\nTOP POSITIVE CONTEXTS (Male Philosophers):")
        print("-" * 60)
        male_positive = df[df['gender'] == 'male'].nlargest(5, 'vader_compound')
        for _, row in male_positive.iterrows():
            print(f"\n{row['philosopher']} ({row['book']}):")
            print(f"Score: {row['vader_compound']:.3f}")
            print(f"Context: {row['context'][:200]}...")

        print(f"\nTOP NEGATIVE CONTEXTS (Male Philosophers):")
        print("-" * 60)
        male_negative = df[df['gender'] == 'male'].nsmallest(5, 'vader_compound')
        for _, row in male_negative.iterrows():
            print(f"\n{row['philosopher']} ({row['book']}):")
            print(f"Score: {row['vader_compound']:.3f}")
            print(f"Context: {row['context'][:200]}...")
        
        # Gender indicator analysis
        print(f"\nGENDER INDICATOR ANALYSIS:")
        print("-" * 60)
        
        gender_indicators = df.groupby('gender').agg({
            'gender_indicators': lambda x: {
                'female_terms': sum(dict(item)['female_terms'] for item in x),
                'male_terms': sum(dict(item)['male_terms'] for item in x),
                'diminutive_terms': sum(dict(item)['diminutive_terms'] for item in x),
                'authority_terms': sum(dict(item)['authority_terms'] for item in x)
            }
        })
        
        print(gender_indicators)
        
        # Temporal analysis
        print(f"\nTEMPORAL SENTIMENT TRENDS:")
        print("-" * 60)
        
        decade_sentiment = df.copy()
        decade_sentiment['decade'] = (decade_sentiment['year'] // 10) * 10
        
        temporal_analysis = decade_sentiment.groupby(['decade', 'gender'])['vader_compound'].mean().unstack()
        print(temporal_analysis)
        
        # Create visualizations
        self.create_sentiment_visualizations(df)
        
        # Save results
        df.to_csv('philosophical_sentiment_analysis.csv', index=False)
        print(f"\nResults saved to: philosophical_sentiment_analysis.csv")
    
    def create_sentiment_visualizations(self, df):
        """Create sentiment analysis visualizations"""
        plt.style.use('default')
        
        # 1. Sentiment Distribution by Gender
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # VADER Compound Scores
        df.boxplot(column='vader_compound', by='gender', ax=axes[0,0])
        axes[0,0].set_title('VADER Compound Sentiment Scores by Gender')
        axes[0,0].set_xlabel('Gender')
        axes[0,0].set_ylabel('Sentiment Score')
        
        # Philosophical Sentiment
        df.boxplot(column='philosophical_sentiment', by='gender', ax=axes[0,1])
        axes[0,1].set_title('Philosophical Sentiment Scores by Gender')
        axes[0,1].set_xlabel('Gender')
        axes[0,1].set_ylabel('Philosophical Sentiment Score')
        
        # Positive vs Negative Words (Stacked Bar)
        gender_words = df.groupby('gender')[['phil_positive_words', 'phil_negative_words']].mean()
        genders = list(gender_words.index)
        pos_means = gender_words['phil_positive_words'].values
        neg_means = gender_words['phil_negative_words'].values
        x_idx = np.arange(len(genders))
        bar_width = 0.6
        axes[1,0].bar(x_idx, neg_means, bar_width, label='Negative Words', color='#E45756', alpha=0.8)
        axes[1,0].bar(x_idx, pos_means, bar_width, bottom=neg_means, label='Positive Words', color='#4C78A8', alpha=0.9)
        axes[1,0].set_title('Average Philosophical Words by Gender (Stacked)')
        axes[1,0].set_xlabel('Gender')
        axes[1,0].set_ylabel('Average Word Count')
        axes[1,0].set_xticks(x_idx)
        axes[1,0].set_xticklabels(genders)
        axes[1,0].legend()
        axes[1,0].grid(True, axis='y', alpha=0.3)
        
        # Temporal Sentiment Composition as Scree-style Line Plot (per Gender)
        def _bucket(score: float) -> str:
            if score > 0.05:
                return 'Positive'
            if score < -0.05:
                return 'Negative'
            return 'Neutral'
        temporal_df = df.copy()
        temporal_df['decade'] = (temporal_df['year'] // 10) * 10
        temporal_df['bucket'] = temporal_df['vader_compound'].apply(_bucket)
        comp = temporal_df.groupby(['decade', 'gender', 'bucket']).size().unstack(fill_value=0)
        comp = comp.div(comp.sum(axis=1), axis=0).fillna(0)
        decades = sorted(comp.index.get_level_values('decade').unique())
        # Helper to extract series safely
        def get_series(g: str, col: str):
            try:
                s = comp.xs(g, level='gender')[col]
            except (KeyError, ValueError):
                s = pd.Series(index=decades, data=0.0)
            return s.reindex(decades).fillna(0.0).values
        # Build lines
        male_pos = get_series('male', 'Positive'); male_neu = get_series('male', 'Neutral'); male_neg = get_series('male', 'Negative')
        female_pos = get_series('female', 'Positive'); female_neu = get_series('female', 'Neutral'); female_neg = get_series('female', 'Negative')
        x_vals = np.arange(len(decades))
        axes[1,1].plot(x_vals, male_pos, '-o', color='#4C78A8', label='Male Positive')
        axes[1,1].plot(x_vals, male_neu, '-o', color='#72B7B2', label='Male Neutral')
        axes[1,1].plot(x_vals, male_neg, '-o', color='#C44E52', label='Male Negative')
        axes[1,1].plot(x_vals, female_pos, '--s', color='#F58518', label='Female Positive')
        axes[1,1].plot(x_vals, female_neu, '--s', color='#FFBE7D', label='Female Neutral')
        axes[1,1].plot(x_vals, female_neg, '--s', color='#B279A2', label='Female Negative')
        axes[1,1].set_title('Sentiment Composition Scree Plot by Decade and Gender')
        axes[1,1].set_xlabel('Decade')
        axes[1,1].set_ylabel('Share of Contexts')
        axes[1,1].set_xticks(x_vals)
        axes[1,1].set_xticklabels(decades, rotation=45)
        axes[1,1].set_ylim(0, 1)
        axes[1,1].grid(True, axis='y', alpha=0.3)
        axes[1,1].legend(ncol=2, fontsize=8)
        # Also save a dedicated scree figure for clarity
        fig_scree, ax_scree = plt.subplots(figsize=(14, 8))
        ax_scree.plot(x_vals, male_pos, '-o', color='#4C78A8', label='Male Positive')
        ax_scree.plot(x_vals, male_neu, '-o', color='#72B7B2', label='Male Neutral')
        ax_scree.plot(x_vals, male_neg, '-o', color='#C44E52', label='Male Negative')
        ax_scree.plot(x_vals, female_pos, '--s', color='#F58518', label='Female Positive')
        ax_scree.plot(x_vals, female_neu, '--s', color='#FFBE7D', label='Female Neutral')
        ax_scree.plot(x_vals, female_neg, '--s', color='#B279A2', label='Female Negative')
        ax_scree.set_title('Temporal Sentiment Composition Scree Plot by Decade and Gender')
        ax_scree.set_xlabel('Decade')
        ax_scree.set_ylabel('Share of Contexts')
        ax_scree.set_xticks(x_vals)
        ax_scree.set_xticklabels(decades, rotation=45)
        ax_scree.set_ylim(0, 1)
        ax_scree.grid(True, axis='y', alpha=0.3)
        ax_scree.legend(ncol=2)
        plt.tight_layout()
        plt.savefig('temporal_sentiment_scree.png', dpi=300, bbox_inches='tight')
        plt.close(fig_scree)
        
        plt.tight_layout()
        plt.savefig('sentiment_analysis_by_gender.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Individual Philosopher Sentiment Analysis (Bubble Chart with Names)
        fig, ax = plt.subplots(figsize=(16, 10))
        agg = df.groupby(['philosopher', 'gender'])['vader_compound'].agg(['mean', 'count']).reset_index()
        agg.rename(columns={'mean': 'avg_sentiment', 'count': 'mention_count'}, inplace=True)
        # Ensure all female philosophers present are plotted, plus top N males by count
        females = agg[agg['gender'] == 'female']
        top_males = agg[agg['gender'] == 'male'].nlargest(25, 'mention_count')
        plot_df = pd.concat([females, top_males], ignore_index=True).drop_duplicates(subset=['philosopher'])
        if plot_df.empty:
            plot_df = agg
        # Size scaling
        max_count = max(1, plot_df['mention_count'].max())
        sizes = (plot_df['mention_count'] / max_count) * 1800 + 100
        # Deterministic jitter for y to reduce overlap of small counts
        def jitter(name: str) -> float:
            return ((abs(hash(name)) % 100) / 1000.0) - 0.05
        x_vals = plot_df['avg_sentiment'].values
        y_vals = np.log1p(plot_df['mention_count'].values) + np.array([jitter(n) for n in plot_df['philosopher']])
        colors = np.where(plot_df['gender'] == 'female', '#E24A33', '#4C78A8')
        sc = ax.scatter(x_vals, y_vals, s=sizes, c=colors, alpha=0.7, edgecolor='white', linewidth=0.5)
        # Labels with collision avoidance
        texts = []
        for xs, ys, name in zip(x_vals, y_vals, plot_df['philosopher']):
            texts.append(ax.text(xs, ys, name, fontsize=9))
        try:
            from adjustText import adjust_text
            adjust_text(texts, x=x_vals, y=y_vals, ax=ax, only_move={'points':'y', 'texts':'xy'},
                        arrowprops=dict(arrowstyle='-', color='gray', lw=0.5),
                        force_text=0.3, force_points=0.2, expand_text=(1.02, 1.15))
        except Exception:
            # Fallback: simple vertical offsets to reduce overlap
            for i, t in enumerate(texts):
                t.set_y(t.get_position()[1] + (0.03 * ((i % 7) - 3)))
        ax.set_xlabel('Average Sentiment (VADER Compound)')
        ax.set_ylabel('Log(1 + Mention Count)')
        ax.set_title('Individual Philosopher Sentiment (Bubble = Mentions, Color = Gender)')
        ax.set_xlim(-1.0, 1.0)
        ax.grid(True, alpha=0.3)
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor='#E24A33', label='Female'), Patch(facecolor='#4C78A8', label='Male')]
        ax.legend(handles=legend_elements, title='Gender')
        plt.tight_layout()
        plt.savefig('individual_philosopher_sentiment.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("Visualizations saved:")
        print("- sentiment_analysis_by_gender.png")
        print("- individual_philosopher_sentiment.png")

    def load_from_csv(self, csv_path: str) -> pd.DataFrame:
        """Load precomputed analysis results from CSV and coerce types safely"""
        if not os.path.exists(csv_path):
            print(f"CSV not found: {csv_path}")
            return pd.DataFrame()
        df = pd.read_csv(csv_path)
        # Coerce basic types
        if 'year' in df.columns:
            with np.errstate(invalid='ignore'):
                df['year'] = pd.to_numeric(df['year'], errors='coerce').fillna(0).astype(int)
        if 'vader_compound' in df.columns:
            df['vader_compound'] = pd.to_numeric(df['vader_compound'], errors='coerce')
        if 'philosophical_sentiment' in df.columns:
            df['philosophical_sentiment'] = pd.to_numeric(df['philosophical_sentiment'], errors='coerce')
        for col in ['phil_positive_words', 'phil_negative_words']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        # Parse gender_indicators column if present as string
        if 'gender_indicators' in df.columns and df['gender_indicators'].dtype == object:
            def _parse_indicators(x):
                if isinstance(x, dict):
                    return x
                try:
                    val = ast.literal_eval(str(x))
                    return val if isinstance(val, dict) else {'female_terms': 0, 'male_terms': 0, 'diminutive_terms': 0, 'authority_terms': 0}
                except Exception:
                    return {'female_terms': 0, 'male_terms': 0, 'diminutive_terms': 0, 'authority_terms': 0}
            df['gender_indicators'] = df['gender_indicators'].apply(_parse_indicators)
        # Ensure gender exists
        if 'gender' in df.columns:
            df['gender'] = df['gender'].fillna('unknown')
        return df

def main():
    """Main function to run the sentiment analysis"""
    print("PHILOSOPHICAL SENTIMENT ANALYZER")
    parser = argparse.ArgumentParser(description='Philosophical sentiment analysis and visualization')
    parser.add_argument('--input-csv', type=str, default='', help='Path to precomputed CSV to load')
    parser.add_argument('--visuals-only', action='store_true', help='Only render visualizations from input CSV')
    parser.add_argument('--include-1993', action='store_true', help='Augment dataset with 1993 Copleston PDF before visuals/report')
    # Parse args but ignore unknown ones (e.g., Jupyter's -f ...)
    args, _unknown = parser.parse_known_args()

    print("Analyzing sentiment differences between male and female philosophers...")
    analyzer = PhilosophicalSentimentAnalyzer()

    if args.input_csv:
        df = analyzer.load_from_csv(args.input_csv)
        if df.empty:
            print("No data loaded from CSV. Exiting.")
            return
        if args.include_1993:
            df = analyzer.augment_with_copleston_1993(df)
        if args.visuals_only:
            analyzer.create_sentiment_visualizations(df)
            print("Visuals generated from CSV.")
            return
        # Otherwise, print report and visuals from CSV
        analyzer.create_sentiment_analysis_report(df)
        return

    # Fallback: process books directly
    df = analyzer.analyze_all_books()
    if df.empty:
        print("No data found. Check file paths and content.")
        return
    analyzer.create_sentiment_analysis_report(df)

if __name__ == "__main__":
    main()

