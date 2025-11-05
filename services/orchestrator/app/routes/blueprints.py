from fastapi import APIRouter
import uuid

router = APIRouter(prefix='/blueprints', tags=['blueprints'])
blueprints = {}

@router.post('/')
def create_blueprint(bp: dict):
    id = uuid.uuid4().hex
    bp['id'] = id
    bp['status'] = 'draft'
    blueprints[id] = bp
    return bp

@router.get('/')
def list_blueprints():
    return list(blueprints.values())
