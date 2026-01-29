import dateutil.parser, json, pymongo

from helpers import db_name, get_mongodb_client, \
    get_user, get_user_tweets_url,connect_to_endpoint, json_response_to_mongo

if __name__ == "__main__":
    mongo_client = get_mongodb_client()
    # db_name = 'cscie59_finalproject'
    db = mongo_client[db_name]
    specific_user = db['specific-user-objects']
    specific_tweet = db['specific-user-tweets']

    ################################################ TEST / MISC CODE ################################################
    """get user object from twitter api"""

    specific_user.create_index(keys=[("id", pymongo.ASCENDING)],unique=True)
    username='ZelenskyyUa' # zelenssky
    user_data_response = get_user(username)
    print(json.dumps(user_data_response['data'], indent=4, sort_keys=True))
    user_id = user_data_response["data"][0]["id"]
    print(user_id)
    user = user_data_response['data']
    date = user[0]['created_at']
    print("date = ", date)
    parsed = dateutil.parser.isoparse(date)
    print("parsed.date()=", parsed.date())
    user_data_response['data'][0]['formatted_date'] = str(parsed.date())
    json_response_to_mongo(user_data_response['data'], 'specific-user-objects', db_name)


    # user_tweets_url = get_tweets_url(user_id)

    # all tweets on user timeline - STOP DUPLICATE UPSERTS WITH INDEX
    # specific_tweet.create_index(keys=[("id", pymongo.ASCENDING)],unique=True)
    # tweets_url = get_user_tweets_url(user_id)
    # query_params = {
    #     'tweet.fields': ['created_at'],
    #     'place.fields': ['contained_within,country,country_code,full_name,geo,id,name,place_type'],
    #     'max_results': 10,
    #     'expansions': ['author_id,geo.place_id']
    # }
    # tweets_response = connect_to_endpoint(tweets_url, query_params)
    # print(tweets_response)
    # json_response_to_mongo(tweets_response['data'], 'specific-user-tweets', db_name)
