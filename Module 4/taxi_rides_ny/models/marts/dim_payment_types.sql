WITH payment_type_lookup AS (
    SELECT *
     FROM {{ ref('payment_type_lookup') }}
),
renamed AS (
    SELECT payment_type AS payment_type_id
        , description AS payment_type
     FROM payment_type_lookup
    )

SELECT *
  FROM renamed
