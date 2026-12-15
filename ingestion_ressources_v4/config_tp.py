from sqlalchemy import create_engine
import boto3
from botocore.config import Config
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB_URL = 'postgresql+psycopg://formation:formation@127.0.0.1:55432/meteo'
BUCKET = 'archives-meteo'
OBJECT_KEY = 'archives/annecy.csv'

def get_engine():
    return create_engine(DB_URL, pool_pre_ping=True, connect_args={'connect_timeout': 5})

def get_s3():
    return boto3.client('s3', endpoint_url='http://127.0.0.1:18333',
                        aws_access_key_id='formation', aws_secret_access_key='formation-secret',
                        region_name='us-east-1', config=Config(signature_version='s3v4',
                        s3={'addressing_style': 'path'}, connect_timeout=3, read_timeout=5,
                        retries={'total_max_attempts': 1}))
