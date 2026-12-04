import json
import string
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


class CleanerAndAnalysis:
    def __init__(self):
        # initialize state containers
        self.positives = []
        self.negatives = []
        self.exp_data = {}
        self.csc_data = {}
        self.exp_df = pd.DataFrame()
        self.csc_df = pd.DataFrame()
        self.df = pd.DataFrame()
        # state initialization functions
        self.initialize_raw_data()
        self.initialize_sentiment_files()
        self.initialize_dataframes()

    def analysis(self):
        # use max functions to sort out largest comment length
        exp_longest_comment = self.exp_df.groupby('ParentID').value_counts().max()
        csc_longest_comment = self.csc_df.groupby('ParentID').value_counts().max()
        longest_comment = max(exp_longest_comment, csc_longest_comment)
        print(f"Largest comment thread: {longest_comment}\n")
        # zip up each dataset to find longest comment
        # using the raw data sets are fine because our cleaning merely strips out na's
        max_comment_len = 0
        for exp_comment, csc_comment in zip(self.exp_data, self.csc_data):
            exp_len = len(exp_comment.get("Body", "").split(" "))
            csc_len = len(csc_comment.get("Body", "").split(" "))
            candidate = max(exp_len, csc_len)

            if candidate > max_comment_len:
                max_comment_len = candidate

        print(f"Longest comment body: {max_comment_len}\n")
        print(f"Oldest comment: {self.exp_df['Created'].min()}\n")
        print(f"Newest comment: {self.exp_df['Created'].max()}\n")

        print(f"How many comments were edited in ExeriencedDevs: {len(self.exp_df[self.exp_df['Edited'] != "None"])}\n")
        print(f"How many comments were edited in CSCareerQuestions: {len(self.csc_df[self.csc_df['Edited'] != "None"])}\n")

    def initialize_raw_data(self):
        with open(
            'reddit_submissions_2026-12-02 17:46:30.949645experienced_devs_prod',
            'r'
        ) as ef, open(
            'reddit_submissions_2026-12-02 17:46:30.949645cscareer_questions_prod',
            'r'
        ) as cf:
            self.exp_data = json.loads(ef.read())
            self.csc_data = json.loads(cf.read())
            ef.close()
            cf.close()

    def initialize_sentiment_files(self):
        with open(
            'positive_words.txt',
            'r', encoding='utf8'
        ) as positive_file, open(
            'negative_words.txt',
            'r', encoding='utf8'
        ) as negative_file:
            self.positives = positive_file.read().split('\n')
            self.negatives = negative_file.read().split('\n')

    def initialize_dataframes(self):
        # create data frames and provide new columns
        self.exp_df = pd.DataFrame(self.exp_data)
        self.csc_df = pd.DataFrame(self.csc_data)
        self.exp_df['Positive'] = [False] * len(self.exp_df)
        self.exp_df['Negative'] = [False] * len(self.exp_df)
        self.exp_df['Neutral'] = [False] * len(self.exp_df)
        self.exp_df['Autocomplete'] = [False] * len(self.exp_df)
        self.exp_df['god'] = [False] * len(self.exp_df)
        self.exp_df['NeverTake'] = [False] * len(self.exp_df)
        self.exp_df['Take'] = [False] * len(self.exp_df)
        self.csc_df['Positive'] = [False] * len(self.csc_df)
        self.csc_df['Negative'] = [False] * len(self.csc_df)
        self.csc_df['Neutral'] = [False] * len(self.csc_df)
        self.csc_df['Autocomplete'] = [False] * len(self.csc_df)
        self.csc_df['god'] = [False] * len(self.csc_df)
        self.csc_df['NeverTake'] = [False] * len(self.csc_df)
        self.csc_df['Take'] = [False] * len(self.csc_df)
        self.exp_df = self.exp_df.dropna(how='any')
        self.csc_df = self.csc_df.dropna(how='any')

    def positive_negative_sentiment(self, kind):
        final_positive = 0
        final_negative = 0
        final_neutral = 0
        df = pd.DataFrame()

        if kind == 'exp':
            df = self.exp_df
        if kind == 'csc':
            df = self.csc_df
        
        # utilize iterrows despite being slow, provides the tools we need
        # in order to iterate and mutate values in the df on the fly.
        for index, row in df.iterrows():
            positive = 0
            negative = 0
            translator = str.maketrans("", "", string.punctuation)
            candidate = row['Body'].translate(translator).lower().split(" ")

            for word in self.positives:
                if word in candidate:
                    positive += 1

            for word in self.negatives:
                if word in candidate:
                    negative += 1

            if positive > negative:
                final_positive += 1
                df.loc[index, 'Positive'] = True
                continue

            if positive < negative:
                final_negative += 1
                df.loc[index, 'Negative'] = True
                continue

            final_neutral += 1
            df.loc[index, 'Neutral'] = True

        print(f"How many comments are positive towards Agentic AI in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}:  {final_positive}\n")
        print(f"How many comments are negative towards Agentic AI in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}: {final_negative}\n")
        print(f"How many comments are neutral towards Agentic AI in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}: {final_neutral}\n")


    def nerd_sentiment_analysis(self, kind):
        with open(
            'autocomplete.txt', 'r', encoding='utf8'
        ) as autocomplete_file, open(
            'god.txt', 'r', encoding='utf8'
        ) as god_file, open(
            'never_take_jobs.txt', 'r', encoding='utf8'
        ) as never_take_jobs_file, open(
            'take_jobs.txt', 'r', encoding='utf8'
        ) as take_jobs_file:
            final_autocomplete = 0
            final_god = 0
            final_take_jobs = 0
            final_never_take_jobs = 0
            final_neutral = 0

            autocompletes = autocomplete_file.read().split('\n')
            gods = god_file.read().split('\n')
            never_take_jobs = never_take_jobs_file.read().split('\n')
            take_jobs = take_jobs_file.read().split('\n')
            target_mean = []

            df = pd.DataFrame()

            if kind == 'exp':
                df = self.exp_df
            elif kind == 'csc':
                df = self.csc_df

            # utilize iterrows despite being slow, provides the tools we need
            # in order to iterate and mutate values in the df on the fly.
            for index, row in df.iterrows():
                god = 0
                take = 0
                never_take = 0
                autocomplete = 0
                
                # remove punctuation from every body comment
                translator = str.maketrans("", "", string.punctuation)
                candidate = row['Body'].translate(translator).lower().split(" ")

                for word in autocompletes:
                    if word in candidate:
                        autocomplete += 1

                for word in gods:
                    if word in candidate:
                        god += 1

                for word in never_take_jobs:
                    if word in candidate:
                        never_take += 1

                for word in take_jobs:
                    if word in candidate:
                        take += 1
                # use if statements to record ties since our targets are values
                # opposed to simple binary logic gates
                # (two items, greater, lesser, null)
                target = max(autocomplete, god, never_take, take)
                if target != 0:
                    target_mean.append(autocomplete)
                    target_mean.append(god)
                    target_mean.append(never_take)
                    target_mean.append(take)
                    if target == autocomplete and target != 0:
                        final_autocomplete += 1
                        df.loc[index, 'Autocomplete'] = True
                    elif target == god and target != 0:
                        final_god += 1
                        df.loc[index, 'god'] = True
                    elif target == never_take and target != 0:
                        final_never_take_jobs += 1
                        df.loc[index, 'NeverTake'] = True
                    elif target == take and target != 0:
                        final_take_jobs += 1
                        df.loc[index, 'Take'] = True

                else:
                    final_neutral += 1

            print(f"How many comments consider AI like autocomplete in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}: {final_autocomplete}\n")
            print(f"How many comments consider AI like some sort of god in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}: {final_god}\n")
            print(f"How many comments consider AI will never take our jobs in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}: {final_never_take_jobs}\n")
            print(f"How many comments consider AI will take our jobs in {'CSCareerQuestions' if kind == 'csc' else 'ExperiencedDevs'}: {final_take_jobs}\n")

            autocomplete_file.close()
            god_file.close()
            never_take_jobs_file.close()
            take_jobs_file.close()



