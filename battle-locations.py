import pandas as pd
import requests
from bs4 import BeautifulSoup
import csv


# saves json response to local file
def df_to_file(filename, df):
    df.to_csv(filename, sep=",", encoding='utf-8')


# https://www.pythontutorial.net/python-basics/python-write-csv-file/
# https://realpython.com/python-csv/#reading-csv-files-with-csv
def save_to_csv(filename, data):
    with open(filename, 'w') as f:
        writer = csv.writer(f)
        writer.writerow(data)

def open_file(filename):
    f = open(filename, 'r')
    return f


def scrape_website(url):
    website_data = requests.get(url).text
    soup = BeautifulSoup(website_data, 'html.parser')
    battles = soup.find_all("table", {"class": "wikitable sortable"})
    return battles


#################### BATTLES IN UKRAINE ####################
    # https://en.wikipedia.org/wiki/List_of_military_engagements_during_the_Russian_invasion_of_Ukraine
    # use beautiful soup
    # https://stackoverflow.com/questions/62081878/scrape-a-wikipedia-table-using-beautifulsoup


if __name__=="__main__":

    # url = 'https://en.wikipedia.org/wiki/List_of_military_engagements_during_the_Russian_invasion_of_Ukraine'
    # battles = scrape_website(url)

    # read some data without pandas
    # for i in battles:
    #     battles_data.append(i.getText())

    # use pandas dataframes
    # df = pd.read_html(str(battles))[0]
    # print(df)
    #
    # df_to_file('battles-raw.txt', df)

    file = open_file('battles-raw.txt')
    reader = csv.reader(file, delimiter=',')
    for line in reader:
        print(line)

    file.close()