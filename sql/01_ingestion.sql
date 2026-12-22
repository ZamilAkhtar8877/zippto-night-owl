create or replace table raw_orders as 
select * 
from read_csv_auto(
  'data/raw/orders.csv',
  header = true,
  all_varchar = true
);

CREATE OR REPLACE TABLE raw_customers AS
SELECT *
FROM read_csv_auto(
    'data/raw/customers.csv',
    header = true,
    all_varchar = true
);

CREATE OR REPLACE TABLE raw_stores AS
SELECT *
FROM read_csv_auto(
    'data/raw/stores.csv',
    header = true,
    all_varchar = true
);

CREATE OR REPLACE TABLE raw_riders AS
SELECT *
FROM read_csv_auto(
    'data/raw/riders.csv',
    header = true,
    all_varchar = true
);

CREATE OR REPLACE TABLE raw_experiment_assignment AS
SELECT *
FROM read_csv_auto(
    'data/raw/experiment_assignment.csv',
    header = true,
    all_varchar = true
);

CREATE OR REPLACE TABLE raw_rider_costs AS
SELECT *
FROM read_csv_auto(
    'data/raw/cost_rider_by_hour.csv',
    header = true,
    all_varchar = true
);

CREATE OR REPLACE TABLE raw_cost_sheet AS
SELECT *
FROM read_json_auto('data/raw/cost_sheet.json');