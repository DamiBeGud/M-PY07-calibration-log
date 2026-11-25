CREATE TABLE calibration_readings (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reference varchar(48) NOT NULL UNIQUE,
    instrument varchar(40) NOT NULL,
    value integer NOT NULL CHECK (value BETWEEN -1000000 AND 1000000)
);
CREATE INDEX calibration_readings_instrument_id ON calibration_readings (instrument, id);
