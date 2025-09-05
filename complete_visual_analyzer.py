import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats
import subprocess
import sys

def install_dependencies():
    try:
        import pdfplumber
        import seaborn
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfplumber", "seaborn"])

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
    except Exception as e:
        print(f"PDF conversion failed: {e}")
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

def process_all_books():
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
    df.to_csv('complete_analysis_results.csv', index=False)
    return df

def create_all_visualizations(df):
    total_mentions = df['mentions'].sum()
    philosopher_totals = df.groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    
    plt.style.use('default')
    
    # Q1: Top Philosophers Bar Chart
    fig, ax = plt.subplots(figsize=(12, 8))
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
    plt.savefig('q1_top_philosophers.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Q2: Temporal Trends Line Chart
    fig, ax = plt.subplots(figsize=(14, 8))
    decade_data = df.copy()
    decade_data['decade'] = (decade_data['year'] // 10) * 10
    
    top_philosophers = philosopher_totals.head(8).index
    for phil in top_philosophers:
        phil_decades = decade_data[decade_data['philosopher'] == phil].groupby('decade')['mentions'].sum()
        if len(phil_decades) > 1:
            ax.plot(phil_decades.index, phil_decades.values, marker='o', label=phil, linewidth=2)
    
    ax.set_xlabel('Decade')
    ax.set_ylabel('Number of Mentions')
    ax.set_title('Q2: Philosopher Prominence Over Time (1547-1993)')
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('q2_temporal_trends.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Q3: Period Focus Pie Chart
    fig, ax = plt.subplots(figsize=(10, 8))
    period_totals = df.groupby('period')['mentions'].sum()
    period_pcts = (period_totals / total_mentions) * 100
    
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
    wedges, texts, autotexts = ax.pie(period_pcts.values, labels=period_pcts.index, 
                                      autopct='%1.1f%%', colors=colors, startangle=90)
    
    ax.set_title('Q3: Philosophical Period Distribution (1547-1993)')
    
    plt.tight_layout()
    plt.savefig('q3_period_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Q4: Gender Comparison Scatterplot with Names
    fig, ax = plt.subplots(figsize=(14, 10))
    
    male_data = df[df['gender'] == 'male'].groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    female_data = df[df['gender'] == 'female'].groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    
    male_pcts = (male_data / total_mentions) * 100
    female_pcts = (female_data / total_mentions) * 100
    
    # Plot male philosophers
    x_male = range(len(male_pcts))
    ax.scatter(x_male, male_pcts, color='blue', s=100, alpha=0.7, label='Male Philosophers')
    
    # Add male names
    for i, (name, pct) in enumerate(zip(male_pcts.index, male_pcts.values)):
        if pct > 0.5:  # Only label significant philosophers
            ax.annotate(name, (i, pct), xytext=(5, 5), textcoords='offset points', 
                       fontsize=8, ha='left', rotation=15)
    
    # Plot female philosophers
    x_female = range(len(male_pcts), len(male_pcts) + len(female_pcts))
    ax.scatter(x_female, female_pcts, color='red', s=100, alpha=0.7, label='Female Philosophers')
    
    # Add female names
    for i, (name, pct) in enumerate(zip(female_pcts.index, female_pcts.values)):
        ax.annotate(name, (len(male_pcts) + i, pct), xytext=(5, 5), 
                   textcoords='offset points', fontsize=8, ha='left', rotation=15)
    
    ax.set_xlabel('Philosophers (Ranked by Mentions)')
    ax.set_ylabel('Percentage of Total Mentions')
    ax.set_title('Q4: Gender Comparison Scatterplot - All Philosophers (1547-1993)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_yscale('log')
    
    plt.tight_layout()
    plt.savefig('q4_gender_scatterplot.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Philosopher Prominence Heatmap
    fig, ax = plt.subplots(figsize=(16, 12))
    
    # Create heatmap data
    heatmap_data = df.pivot_table(values='mentions', index='philosopher', columns='year', fill_value=0)
    
    # Filter to top 20 philosophers for readability
    top20_philosophers = philosopher_totals.head(20).index
    heatmap_filtered = heatmap_data.loc[top20_philosophers]
    
    sns.heatmap(heatmap_filtered, cmap='YlOrRd', cbar_kws={'label': 'Number of Mentions'}, 
                linewidths=0.5, ax=ax)
    
    ax.set_title('Philosopher Prominence Heatmap Across All Books (1547-1993)')
    ax.set_xlabel('Publication Year')
    ax.set_ylabel('Philosophers')
    
    plt.tight_layout()
    plt.savefig('philosopher_prominence_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("All visualizations created successfully!")

def generate_statistical_analysis(df):
    total_mentions = df['mentions'].sum()
    philosopher_totals = df.groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    
    print("\n" + "="*60)
    print("COMPLETE STATISTICAL ANALYSIS (1547-1993)")
    print("="*60)
    
    print(f"\nDATASET OVERVIEW:")
    print(f"Books analyzed: {df['book'].nunique()}")
    print(f"Years span: {df['year'].min()}-{df['year'].max()}")
    print(f"Total philosopher mentions: {total_mentions:,}")
    print(f"Unique philosophers: {df['philosopher'].nunique()}")
    
    print(f"\nQ1: TOP PHILOSOPHERS (Statistical Analysis)")
    print("-" * 50)
    for i, (phil, count) in enumerate(philosopher_totals.head(15).items(), 1):
        pct = (count / total_mentions) * 100
        books_count = df[df['philosopher'] == phil]['book'].nunique()
        period = get_period(phil)
        print(f"{i:2d}. {phil:20} | {pct:5.2f}% | Books: {books_count:2d} | Total: {count:4d} | {period}")
    
    print(f"\nQ2: TEMPORAL TRENDS (Correlation Analysis)")
    print("-" * 50)
    decade_data = df.copy()
    decade_data['decade'] = (decade_data['year'] // 10) * 10
    
    for phil in philosopher_totals.head(10).index:
        phil_decades = decade_data[decade_data['philosopher'] == phil].groupby('decade')['mentions'].sum()
        if len(phil_decades) > 2:
            correlation, p_value = stats.pearsonr(phil_decades.index, phil_decades.values)
            trend = "increasing" if correlation > 0.3 else "decreasing" if correlation < -0.3 else "stable"
            print(f"{phil:20} | {trend:10} | Correlation: {correlation:+.3f} | p-value: {p_value:.3f}")
    
    print(f"\nQ3: PERIOD ANALYSIS (Distribution)")
    print("-" * 50)
    period_stats = df.groupby('period')['mentions'].agg(['sum', 'mean', 'std']).round(2)
    period_pcts = (period_stats['sum'] / total_mentions) * 100
    
    for period in period_stats.index:
        print(f"{period.upper():12} | {period_pcts[period]:5.1f}% | Mean: {period_stats.loc[period, 'mean']:6.1f} | Std: {period_stats.loc[period, 'std']:6.1f}")
    
    print(f"\nQ4: GENDER ANALYSIS (Statistical Comparison)")
    print("-" * 50)
    gender_stats = df.groupby('gender')['mentions'].agg(['sum', 'count', 'mean']).round(2)
    
    for gender in gender_stats.index:
        total_pct = (gender_stats.loc[gender, 'sum'] / total_mentions) * 100
        philosopher_count = df[df['gender'] == gender]['philosopher'].nunique()
        avg_mentions = gender_stats.loc[gender, 'mean']
        print(f"{gender.upper():8} | {total_pct:5.1f}% | Philosophers: {philosopher_count:2d} | Avg mentions: {avg_mentions:6.1f}")
    
    # Chi-square test for gender representation
    male_mentions = gender_stats.loc['male', 'sum']
    female_mentions = gender_stats.loc['female', 'sum']
    chi2, p_value = stats.chisquare([male_mentions, female_mentions])
    print(f"\nGender representation chi-square test: χ² = {chi2:.2f}, p-value = {p_value:.2e}")
    
    print(f"\nTop Female Philosophers:")
    female_top = df[df['gender'] == 'female'].groupby('philosopher')['mentions'].sum().sort_values(ascending=False)
    for phil, count in female_top.items():
        pct = (count / total_mentions) * 100
        print(f"  {phil:25} | {pct:.3f}% | {count:3d} mentions")

def main():
    print("Processing all books from 1547-1993...")
    df = process_all_books()
    
    print("\nGenerating statistical analysis...")
    generate_statistical_analysis(df)
    
    print("\nCreating visualizations...")
    create_all_visualizations(df)
    
    print("\nAnalysis complete! Files created:")
    print("- complete_analysis_results.csv")
    print("- q1_top_philosophers.png")
    print("- q2_temporal_trends.png") 
    print("- q3_period_distribution.png")
    print("- q4_gender_scatterplot.png")
    print("- philosopher_prominence_heatmap.png")

if __name__ == "__main__":
    main()