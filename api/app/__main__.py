import uvicorn
from app.server import app

import argparse

parser = argparse.ArgumentParser(
    prog='media_search_server',
    description='Run MediaSearch within a FastAPI application'
)
parser.add_argument(
    '-o',
    '--host',
    action='store',
    dest='host',
    default='0.0.0.0'
)
parser.add_argument(
    '-p',
    '--port',
    action='store',
    dest='port',
    type=int,
    default=8888
)

args = parser.parse_args()

uvicorn.run(app, host=args.host, port=args.port)
