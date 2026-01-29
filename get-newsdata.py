from newsdataapi import NewsDataApiClient
from helpers import newsdata_api_key, db_name, json_response_to_mongo


def get_news(api_client, query, collection):
    response = api_client.news_api(q=query)
    # print(response)
    # debug errors by saving to file and open file (saves API calls)
    # json_response_to_file('newsdata.json', response['results'])
    data = {}
    supported = ['danish', 'dutch', 'english', 'finnish', 'french', 'german',
                 'hungarian', 'italian', 'norwegian', 'portugese', 'romanian',
                 'russian', 'spanish', 'swedish', 'turkish']
    obj_arr = []
    for i in response['results']:
        if i['language'] in supported:
            obj_arr.append(i)
    print("obj_arr: ", obj_arr)
    data['results'] = obj_arr
    # json_response_to_file('test.json', data)
    # ['results'] loads each object instead of array of objects
    json_response_to_mongo(data['results'], collection, db_name)

if __name__ == "__main__":

    """ fetch and save latest news """
    api = NewsDataApiClient(apikey=newsdata_api_key)
    # https://newsdata.io/documentation/#latest-news
    query = "russia ukraine"
    get_news(api, query, 'newsdata')