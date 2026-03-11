from fastapi import FastAPI
import uvicorn
app = FastAPI()

@app.get('/v1/models')
def get_models():
    return {'data': [{'id': 'mock-model'}]}

@app.post('/v1/completions')
def get_completions(req: dict):
    return {
        'choices': [{
            'logprobs': {
                'top_logprobs': [{
                    'token1': -0.1,
                    'token2': -0.5,
                    'token3': -2.0
                }]
            }
        }]
    }

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8000)
