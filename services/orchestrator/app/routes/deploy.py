from fastapi import APIRouter
import uuid

router = APIRouter(prefix='/deploy', tags=['deploy'])
deployments = {}

@router.post('/{bp_id}')
def deploy_blueprint(bp_id: str):
    id = uuid.uuid4().hex
    endpoint = f'http://localhost:8000/infer/{id}'
    deployments[id] = {'id': id, 'endpoint': endpoint, 'status': 'ready'}
    return {'endpoint': endpoint, 'version': 'v0'}

@router.post('/infer/{id}')
def infer(id: str, payload: dict):
    text = payload.get('input', {}).get('text', '')
    return {'output': {'text': f'Mock response for: {text}'}}
