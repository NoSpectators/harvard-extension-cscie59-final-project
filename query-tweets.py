import pymongo
from pymongo import TEXT
import dateutil.parser

from helpers import db_name, get_mongodb_client, \
    get_mongo_regex, get_mongo_scored, get_all_documents,\
    get_sorted_collection, print_sorted_documents, get_mongo_scored_groups, \
    get_rating, get_histogram

if __name__ == "__main__":
    mongo_client = get_mongodb_client()
    db = mongo_client[db_name]
    ukraine_collection = db['ukraine-tweets']

    """print all documents in collection"""
    all_documents=get_all_documents(ukraine_collection, None)
    for i in all_documents:
        print(i)


    """get a single field using a projection with no filters; sort by created_at; print most recent 3 tweets"""
    print("\n-----PROJECTION TO GET ONE FIELD, and SORT-----\n")
    projection = get_mongo_regex(ukraine_collection, query_arr=[],
                                 projection={'created_at': 1, '_id': 0, 'text':1}, limit=2)
    for tweet in projection.sort('created_at', pymongo.DESCENDING):
        print(tweet, end="\n\n")

    """single regex query for 'drone' """
    print("\n-----SINGLE SEARCH TERM-----\n")
    query = ['drone']
    print("-----getting tweets containing-----", query, end="\n\n")
    tweets = get_mongo_regex(ukraine_collection, query_arr=query, projection={}, limit=2)
    for tweet in tweets:
        print(tweet, end="\n\n")

    """multiple string regex query for 'gun' or 'attack'; equivalent to { text: { $in: [/gun/i, /attack/i] }}"""
    print("\n-----MULTIPLE SEARCH TERMS-----\n")
    query = ['tank', 'explosion', 'bombs']
    print("-----getting tweets containing-----", query, end="\n\n")
    tweets = get_mongo_regex(ukraine_collection, query_arr=['tank', 'explosion', 'bombs'], projection={}, limit=2)
    for i in tweets:
        print(i)
        print()

    query = ["ukrainian troops"]
    print("-----getting tweets containing-----", query, end="\n\n")
    tweets = get_mongo_regex(ukraine_collection, query_arr=query, projection={}, limit=2)
    for tweet in tweets:
        print(tweet)
        print()

    """indexing for a text score"""
    print("\n-----RATE TWEETS WITH TEXT INDEX SCORE-----\n")
    # -https://www.digitalocean.com/community/tutorials/how-to-perform-full-text-search-in-mongodb
    # create index from pyMongo (or can do it in compass)
    index = ukraine_collection.create_index(keys=[("text", TEXT)]) # only need to run once.

    query="russia ukraine war attack offensive"
    print("-----scored tweets for the following query: ","'", query, "'",end="\n\n")
    scored_tweets = get_mongo_scored(ukraine_collection,query=query, limit=None)

    """print sorted tweets to console"""
    sort_key = [('score', {'$meta': 'textScore'})]
    # print_sorted_documents(scored_tweets, sort_key=sort_key,fields=['score', 'text'],limit=5)
    # print_sorted_documents(scored_tweets, sort_key=sort_key, fields=[], limit=None) # print entire document

    """get text search scores, sorted"""
    sorted_docs = get_sorted_collection(scored_tweets, sort_key=sort_key)
    for i in sorted_docs.limit(5):
        print(i)

    """top 10 tweets by intelligence rating"""
    hist = get_histogram(sorted_docs, density=False)
    scored_docs2 = get_mongo_scored(ukraine_collection,query=query, limit=None)
    sorted_docs2 = get_sorted_collection(scored_docs2, sort_key=sort_key)
    for i in sorted_docs2.limit(10):
        print('------------------------------------------------------------------')
        print("tweet text: ", i['text'])
        print("score ", i['score'])
        print("scored i = ", i)
        intelligence_rating = get_rating(bin_edges=hist[1], score=i['score'])
        print("intelligence_rating: ", intelligence_rating)

    filter = {"$text": {"$search": query}}
    results = ukraine_collection.find(filter)
    for i in results:
        print("i = ", i)

    """create uniform date"""
    # addFields = {'$addFields': {'date': {'$toDate':'$created_at'}}}
    # newdate = ukraine_collection.aggregate(pipeline=[addFields])
    # for i in newdate:
    #     print(i)