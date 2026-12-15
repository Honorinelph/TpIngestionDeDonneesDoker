CREATE TABLE mesures_source (
    station_code text NOT NULL,
    date_utc text NOT NULL,
    temp_c double precision,
    humidite double precision,
    pluie_mm double precision
);
INSERT INTO mesures_source VALUES
('GRENOBLE','2024-10-15T00:00:00Z',9.1,82,0),
('GRENOBLE','2024-10-15T01:00:00Z',8.8,85,0),
('GRENOBLE','2024-10-15T02:00:00Z',8.3,87,0.2),
('GRENOBLE','2024-10-15T03:00:00Z',8.0,89,0.4),
('GRENOBLE','2024-10-15T04:00:00Z',7.9,90,0.1);
CREATE TABLE mesures_ingerees (
    station_id text NOT NULL,
    observed_at timestamptz NOT NULL,
    temperature_c double precision NOT NULL CHECK (temperature_c BETWEEN -60 AND 60),
    humidity_pct double precision NOT NULL CHECK (humidity_pct BETWEEN 0 AND 100),
    precipitation_mm double precision NOT NULL CHECK (precipitation_mm >= 0 AND precipitation_mm < 'Infinity'::double precision),
    source text NOT NULL CHECK (source IN ('api','sql','s3')),
    PRIMARY KEY (station_id, observed_at)
);
