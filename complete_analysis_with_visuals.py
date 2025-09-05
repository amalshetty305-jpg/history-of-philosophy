import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import subprocess
import sys

def install_dependencies():
    try:
        import pdfplumber
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfplumber"])

def convert_pdf_to_text(pdf_path):
    try:
        import pdfplumber
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except:
        return ""

def clean_text(text):
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
    replacements = {'philofopher': 'philosopher', 'æ': 'ae', 'ſ': 's'}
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

def process_books():
    install_dependencies()
    
    base_dir = r"c:\Users\amals\Downloads\all the books"
    all_files = os.listdir(base_dir)
    book_files = [f for f in all_files if f.endswith(('.pdf', '.txt')) and f.startswith(('1', '2'))]
    
    philosophers = ['Kant', 'Aristotle', 'Plato', 'Hegel', 'Descartes', 'Hume', 'Spinoza', 'Locke', 'Leibniz', 'Fichte', 'Hobbes', 'Socrates', 'Berkeley', 'Schelling', 'Mill', 'Nietzsche', 'Russell', 'Bergson', 'Marx', 'Bentham', 'Peirce', 'Dewey', 'Aquinas', 'Augustine', 'Hypatia', 'Theodora', 'Harriet Martineau', 'Mary Whiton Calkins', 'George Eliot', 'Catherine of Siena', 'Simone de Beauvoir']
    
    patterns = [re.compile(rf'\b{name}\b', re.IGNORECASE) for name in philosophers]
    all_results = []
    
    for book_file in sorted(book_files):
        file_path = os.path.join(base_dir, book_file)
        print(f"Processing: {book_file}")
        
        year_match = re.search(r'(\d{4})', book_file)
        year = int(year_match.group(1)) if year_match else 1900
        
        if file_path.endswith('.pdf'):
            text = convert_pdf_to_text(file_path)
        else:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            except:
                try:
                    with open(file_path, 'r', encoding='latin-1') as f:
                        text = f.read()
                except:
                    continue
        
        if not text:
            continue
            
        text = clean_text(text)
        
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
    df.to_csv('complete_results.csv', index=False)
    return df

def analyze_and_visualize(df):
    total_mentions = df['mentions'].sum()
    philosopher_totals = df.groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    
    print("\n" + "="*80)
    print("COMPLETE PHILOSOPHY ANALYSIS (1547-1993)")
    print("="*80)
    
    print(f"\nOVERVIEW:")
    print(f"Books: {df['book'].nunique()} | Years: {df['year'].min()}-{df['year'].max()} | Total mentions: {total_mentions:,}")
    
    # Q1 Analysis and Visualization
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
    plt.savefig('Q1_top_philosophers.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    for i, (phil, count) in enumerate(top15.items(), 1):
        pct = (count / total_mentions) * 100
        books_count = df[df['philosopher'] == phil]['book'].nunique()
        period = get_period(phil)
        print(f"{i:2d}. {phil:20} | {pct:5.2f}% | Books: {books_count:2d} | Total: {count:4d} | {period}")
    
    # Q2 Analysis and Visualization
    print(f"\nQ2: TEMPORAL TRENDS")
    print("-" * 50)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    decade_data = df.copy()
    decade_data['decade'] = (decade_data['year'] // 10) * 10
    
    top8 = philosopher_totals.head(8).index
    colors = plt.cm.tab10(np.linspace(0, 1, len(top8)))
    
    for phil, color in zip(top8, colors):
        phil_decades = decade_data[decade_data['philosopher'] == phil].groupby('decade')['mentions'].sum()
        if len(phil_decades) > 1:
            ax.plot(phil_decades.index, phil_decades.values, marker='o', label=phil, linewidth=2, color=color)
            
            # Calculate trend
            decades = list(phil_decades.index)
            mentions = list(phil_decades.values)
            if len(decades) > 1:
                trend_slope = (mentions[-1] - mentions[0]) / (decades[-1] - decades[0])
                trend = "rising" if trend_slope > 5 else "declining" if trend_slope < -5 else "stable"
                print(f"{phil:20} | {trend:8} | Slope: {trend_slope:+6.1f} mentions/decade")
    
    ax.set_xlabel('Decade')
    ax.set_ylabel('Number of Mentions')
    ax.set_title('Q2: Philosopher Prominence Over Time (1547-1993)')
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('Q2_temporal_trends.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Q3 Analysis and Visualization
    print(f"\nQ3: PERIOD DISTRIBUTION")
    print("-" * 50)
    
    fig, ax = plt.subplots(figsize=(10, 8))
    period_totals = df.groupby('period')['mentions'].sum()
    period_pcts = (period_totals / total_mentions) * 100
    
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
    wedges, texts, autotexts = ax.pie(period_pcts.values, labels=period_pcts.index, 
                                      autopct='%1.1f%%', colors=colors, startangle=90)
    
    ax.set_title('Q3: Philosophical Period Distribution (1547-1993)')
    
    plt.tight_layout()
    plt.savefig('Q3_period_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    for period in period_totals.index:
        pct = period_pcts[period]
        philosopher_count = df[df['period'] == period]['philosopher'].nunique()
        print(f"{period.upper():12} | {pct:5.1f}% | Philosophers: {philosopher_count:2d}")
    
    # Q4 Analysis and Visualization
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
    plt.savefig('Q4_gender_scatterplot.png', dpi=300, bbox_inches='tight')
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
    plt.savefig('philosopher_prominence_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("\n" + "="*50)
    print("ALL VISUALIZATIONS CREATED!")
    print("="*50)
    print("Files generated:")
    print("- complete_results.csv")
    print("- Q1_top_philosophers.png")
    print("- Q2_temporal_trends.png")
    print("- Q3_period_distribution.png")
    print("- Q4_gender_scatterplot.png")
    print("- philosopher_prominence_heatmap.png")

def main():
    print("Processing all books from 1547-1993...")
    df = process_books()
    
    print("\nAnalyzing data and creating visualizations...")
    analyze_and_visualize(df)

if __name__ == "__main__":
    main()