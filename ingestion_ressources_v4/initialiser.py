from time import sleep
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from botocore.exceptions import (ClientError, EndpointConnectionError,
                                 ConnectTimeoutError, ReadTimeoutError,
                                 ConnectionClosedError)
from config_tp import get_engine, get_s3, BASE, BUCKET, OBJECT_KEY


def attendre(operation, nom):
    """Relancer les indisponibilités temporaires, pas les erreurs de configuration."""
    for tentative in range(30):
        try:
            return operation()
        except OperationalError as exc:
            # Une connexion refusée peut ne pas avoir de SQLSTATE.
            etat = getattr(exc.orig, 'sqlstate', None) or getattr(exc.orig, 'pgcode', None)
            message = str(exc.orig).lower()
            if etat and not (etat.startswith('08') or etat == '57P03'):
                raise
            if not etat and not any(m in message for m in (
                'connection refused', 'timeout expired', 'connection timed out',
                'server closed the connection', 'the database system is starting up')):
                raise
            derniere = exc
        except (EndpointConnectionError, ConnectTimeoutError, ReadTimeoutError,
                ConnectionClosedError) as exc:
            derniere = exc
        except ClientError as exc:
            statut = exc.response.get('ResponseMetadata', {}).get('HTTPStatusCode', 0)
            if statut not in (429, 500, 502, 503, 504):
                raise
            derniere = exc
        if tentative == 29:
            raise RuntimeError(f'{nom} indisponible : vérifier docker compose logs.') from derniere
        sleep(3)


def main():
    # Un fichier absent doit être signalé immédiatement, avant toute connexion.
    contenu = (BASE / 'data/annecy.csv').read_bytes()
    engine = get_engine()
    s3 = get_s3()

    def verifier_postgres():
        with engine.connect() as conn:
            conn.execute(text('SELECT COUNT(*) FROM mesures_source')).scalar_one()

    try:
        attendre(verifier_postgres, 'PostgreSQL')
        attendre(lambda: s3.head_bucket(Bucket=BUCKET), 'Stockage S3')
        attendre(lambda: s3.put_object(Bucket=BUCKET, Key=OBJECT_KEY, Body=contenu), 'Écriture S3')
        print('PostgreSQL et stockage S3 prêts.')
    finally:
        engine.dispose()


if __name__ == '__main__':
    main()
