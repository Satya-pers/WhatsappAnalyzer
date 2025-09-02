import re
import pandas as pd
from datetime import datetime

def preprocess(data):
    pattern = r'\d{1,2}/\d{1,2}/\d{2},\s\d{1,2}:\d{2}(?:\u202f|\s)[ap]m\s-\s'
    
    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    
    formatted_dates = []
    for date in dates:
        clean_date = date.replace('\u202f', ' ').replace(' - ', '').strip()
        try:
            dt = datetime.strptime(clean_date, '%d/%m/%y, %I:%M %p')
        except ValueError:
            dt = None
        formatted_dates.append(dt)

    df = pd.DataFrame({'message': messages, 'date': formatted_dates})
    df = df.dropna(subset=['date'])  

    users = []
    clean_messages = []

    for msg in df['message']:
        entry = msg.split(": ", 1)
        if len(entry) == 2:
            users.append(entry[0])
            clean_messages.append(entry[1])
        else:
            users.append("group_notification")
            clean_messages.append(entry[0])

    df['user'] = users
    df['message'] = pd.Series(clean_messages).str.strip()

   
    df['dates'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['dayname'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute
    df['period'] = df['hour'].apply(lambda x: f"{x}-{x+1}" if x != 23 else "23-00")

    return df
