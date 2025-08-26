from selenium import webdriver
from bs4 import BeautifulSoup
import time
import asyncio
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

import nltk

nltk.download("punkt")
nltk.download("stopwords")
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import tqdm
import re
from wordcloud import WordCloud

VIDEO_URLS = ["https://www.youtube.com/c/GeeksforGeeksVideos/videos"]
SCROLL_SECS = 5


def get_web_content():
    with webdriver.Firefox() as driver:
        for url in VIDEO_URLS:
            driver.get(url)
            current_secs = 1
            while current_secs <= 5:
                time.sleep(1)
                driver.execute_script(
                    "window.scrollTo(0, document.documentElement.scrollHeight);"
                )
                current_secs += 1
            content = driver.page_source.encode("utf-8").strip()
        return content


async def extract_data():
    content = get_web_content()
    soup = BeautifulSoup(content, "lxml")
    loop = asyncio.get_running_loop()

    def get_video_titles():
        video_title_list = soup.find_all("yt-formatted-string", id="video-title")
        text_list = [title_el.text for title_el in video_title_list]
        return text_list

    def get_video_views():
        video_views_list = soup.find_all(
            "span", class_="inline-metadata-item style-scope ytd-video-meta-block"
        )
        valid_video_views_list = []
        for i in range(0, len(video_views_list)):
            if float(i) % 2 == 0:
                valid_video_views_list.append(video_views_list[i])

        text_list = [title_el.text for title_el in valid_video_views_list]
        return text_list

    def get_video_durations():
        video_durations_list = soup.find_all("div", class_="badge-shape-wiz__text")
        text_list = [title_el.text for title_el in video_durations_list]
        return text_list

    task_list = [get_video_titles, get_video_views, get_video_durations]

    task_list = [loop.run_in_executor(None, task) for task in task_list]
    return await asyncio.gather(*task_list)


async def export_csv():
    video_info_list = await extract_data()
    column_names = ["Title", "Views", "Durations"]
    pd_video_info = pd.DataFrame(zip(*video_info_list), columns=column_names)
    pd_video_info["Views"] = pd_video_info["Views"]
    pd.DataFrame.to_csv(pd_video_info, "geeksforgeeks.csv", encoding="utf-8")


async def preprocess_data():
    df = pd.read_csv("geeksforgeeks.csv", encoding="utf-8")

    def preprocess_views(raw_view: str):
        view = raw_view.split(r" ")[0]
        if view.endswith("K"):
            return float(view.replace("K", "")) * 1_000
        elif view.endswith("M"):
            return float(view.replace("M", "")) * 1_000_000
        elif view.endswith("B"):
            return float(view.replace("B", "")) * 1_000_000_000
        else:
            return view

    def preprocess_duration(plain_duration: str):
        duration_parts = plain_duration.split(":")
        duration_in_sec = 0
        number_parts = len(duration_parts)
        if number_parts == 2:
            duration_in_sec = float(duration_parts[0]) + float(duration_parts[1]) * 60
        else:
            duration_in_sec = (
                float(duration_parts[2])
                + float(duration_parts[1]) * 60
                + float(duration_parts[0]) * 360
            )

        if duration_in_sec in range(0, 900):
            return "Mini-Videos"
        elif duration_in_sec in range(901, 3600):
            return "Long-Videos"
        else:
            return "Very-Long-Videos"

    df["Views"] = df["Views"].map(preprocess_views).astype(float)
    df["Durations"] = df["Durations"].map(preprocess_duration).astype(str)
    return df


def preprocess_text(text_data):
    preprocessed_text = []

    for sentence in tqdm.tqdm(text_data):
        sentence = re.sub(r"[^\w\s]", "", sentence)
        list_tokens = str(sentence).split()
        preprocessed_text.append(
            " ".join(
                token.lower()
                for token in list_tokens
                if token not in stopwords.words("english")
            )
        )

    return preprocessed_text


def show_video_duration_frequencies(df):
    sns.countplot(data=df["Durations"])
    plt.show()


def show_word_cloud(df):
    all_words = " ".join(word for word in df["Title"])
    word_cloud_display = WordCloud(
        width=1600, height=800, collocations=False, random_state=12, max_font_size=110
    )
    plt.figure(figsize=(15, 10))
    plt.imshow(word_cloud_display.generate(all_words), interpolation='bilinear')
    plt.axis('off')
    plt.show()

async def main():
    # await export_csv()
    df = await preprocess_data()
    # show_video_duration_frequencies(df)
    df["Title"] = preprocess_text(df["Title"].values)
    show_word_cloud(df)


if __name__ == "__main__":
    asyncio.run(main())
