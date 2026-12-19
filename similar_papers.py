from flask_restful import Resource
import requests
from requests.exceptions import RequestException
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
class Similar(Resource):
    def get(self, openalex_id):
        # print("SIMILAR GET EXECUTED", openalex_id, flush=True)
        url = f"https://api.openalex.org/works/{openalex_id}"

        try:
            r = requests.get(url, timeout=15)
        except RequestException as e:
            return {
                'log': str(e)
            }, 503

        if r.status_code == 404:
            return{
                'data': 'Not found'
            }, 404

        if r.status_code != 200:
            return{
                'log': 'open_alex api error'
            }, 502

        try:
            data = r.json()
            print(data)
        except ValueError:
            return{
                'log': 'invalid Json returned by api'
            }, 502

        if not isinstance(data, dict):
            return{
                'log': "Bad Responce Format; Expected type(dict) or JSON"
            }, 502

        related_works = data.get('referenced_works') or []
        related_work_id = [
            url.split('/')[-1]

            for url in related_works
        ]

        # print(related_works)

        parms = {
            'filter':f"ids.openalex:{'|'.join(related_work_id)}",
            'per_page':10,
            'select':'id, title, abstract_inverted_index'
        }

        def abstract(inverted_index):
            if not inverted_index:
                return "No abstract"
            text = ' '
            word_pos = []
            for key, value in inverted_index.items():
                for pos in value:
                    word_pos.append((pos, key))
            word_pos.sort(key= lambda x: x[0])
            return text.join([word for _, word in word_pos])
        
        metadata = []

        batch_fetch_url = 'https://api.openalex.org/works'
        batch_r = requests.get(batch_fetch_url, params=parms, timeout=15)
        # print(batch_r.json()['results'][0])

        for item in batch_r.json().get('results'):
            metadata.append(item)

        for item in metadata:
            reconstructed = abstract(item.get('abstract_inverted_index'))
            item['abstract'] = reconstructed

        for i in metadata:
            del i['abstract_inverted_index']

        orignal_abstract = abstract(data.get('abstract_inverted_index'))
        corpus = [orignal_abstract]
        for abs_ in metadata:
            corpus.append(abs_["abstract"])            

        vectorizer = TfidfVectorizer()
        x = vectorizer.fit_transform(corpus)

        scores = cosine_similarity(x[0], x[1:]).ravel()

        for item, score in zip(metadata, scores):
            item['similarity_from_orignal'] = round(float(score), 4)

        return {
            'related':{
                'works': related_works,
                'count': len(related_works),
                'related_works_id':related_work_id
            },
            'metadata':metadata
        }
