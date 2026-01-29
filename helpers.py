"""packages"""
import re, requests, os, json, datetime, pymongo
import numpy as np
import dateutil.parser as parser
from pymongo import MongoClient, TEXT
from newsdataapi import NewsDataApiClient


""" env variables """
mongodb_conn = os.getenv("MONGODB_CONNECTION_STRING")
bearer_token = os.environ.get("BEARER_TOKEN")
aws_ip = os.getenv("AWS_IP")
aws_ssh_key = os.getenv("AWS_SSH_KEY")
mysql_password = os.getenv("MYSQL_PASSWORD")
newsdata_api_key = os.getenv("NEWSDATA_API_KEY")

"""constants"""
db_name = 'cscie59_finalproject'

"""database connections to mongodb and aws"""


def get_mongodb_client() -> MongoClient:
    return MongoClient(mongodb_conn)


"""newsdata API"""

def get_news_sources(api_client, collection):
    sources_response = api_client.sources_api()
    json_response_to_mongo(sources_response['results'], collection, db_name)


def get_mongo_regex(collection, query_arr, projection, limit):
    in_arr = []
    filter = {}
    if len(query_arr) > 0:
        for query in query_arr:
            in_arr.append(re.compile(r"(?i)" + query))

        filter = {
            'text': {'$in': in_arr}
        }

    result = collection.find(
        filter=filter,
        projection=projection
    ).limit(limit)
    return result


'''
in mongodb compass, it looks like this:
filter = {'$text': {'$search': "russia"}}
project = {'score': {'$meta': 'textScore'}}
sort = {'score': -1}
'''


def get_mongo_scored(collection, query, limit):
    if limit is None:
        return collection.find(
            filter={"$text": {"$search": query}},
            projection={'score': {'$meta': "textScore"}}
        )
    else:
        return collection.find(
            filter={"$text": {"$search": query}},
            projection={'score': {'$meta': "textScore"}},
        ).limit(limit)

# https://www.mongodb.com/developer/languages/python/python-quickstart-aggregation/
def get_mongo_scored_groups(collection, bin_pipeline, query):
    filter = {"$text": {"$search": query}}
    projection = {'score': {'$meta': "textScore"}}
    scored = collection.find(filter=filter, projection=projection)
    for i in scored:
        print("new i = ", i)
    agg = collection.aggregate(bin_pipeline)
    return agg

def get_rating(bin_edges, score):
    if score >= bin_edges[0] and score < bin_edges[2]:
       return "low"
    if score >= bin_edges[2] and score < bin_edges[4]:
       return "medium_low"
    if score >= bin_edges[4] and score < bin_edges[6]:
       return "medium"
    if score >= bin_edges[6] and score < bin_edges[8]:
       return "medium_high"
    elif score >= bin_edges[8]:
       return "high"

def get_histogram(sorted_docs, density):
    max_score = -1000000
    min_score = 1000000
    for doc in sorted_docs:
        # print("doc = ", doc)
        if doc['score'] > max_score:
            max_score = doc['score']
        elif doc['score'] < min_score:
            min_score = doc['score']
    a = np.arange(min_score, max_score)
    histogram, bin_edges = np.histogram(a, density=density)
    # print(histogram)
    # print(bin_edges)
    return [histogram, bin_edges]


def print_sorted_documents(collection, sort_key, fields, limit):
    if limit is None:
        sorted = collection.sort(sort_key)
    else:
        sorted = collection.sort(sort_key).limit(limit)
    if len(fields) > 0:
        for obj in sorted:
            for field in fields:
                print(field + ": " ,obj[field])
            print()
    else:
        for obj in sorted:
            print(obj)
            print()


def get_sorted_collection(collection, sort_key):
    return collection.sort(sort_key)

def get_all_documents(collection, limit):
    if limit == None:
        result = collection.find(filter={})
    else:
        result = collection.find(filter={}).limit(limit)
    return result


"""twitter API functions"""


def grab_user(username, query_params):
    tweets = get_user_tweets(username, query_params)
    print(json.dumps(tweets['data'], indent=4, sort_keys=True))
    collection_name = username

    # debug errors by saving to file and open file (saves API calls)
    # json_response_to_file(username+".json", tweets)

    # save directly to mongodb
    json_response_to_mongo(username, collection_name)


def grab_tweets_and_users(db_name, query_params, tweets_collection_name, users_collection_name):
    tweets_users = get_recent_tweets_users(query_params)
    print(json.dumps(tweets_users['data'], indent=4, sort_keys=True))
    print(json.dumps(tweets_users['includes']['users'], indent=4, sort_keys=True))

    # debug errors by saving to file and open file (saves API calls)
    # json_response_to_file('tweets.json', tweets_users)

    # save the json response directly to mongodb
    json_response_to_mongo(tweets_users['data'], tweets_collection_name, db_name)
    json_response_to_mongo(tweets_users['includes']['users'], users_collection_name, db_name)


def get_tweet(tweet_id, query_params):
    # user lookup for further analysis
    url = get_tweet_url(tweet_id)
    return connect_to_endpoint(url, query_params)


def get_user_url(username):
    # Specify the usernames that you want to lookup below
    # You can enter up to 100 comma-separated values.
    usernames = "usernames=" + username
    user_fields = "user.fields=description,created_at"
    # User fields are adjustable, options include:
    # created_at, description, entities, id, location, name,
    # pinned_tweet_id, profile_image_url, protected,
    # public_metrics, url, username, verified, and withheld
    url = "https://api.twitter.com/2/users/by?{}&{}".format(usernames, user_fields)
    return url


def get_user_tweets_url(user_id):
    return "https://api.twitter.com/2/users/{}/tweets".format(user_id)


def get_tweet_url(tweet_id):
    # url = "https://api.twitter.com/2/tweets?ids=1228393702244134912,1227640996038684673,1199786642791452673&tweet.fields=created_at&expansions=author_id&user.fields=created_at"
    url = f"https://api.twitter.com/2/tweets?={tweet_id}&tweet.fields=created_at&expansions=author_id&user.fields=created_at"
    return url


def get_recent_tweets_url():
    return "https://api.twitter.com/2/tweets/search/recent"


def get_user(username):
    url = get_user_url(username)
    return connect_to_endpoint(url, None)


def get_user_tweets(username, query_params):
    url = get_user_url(username)
    json_response = connect_to_endpoint(url, None)
    user_id = json_response["data"][0]["id"]

    tweets_url = get_user_tweets_url(user_id)
    tweets_response = connect_to_endpoint(tweets_url, query_params)
    return tweets_response


def get_recent_tweets_users(query_params):
    recent_tweets_url = get_recent_tweets_url()
    return connect_to_endpoint(recent_tweets_url, query_params)


""" helper functions for headers and api calls"""


def bearer_oauth(r):
    r.headers["Authorization"] = f"Bearer {bearer_token}"
    r.headers["User-Agent"] = "v2UserLookupPython"
    r.headers["User-Agent"] = "v2TweetLookupPython"
    return r


def connect_to_endpoint(url, params) -> requests.models.Response:
    response = requests.request("GET", url, auth=bearer_oauth, params=params)
    print(response.status_code)
    if response.status_code != 200:
        raise Exception(
            "Request returned an error: {} {}".format(
                response.status_code, response.text
            )
        )
    return response.json()


"""storage helper functions"""


def insert_many(json_data, collection):
    try:
        collection.insert_many(json_data)
        return True
    except Exception as e:
        print("An exception occurred :: ", e)
        return False


def insert_one(json_data, collection):
    try:
        collection.insert_one(json_data)
        return True
    except Exception as e:
        print("An exception occurred :: ", e)
        return False


# loads json data from local file to mongodb.
def json_file_to_mongo(filename, collection_name, db_name):
    mongo_client = get_mongodb_client()
    collection = mongo_client[db_name][collection_name]

    with open(filename) as f:
        data = json.load(f)
    if isinstance(data, list):
        insert_many(data, collection)
    else:
        insert_one(data, collection)


# loads json data directly to mongodb.
def json_response_to_mongo(json_data, collection_name, db_name):
    mongo_client = get_mongodb_client()
    collection = mongo_client[db_name][collection_name]
    if isinstance(json_data, list):
        insert_many(json_data, collection)
    else:
        insert_one(json_data, collection)


# saves json response to local file
def json_response_to_file(filename, tweets_response):
    with open(filename, 'w') as fp:
        print("saving....", tweets_response)
        json.dump(tweets_response, fp)  # saves everything


# load json file contents to json
def file_to_json(filename):
    with open(filename, 'r') as f:
        print("opening....", filename)
        data = json.load(f)
    return data


if __name__ == "__main__":
    """database connections and clients"""
    mongo_client = get_mongodb_client()

    '''
    RESOURCES
    https://medium.com/i%CC%87stanbuldatascienceacademy/fetching-data-from-twitter-to-mongodb-9cbf55a24361
    https://developer.twitter.com/en/docs/authentication/guides/v2-authentication-mapping
    https://www.geeksforgeeks.org/how-to-import-json-file-in-mongodb-using-python/
    https://www.mongodb.com/docs/manual/reference/method/db.collection.find/#iterate-the-returned-cursor
    https://www.mongodb.com/docs/manual/reference/operator/query/regex/
    1. gists: https://gist.github.com/AndrewEdward37
    2. article: https://towardsdatascience.com/an-extensive-guide-to-collecting-tweets-from-twitter-api-v2-for-academic-research-using-python-3-518fcb71df2a
    '''
