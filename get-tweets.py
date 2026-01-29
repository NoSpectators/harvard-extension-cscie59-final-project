from helpers import grab_tweets_and_users, get_mongodb_client

if __name__ == "__main__":
    """database connections and clients"""
    mongo_client = get_mongodb_client()
    db_name = 'cscie59_finalproject'

    """ fetch and save twitter data """
    query_params = {
        'query': 'russia ukraine',
        'tweet.fields': ['created_at'],
        'place.fields': ['contained_within,country,country_code,full_name,geo,id,name,place_type'],
        'media.fields': ['url'],
        'max_results': 100,
        'expansions': ['author_id,geo.place_id']
    }
    collection_tweets = 'ukraine-tweets'
    collection_users = 'ukraine-tweets-users'
    grab_tweets_and_users(db_name, query_params, collection_tweets, collection_users)
