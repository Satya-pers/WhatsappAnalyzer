from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji

extract = URLExtract()

def fetch_stats(user, df):
    if user != 'Overall':
        df = df[df['user'] == user]

    num_messages = df.shape[0]
    words = sum(len(message.split()) for message in df['message'])
    num_media_messages = df[df['message'] == '<Media omitted>'].shape[0]
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))
    return num_messages, words, num_media_messages, len(links)

def most_busy_users(df):
    x = df['user'].value_counts().head()
    new_df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(columns={'index': 'name', 'user': 'percent'})
    return x, new_df


def most_common_words(user, df):
    with open('stopwords.txt', 'r') as f:
        stop_words = f.read().splitlines()

    if user != 'Overall':
        df = df[df['user'] == user]

    temp = df[df['message'] != '<Media omitted>']

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)

    most_common = Counter(words).most_common(20)
    return pd.DataFrame(most_common, columns=['word', 'count'])

def emoji_helper(user, df):
    if user != 'Overall':
        df = df[df['user'] == user]

    emojis = []
    for message in df['message']:
        emojis += [c for c in message if c in emoji.EMOJI_DATA]

    if not emojis:
        return pd.DataFrame(columns=['emoji', 'count'])

    emoji_count = Counter(emojis).most_common(len(emojis))
    return pd.DataFrame(emoji_count, columns=['emoji', 'count'])

def daily_timeline(user, df):
    if user != 'Overall':
        df = df[df['user'] == user]
    return df.groupby('dates').count()['message'].reset_index()

def week_activity_map(user, df):
    if user != 'Overall':
        df = df[df['user'] == user]
    return df['dayname'].value_counts()

def month_activity_map(user, df):
    if user != 'Overall':
        df = df[df['user'] == user]
    return df['month'].value_counts()
