-- stg_lb.sql
-- Staging layer for the LB (Lab Results) SDTM domain.
-- Adds normal range flags and percent-from-normal calculations.

with source as (

    select * from {{ source('sdtm_raw', 'lb') }}

),

staged as (

    select
        -- identifiers
        USUBJID                                             as subject_id,
        DOMAIN                                              as domain,
        VISIT                                               as visit,

        -- lab test
        LBTESTCD                                            as lab_test_code,
        LBTEST                                              as lab_test_name,

        -- results
        cast(LBSTRESN as double)                            as result_numeric,
        LBSTRESU                                            as result_unit,

        -- normal range
        cast(LBSTNRLO as double)                            as normal_range_low,
        cast(LBSTNRHI as double)                            as normal_range_high,

        -- date
        cast(LBDTC as date)                                 as lab_date,

        -- derived: abnormality flag
        case
            when cast(LBSTRESN as double) < cast(LBSTNRLO as double) then 'LOW'
            when cast(LBSTRESN as double) > cast(LBSTNRHI as double) then 'HIGH'
            else 'NORMAL'
        end                                                 as abnormality_flag,

        -- derived: is abnormal boolean
        case
            when cast(LBSTRESN as double) < cast(LBSTNRLO as double)
              or cast(LBSTRESN as double) > cast(LBSTNRHI as double)
            then true else false
        end                                                 as is_abnormal,

        -- derived: percent deviation from midpoint of normal range
        round(
            (cast(LBSTRESN as double)
                - ((cast(LBSTNRLO as double) + cast(LBSTNRHI as double)) / 2.0))
            / ((cast(LBSTNRHI as double) - cast(LBSTNRLO as double)) / 2.0) * 100,
        1)                                                  as pct_deviation_from_midnormal,

        -- audit
        current_timestamp                                   as _loaded_at

    from source

)

select * from staged
