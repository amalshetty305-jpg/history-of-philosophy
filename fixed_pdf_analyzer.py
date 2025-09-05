import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import subprocess
import sys

def install_pdf_dependencies():
    """Install PDF processing dependencies"""
    try:
        import pdfplumber
        print("pdfplumber already installed")
    except ImportError:
        print("Installing pdfplumber...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfplumber"])
        print("pdfplumber installed successfully")

def convert_pdf_to_text(pdf_path):
    """Convert PDF to text with error handling"""
    try:
        import pdfplumber
        print(f"Converting PDF: {os.path.basename(pdf_path)}")
        text = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            print(f"Total pages: {total_pages}")
            
            for i, page in enumerate(pdf.pages):
                if i % 100 == 0:
                    print(f"Processing page {i+1}/{total_pages}...")
                
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Error on page {i+1}: {e}")
                    continue
        
        print(f"PDF conversion complete. Text length: {len(text):,} characters")
        return text
        
    except ImportError:
        print("pdfplumber not available. Installing...")
        install_pdf_dependencies()
        return convert_pdf_to_text(pdf_path)
    except Exception as e:
        print(f"PDF conversion failed for {os.path.basename(pdf_path)}: {e}")
        return ""

def clean_text(text):
    """Clean OCR artifacts"""
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
    text = re.sub(r'\n\s*[A-Z\s]{10,}\s*\n', '\n', text)
    
    replacements = {
        'philofopher': 'philosopher', 'philofophy': 'philosophy',
        'vertue': 'virtue', 'æ': 'ae', 'œ': 'oe', 'ſ': 's',
        'hiftory': 'history', 'reafon': 'reason'
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    return re.sub(r'\s+', ' ', text).strip()

def get_period(philosopher):
    periods = {
        'ancient': ['Aristotle', 'Plato', 'Socrates', 'Hypatia'],
        'medieval': ['Aquinas', 'Augustine', 'Catherine of Siena'],
        'early_modern': ['Descartes', 'Spinoza', 'Locke', 'Hume', 'Berkeley', 'Leibniz', 'Hobbes'],
        'modern': ['Kant', 'Hegel', 'Fichte', 'Schelling', 'Mill', 'Nietzsche', 'Marx', 'Bentham'],
        'contemporary': ['Russell', 'Bergson', 'Peirce', 'Dewey', 'Simone de Beauvoir']
    }
    for period, names in periods.items():
        if philosopher in names:
            return period
    return 'unknown'

def get_gender(philosopher):
    female_philosophers = ['Hypatia', 'Theodora', 'Harriet Martineau', 'Mary Whiton Calkins', 'George Eliot', 'Catherine of Siena', 'Simone de Beauvoir']
    return 'female' if philosopher in female_philosophers else 'male'

def process_all_books():
    """Process all books including PDFs with proper error handling"""
    print("Installing PDF dependencies...")
    install_pdf_dependencies()
    
    base_dir = r"c:\Users\amals\Downloads\all the books"
    all_files = os.listdir(base_dir)
    
    # Separate PDF and text files
    pdf_files = [f for f in all_files if f.endswith('.pdf') and f.startswith(('1', '2'))]
    txt_files = [f for f in all_files if f.endswith('.txt') and f.startswith(('1', '2'))]
    
    print(f"Found {len(pdf_files)} PDF files: {pdf_files}")
    print(f"Found {len(txt_files)} text files")
    
    book_files = sorted(txt_files + pdf_files)
    
    philosophers = ['Kant', 'Aristotle', 'Plato', 'Hegel', 'Descartes', 'Hume', 'Spinoza', 'Locke', 'Leibniz', 'Fichte', 'Hobbes', 'Socrates', 'Berkeley', 'Schelling', 'Mill', 'Nietzsche', 'Russell', 'Bergson', 'Marx', 'Bentham', 'Peirce', 'Dewey', 'Aquinas', 'Augustine', 'Hypatia', 'Theodora', 'Harriet Martineau', 'Mary Whiton Calkins', 'George Eliot', 'Catherine of Siena', 'Simone de Beauvoir']
    
    patterns = [re.compile(rf'\b{name}\b', re.IGNORECASE) for name in philosophers]
    all_results = []
    processed_books = []
    
    for book_file in book_files:
        file_path = os.path.join(base_dir, book_file)
        
        if not os.path.exists(file_path):
            print(f"File not found: {book_file}")
            continue
            
        print(f"\nProcessing: {book_file}")
        
        year_match = re.search(r'(\d{4})', book_file)
        year = int(year_match.group(1)) if year_match else 1900
        
        # Read text based on file type
        text = ""
        if file_path.endswith('.pdf'):
            text = convert_pdf_to_text(file_path)
        else:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            except UnicodeDecodeError:
                try:
                    with open(file_path, 'r', encoding='latin-1') as f:
                        text = f.read()
                except Exception as e:
                    print(f"Error reading {book_file}: {e}")
                    continue
        
        if not text or len(text) < 1000:
            print(f"No text or insufficient text extracted from {book_file}")
            continue
        
        processed_books.append(book_file)
        text = clean_text(text)
        print(f"Cleaned text length: {len(text):,} characters")
        
        # Find philosophers
        for i, pattern in enumerate(patterns):
            matches = pattern.findall(text)
            if matches:
                all_results.append({
                    'book': book_file,
                    'year': year,
                    'philosopher': philosophers[i],
                    'mentions': len(matches),
                    'period': get_period(philosophers[i]),
                    'gender': get_gender(philosophers[i])
                })
    
    df = pd.DataFrame(all_results)
    df.to_csv('fixed_complete_results.csv', index=False)
    
    print(f"\n" + "="*60)
    print(f"PROCESSING SUMMARY")
    print(f"="*60)
    print(f"Books successfully processed: {len(processed_books)}")
    print(f"Year range: {df['year'].min()}-{df['year'].max()}")
    print(f"Total mentions found: {df['mentions'].sum():,}")
    
    return df

def create_visualizations_and_analysis(df):
    """Create all visualizations and statistical analysis"""
    total_mentions = df['mentions'].sum()
    philosopher_totals = df.groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    
    print("\n" + "="*80)
    print("COMPLETE PHILOSOPHY ANALYSIS WITH PDF PROCESSING")
    print("="*80)
    
    print(f"\nOVERVIEW:")
    print(f"Books: {df['book'].nunique()} | Years: {df['year'].min()}-{df['year'].max()} | Total mentions: {total_mentions:,}")
    
    # Q1: Top Philosophers
    print(f"\nQ1: TOP PHILOSOPHERS")
    print("-" * 50)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    top15 = philosopher_totals.head(15)
    top15_pct = (top15 / total_mentions) * 100
    
    bars = ax.bar(range(len(top15)), top15_pct, color='steelblue', alpha=0.8)
    ax.set_xlabel('Philosophers')
    ax.set_ylabel('Percentage of Total Mentions')
    ax.set_title('Q1: Top 15 Philosophers by Mention Percentage (1547-1993)')
    ax.set_xticks(range(len(top15)))
    ax.set_xticklabels(top15.index, rotation=45, ha='right')
    
    for bar, pct in zip(bars, top15_pct):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                f'{pct:.1f}%', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('Q1_top_philosophers_fixed.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    for i, (phil, count) in enumerate(top15.items(), 1):
        pct = (count / total_mentions) * 100
        books_count = df[df['philosopher'] == phil]['book'].nunique()
        period = get_period(phil)
        print(f"{i:2d}. {phil:20} | {pct:5.2f}% | Books: {books_count:2d} | Total: {count:4d} | {period}")
    
    # Q4: Gender Scatterplot with Names
    print(f"\nQ4: GENDER ANALYSIS")
    print("-" * 50)
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    male_data = df[df['gender'] == 'male'].groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    female_data = df[df['gender'] == 'female'].groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    
    male_pcts = (male_data / total_mentions) * 100
    female_pcts = (female_data / total_mentions) * 100
    
    # Plot male philosophers
    x_male = range(len(male_pcts))
    ax.scatter(x_male, male_pcts, color='blue', s=120, alpha=0.7, label='Male Philosophers')
    
    # Add male names
    for i, (name, pct) in enumerate(zip(male_pcts.index, male_pcts.values)):
        if pct > 0.3:
            ax.annotate(name, (i, pct), xytext=(5, 5), textcoords='offset points', 
                       fontsize=9, ha='left', rotation=20, fontweight='bold')
    
    # Plot female philosophers
    x_female = range(len(male_pcts), len(male_pcts) + len(female_pcts))
    ax.scatter(x_female, female_pcts, color='red', s=120, alpha=0.7, label='Female Philosophers')
    
    # Add female names
    for i, (name, pct) in enumerate(zip(female_pcts.index, female_pcts.values)):
        ax.annotate(name, (len(male_pcts) + i, pct), xytext=(5, 5), 
                   textcoords='offset points', fontsize=9, ha='left', rotation=20, fontweight='bold')
    
    ax.set_xlabel('Philosophers (Ranked by Mentions)')
    ax.set_ylabel('Percentage of Total Mentions')
    ax.set_title('Q4: Gender Comparison Scatterplot - All Philosophers (1547-1993)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_yscale('log')
    
    plt.tight_layout()
    plt.savefig('Q4_gender_scatterplot_fixed.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Gender statistics
    gender_totals = df.groupby('gender')['mentions'].sum()
    male_pct = (gender_totals.get('male', 0) / total_mentions) * 100
    female_pct = (gender_totals.get('female', 0) / total_mentions) * 100
    
    print(f"Male philosophers: {male_pct:.1f}% | Female philosophers: {female_pct:.1f}%")
    
    print(f"\nTop Female Philosophers:")
    for i, (phil, count) in enumerate(female_data.items(), 1):
        pct = (count / total_mentions) * 100
        books_count = df[df['philosopher'] == phil]['book'].nunique()
        print(f"  {i}. {phil:25} | {pct:.3f}% | {count:3d} mentions | {books_count:2d} books")
    
    # Philosopher Prominence Heatmap
    print(f"\nCreating Philosopher Prominence Heatmap...")
    
    fig, ax = plt.subplots(figsize=(18, 12))
    
    # Create heatmap data
    heatmap_data = df.pivot_table(values='mentions', index='philosopher', columns='year', fill_value=0)
    
    # Filter to top 20 philosophers
    top20_philosophers = philosopher_totals.head(20).index
    heatmap_filtered = heatmap_data.loc[top20_philosophers]
    
    # Create heatmap
    im = ax.imshow(heatmap_filtered.values, cmap='YlOrRd', aspect='auto')
    
    # Set ticks and labels
    ax.set_xticks(range(len(heatmap_filtered.columns)))
    ax.set_xticklabels(heatmap_filtered.columns, rotation=45, ha='right')
    ax.set_yticks(range(len(heatmap_filtered.index)))
    ax.set_yticklabels(heatmap_filtered.index)
    
    ax.set_title('Philosopher Prominence Heatmap Across All Books (1547-1993)', fontsize=16, pad=20)
    ax.set_xlabel('Publication Year', fontsize=12)
    ax.set_ylabel('Philosophers', fontsize=12)
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label('Number of Mentions', fontsize=12)
    
    plt.tight_layout()
    plt.savefig('philosopher_prominence_heatmap_fixed.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE WITH PDF PROCESSING!")
    print("="*60)
    print("Files generated:")
    print("- fixed_complete_results.csv")
    print("- Q1_top_philosophers_fixed.png")
    print("- Q4_gender_scatterplot_fixed.png")
    print("- philosopher_prominence_heatmap_fixed.png")

def main():
    print("Processing all books from 1547-1993 with PDF support...")
    df = process_all_books()
    
    if df.empty:
        print("No data processed. Check file paths and PDF conversion.")
        return
    
    print("\nCreating visualizations and analysis...")
    create_visualizations_and_analysis(df)

if __name__ == "__main__":
    main()