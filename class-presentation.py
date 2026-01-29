import pymongo
import dateutil.parser
from pymongo import MongoClient, TEXT

from helpers import db_name, get_mongodb_client, \
    get_sorted_collection, get_rating, get_histogram, json_response_to_mongo,\
    json_response_to_file, json_file_to_mongo


# delete a field from doc
def remove_field_all(collection, field):
    collection.update_many({}, {'$unset': {field: 1}})


def set_field_all(collection, set_expression):
    collection.update_many({}, set_expression)  # delete a field from doc


if __name__ == "__main__":
    mongo_client = get_mongodb_client()
    db = mongo_client[db_name]

    ukraine_tweets = db['ukraine-tweets']
    ukraine_news = db['newsdata']
    newsdata_scored = db['newsdata-scored']
    tweets_scored = db['tweets-scored']

    """score and sort the news articles"""
    # 1 - create a text index
    # 2 - identify a query string to search for the collection
    # 3 - filter the documents by the search string
    # 4 - project the text score into a new field 'score'
    # 5 - sort the results by 'score' descending
    # 6 - print top 3
    ukraine_news.create_index(
        keys=[('content', TEXT), ('description', TEXT)],
        weights={'content': 10, 'description': 5}  # custom weights (content is worth 2x description)
    )
    query = "offensive OR nuclear OR drone OR attack"
    filter = {"$text": {"$search": query}}
    project = {'score': {'$meta': "textScore"}, '_id': 0}
    sort = list({
                    'score': {
                        '$meta': 'textScore'
                    }
                }.items())
    scored_news = ukraine_news.find(filter=filter, projection=project)
    sorted_news = scored_news.sort(sort)
    for i in sorted_news.limit(3):
        print()
        print(i)

    """score and sort the tweets"""
    """score and sort the news articles"""
    # 1 - create a text index
    # 2 - identify a query string to search for the collection
    # 3 - filter the documents by the search string
    # 4 - project the text score into a new field 'score'
    # 5 - sort the results by 'score' descending
    # 6 - print top 3
    ukraine_tweets.create_index(keys=[("text", TEXT)])
    query = "offensive OR nuclear OR drone OR attack"
    filter = {"$text": {"$search": query}}
    projection = {'score': {'$meta': "textScore"}, '_id': 0,
                  '_edit_history_tweet_ids': 0, 'author_id': 0}
    scored_tweets = ukraine_tweets.find(filter=filter, projection=projection)
    sorted_tweets = get_sorted_collection(scored_tweets, sort_key=[('score', {'$meta': 'textScore'})])
    for i in sorted_tweets.limit(3):
        print()
        print(i)

    """ This is the harder part of project; works, but non-scalable section of the code.
       my goal is to do a $lookup by intelligence_ratinga and group by date.
       CURRENTLY, the only way I can do this is to export aggregation results into a
       different collection altogether and then doing what I want with those new
       collections.
    """

    # NOTE TO Harvard - uncomment out this block to see what is done to create new
    # collections and store them in mongodb. they are called 'tweets-scored' and 'newsdata-scored'
    """
    # INSERT TWO NEW FIELDS FOR LATER AGGREGATION PIPELINE
    # scored_news2 = ukraine_news.find(filter=filter, projection=projection)
    hist_news = get_histogram(scored_news, density=False)
    print("-hist_news histogram = ", hist_news[1])
    hist_tweets = get_histogram(scored_tweets, density=False)
    print("-hist_tweets histogram = ", hist_tweets[1])

    news_list = []
    scored_news2 = ukraine_news.find(filter=filter, projection=projection)
    for i in scored_news2:
        i['date'] = str(dateutil.parser.parse(i['pubDate']).date())
        i['intelligence_rating'] = get_rating(bin_edges=hist_news[1], score=i['score'])
        news_list.append(i)

    scored_tweets2 = ukraine_tweets.find(filter=filter, projection=projection)
    tweets_list = []
    for i in scored_tweets2:
        i['date'] = str(dateutil.parser.parse(i['created_at']).date())
        i['intelligence_rating'] = get_rating(bin_edges=hist_tweets[1], score=i['score'])
        tweets_list.append(i)

    # print(tweets_list)

    # save to save and upload file to mongodb
    news_set = tuple(news_list)
    # print(json.dumps(newSet, indent=4, sort_keys=True))
    # json_response_to_file('newsdata-scored.json', news_set)
    # json_file_to_mongo('newsdata-scored.json', 'newsdata-scored', db_name)
    json_response_to_mongo(news_set, 'newsdata-scored', db_name)

    tweets_set = tuple(tweets_list)
    # print(newSet)
    # print(json.dumps(newSet, indent=4, sort_keys=True))
    # json_response_to_file('tweets-scored.json', tweets_set)
    # json_file_to_mongo('tweets-scored.json', 'tweets-scored',db_name)
    json_response_to_mongo(tweets_set, 'tweets-scored', db_name)
    """


    # this is exported pipeline from Compass to match all intelligence ratings
    # in newsdata scored with tweets of the same rating
    pipeline = [
        {
            '$addFields': {
                'intelligence_rating': '$intelligence_rating'
            }
        }, {
            '$lookup': {
                'from': 'tweets-scored',
                'localField': 'intelligence_rating',
                'foreignField': 'intelligence_rating',
                'as': 'tweets_match'
            }
        }, {
            '$sort': {
                'score': -1
            }
        }
    ]

    newsdata_match_tweet_aggregation = db['newsdata-scored'].aggregate(pipeline)
    for i in newsdata_match_tweet_aggregation:
        if i['intelligence_rating'] == 'high':
            print(i['tweets_match'])

    print()

    # multiple joins ($lookups). this results in two matched arrays.
    # matched_ratings and matched_dates.
    date_match_pipeline = [
        {
            '$lookup': {
                'from': 'tweets-scored',
                'localField': 'date',
                'foreignField': 'date',
                'as': 'matched_date'
            }
        }, {
            '$addFields': {
                'intelligence_rating': '$intelligence_rating'
            }
        }, {
            '$lookup': {
                'from': 'tweets-scored',
                'localField': 'intelligence_rating',
                'foreignField': 'intelligence_rating',
                'as': 'matched_ratings'
            }
        }, {
            '$match': {
                'intelligence_rating': 'high'
            }
        }
    ]

    newsdata_date_match_aggregation = db['newsdata-scored'].aggregate(date_match_pipeline)
    for i in newsdata_date_match_aggregation:
        print(i)

## MISC code
"""update collections if needed (debugging)"""
# remove_field_all(ukraine_news, 'formatted_date')
# remove_field_all(ukraine_tweets, 'formatted_date')

# set_field_all(newsdata_scored, {'$set': {'date': {'$toDate': '$pubDate'}}})
# remove_field_all(newsdata_scored, 'date')
