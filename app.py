import streamlit as st
import pp, helper
import matplotlib.pyplot as plt
import seaborn as sns
from textblob import TextBlob  
import pandas as pd
import base64

def add_bg_from_local(image_file):
    with open(image_file, "rb") as f:
        data = f.read()
    encoded = base64.b64encode(data).decode()
    
    page_bg = f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background-image: url("data:image/png;base64,{encoded}");
        background-size: cover;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    /* Change text colors */
    h1, h2, h3, h4, h5, h6 {{
        color: blue !important;  
    }}
    p, div, span {{
        color: white !important;     
    }}
    [data-testid="stSidebar"] * {{
        color: white !important;     
    }}
    </style>
    """
    st.markdown(page_bg, unsafe_allow_html=True)
st.set_page_config(layout="wide")
add_bg_from_local("bg.avif")
st.sidebar.title(" WhatsApp Chat Analyzer")

uploaded_file = st.sidebar.file_uploader("Choose a WhatsApp chat file in (.txt) format", type="txt")

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = pp.preprocess(data)
    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Show analysis for:", user_list)

    if st.sidebar.button("🚀Show Analysis"):
        st.title("Top Statistics")
        num_messages, words, num_media_messages, num_links = helper.fetch_stats(selected_user, df)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.header("Total Messages")
            st.title(num_messages)
        with col2:
            st.header("Total Words")
            st.title(words)
        with col3:
            st.header("Media used")
            st.title(num_media_messages)
        with col4:
            st.header("Links used")
            st.title(num_links)

        
        st.title("Daily Timeline")
        daily_timeline = helper.daily_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(daily_timeline['dates'], daily_timeline['message'], color='black')
        plt.xticks(rotation='vertical')
        st.pyplot(fig)

        
        st.title("Graphical Analysis")
        col1, col2 = st.columns(2)

        with col1:
            st.header("Busy Day")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='blue')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        with col2:
            st.header("Busy Month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='blue')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        
        if selected_user == 'Overall':
            st.title("Busy Users")
            x, new_df = helper.most_busy_users(df)
            col1, col2 = st.columns(2)

            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color='blue')
                plt.xticks(rotation='vertical')
                st.pyplot(fig)
            with col2:
                st.dataframe(new_df)

        
        st.title('Most Common Words')
        most_common_df = helper.most_common_words(selected_user, df)

        if not most_common_df.empty and 'word' in most_common_df.columns and 'count' in most_common_df.columns:
            fig, ax = plt.subplots()
            ax.barh(most_common_df['word'], most_common_df['count'], color='blue')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)
        else:
            st.warning("No enough data.")

        
        st.title("Emoji Analysis")
        emoji_df = helper.emoji_helper(selected_user, df)
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(emoji_df)
        with col2:
            if not emoji_df.empty:
                fig, ax = plt.subplots()
                ax.pie(emoji_df['count'].head(), labels=emoji_df['emoji'].head(), autopct="%0.2f")
                st.pyplot(fig)
            else:
                st.info("No emojis found in this chat.")
    


        
        st.title("Peak Hour Activity")
        if selected_user != "Overall":
            temp = df[df['user'] == selected_user]
        else:
            temp = df
        temp = temp.copy()
        temp.loc[:, 'hour'] = temp['date'].dt.hour
        hourly_activity = temp.groupby('hour').count()['message']
        fig, ax = plt.subplots()
        ax.bar(hourly_activity.index, hourly_activity.values, color='blue')
        plt.xticks(range(0,24))
        plt.xlabel("Hour of Day")
        plt.ylabel("Messages")
        st.pyplot(fig)

        
        st.title("Sentiment Analysis")
        if selected_user != "Overall":
            temp = df[df['user'] == selected_user]
        else:
            temp = df

        def get_sentiment(text):
            try:
                return TextBlob(text).sentiment.polarity
            except:
                return 0

        temp = temp.copy()
        temp.loc[:, 'sentiment'] = temp['message'].apply(get_sentiment)
        sentiment_counts = pd.cut(temp['sentiment'], bins=[-1, -0.01, 0.01, 1], labels=['Negative','Neutral','Positive'],include_lowest=True).value_counts()

        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(sentiment_counts)
        with col2:
            fig, ax = plt.subplots()
            ax.pie(sentiment_counts.values, labels=sentiment_counts.index, autopct="%0.2f")
            st.pyplot(fig)
        if temp['message'].empty:
            st.warning("No messages found for sentiment analysis.")

