import requests
from requests.exceptions import RequestException
from flask_restful import Resource

class CitationGraph(Resource):
    def get(self, openalex_id):

        url = f"https://api.openalex.org/works/{openalex_id}"

        try:
            r = requests.get(url, timeout=15)
        except RequestException as e: 
            return {
                'error_details': str(e),
            }, 503

        if r.status_code == 404:
            return {
                'error': 'Paper Not Found'
            }, 404
        if r.status_code != 200:
            return {
                'error':'Openalex_api error'
            }, 502

        try:
            data = r.json()
        except ValueError:
            return{
                'error':'invalid json returned by external api'
            }, 502

        references = data.get("referenced_works") or []
        print(references)
        ref_count = len(references)

        nodes = []
        edges = []

        nodes.append(
                        {
                            'id': data.get('id'),
                            'title': data.get('title'),
                        }
                    )

        for reference in references:
            work_id = reference.split('/')[-1]
            url = f'https://api.openalex.org/works/{work_id}'
            try:
                r = requests.get(url, timeout=20)
                print(r.status_code)
            except RequestException as e:
                continue
            
            if r.status_code != 200:
                continue

            if r.status_code == 200:

                try:
                    paper = r.json()
                except ValueError:
                    continue

                paper_id = paper.get('id')
                if not paper_id:
                    continue

                nodes.append(
                    {
                        'id':paper.get('id'),
                        'title':paper.get('title')
                    }
                )

                edges.append(
                    {
                        'source_id': data.get('id'),
                        'target_id': paper.get('id'),
                        'relationship': "cites"
                    }
                )
        # print(edges)
        # print(nodes)


        return{
            'paper':{
                'id':data['id'],
                'title': data['title']
            },
            'refs': {
                'reference_count': ref_count,
                'referenced_works': references,
            },
            'edges': edges,
            'nodes': nodes
        }

