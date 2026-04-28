-- stg_ex.sql
-- Staging layer for the EX (Exposure) SDTM domain.
-- Flags dose reductions and gap between cycles.

with source as (

    select * from {{ source('sdtm_raw', 'ex') }}

),

staged as (

    select
        -- identifiers
        USUBJID                                         as subject_id,
        DOMAIN                                          as domain,
        cast(EXSEQ as integer)                          as cycle_seq,

        -- treatment
        EXTRT                                           as treatment_name,
        cast(EXDOSE as double)                          as dose_amount,
        EXDOSU                                          as dose_unit,

        -- dates
        cast(EXSTDTC as date)                           as dose_start_date,
        cast(EXENDTC as date)                           as dose_end_date,
        EPOCH                                           as epoch,

        -- derived: dose reduction flag (< 200mg = protocol max)
        case
            when cast(EXDOSE as double) < 200.0 then true
            else false
        end                                             as is_dose_reduced,

        -- derived: dose intensity % vs protocol max
        round(cast(EXDOSE as double) / 200.0 * 100, 1) as dose_intensity_pct,

        -- derived: days since previous cycle (gap detection)
        datediff(
            'day',
            lag(cast(EXSTDTC as date)) over (
                partition by USUBJID order by cast(EXSTDTC as date)
            ),
            cast(EXSTDTC as date)
        )                                               as days_since_prev_cycle,

        -- audit
        current_timestamp                               as _loaded_at

    from source

)

select * from staged
