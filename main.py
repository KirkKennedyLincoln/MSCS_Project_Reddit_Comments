import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

from cleaning_and_analysis import CleanerAndAnalysis


def main():
    caa = CleanerAndAnalysis()

    # Perform raw analysis
    caa.analysis()
    
    # perform positive/neutral/negative sentiment
    caa.positive_negative_sentiment(kind='exp')
    caa.positive_negative_sentiment(kind='csc')

    # perform nerd sentiment using custom word sets
    caa.nerd_sentiment_analysis(kind='exp')
    caa.nerd_sentiment_analysis(kind='csc')
    
    # combine both dataframes in to one
    df = pd.concat([caa.csc_df, caa.exp_df], ignore_index=True)
    df.dropna(how='any')
    
    # drop columns after all analysis to prepare for visualization
    df.drop(columns=['ID', 'ParentID', 'Created', 'Edited', 'Body'])

    # force out any non-bool values for the correlation function
    df = df.select_dtypes(include=bool)

    # simply utilize built in corr method to provide linear relationships
    # opposed to using tools like pivot_table, crosstab, etc.
    sns.heatmap(df.corr(), annot=True)
    plt.title('CSCareerQuestions vs. ExperiencedDevs Sentiment on Agentic AI')

    plt.show()


if __name__ == '__main__':
    main()
