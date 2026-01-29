import math
import pymongo
from pymongo import TEXT
import dateutil.parser

from helpers import db_name, \
    get_mongodb_client, get_mongo_regex, get_mongo_scored, \
    print_sorted_documents, get_sorted_collection, get_histogram, get_rating

if __name__ == "__main__":
    mongo_client = get_mongodb_client()
    db = mongo_client[db_name]
    ukraine_news = db['newsdata']

    """get a single field using a projection with no filters; sort by created_at; print most recent 3 tweets"""
    print("\n-----PROJECTION TO GET ONE FIELD, and SORT-----\n")
    result1 = get_mongo_regex(ukraine_news, query_arr=[], projection={'pubDate': 1, '_id': 0, 'text': 1}, limit=2)
    for tweet in result1.sort('pubDate', pymongo.DESCENDING):
        print(tweet, end="\n\n")


    """
    # indexing newdata collection for db optimization
    # https://www.digitalocean.com/community/tutorials/how-to-perform-full-text-search-in-mongodb
    # https://stackoverflow.com/questions/33811450/can-you-pass-weights-for-a-text-search-to-create-index-in-pymongo
    Weighted Index: (from mongodb docs)-'For a text index, the weight of an indexed field 
    denotes the significance of the field relative to the other indexed fields in terms 
    of the text search score.'
    """
    try:
        index = ukraine_news.create_index(
            keys=[('content', TEXT),('description', TEXT)],
            weights={'content': 10, 'description': 5}
        )
    except:
        pass
    print()
    query = "russia ukraine breaking attack fresh new blistering"
    print("-----scored news articles for the following query-----", query, end="\n\n")
    scored_news = get_mongo_scored(ukraine_news, query=query, limit=None)
    sort_key = [('score', {'$meta': 'textScore'})]


    """print sorted documents to console"""
    # print_sorted_documents(scored_news, sort_key=sort_key,fields=['score', 'link', 'description'],limit=5)
    # print_sorted_documents(scored_news, sort_key=sort_key, fields=[], limit=None) # print entire document

    """get text search scores, sorted"""
    sorted_docs = get_sorted_collection(scored_news, sort_key=sort_key)
    for i in sorted_docs.limit(5):
        print(i)

    """top 10 news by intelligence rating"""
    hist = get_histogram(sorted_docs, density=False)
    scored_docs2 = get_mongo_scored(ukraine_news, query=query, limit=None)
    sorted_docs2 = get_sorted_collection(scored_docs2, sort_key=sort_key)
    for i in sorted_docs2.limit(10):
        print('------------------------------------------------------------------')
        print("content: ", i['content'])
        print()
        intelligence_rating = get_rating(bin_edges=hist[1], score=i['score'])
        print("intelligence_rating: ", intelligence_rating)
