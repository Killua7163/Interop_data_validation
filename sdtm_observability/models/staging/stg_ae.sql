-- stg_ae.sql
-- Staging layer for the AE (Adverse Events) SDTM domain.
-- Renames columns to snake_case, casts types, adds derived fields.
-- One row per adverse event per subject.

with source as (

    select * from {{ source('sdtm_raw', 'ae') }}

),

staged as (

    select
        -- subject identifier
        USUBJID                                         as subject_id,
        DOMAIN                                          as domain,

        -- AE identifiers
        cast(AESEQ as integer)                          as ae_seq,

        -- AE description
        AEDECOD                                         as ae_decoded_term,
        AETERM                                          as ae_verbatim_term,

        -- severity
        AESEV                                           as ae_severity,
        cast(AETOXGR as integer)                        as ae_toxicity_grade,

        -- serious flag
        AESER                                           as ae_serious_flag,
        case when AESER = 'Y' then true else false end  as is_serious,

        -- dates
        cast(AESTDTC as date)                           as ae_start_date,
        cast(AEENDTC as date)                           as ae_end_date,
        EPOCH                                           as epoch,

        -- derived: duration in days
        case
            when AEENDTC is not null and AESTDTC is not null
            then datediff('day', cast(AESTDTC as date), cast(AEENDTC as date))
            else null
        end                                             as ae_duration_days,

        -- derived: high-grade flag (Grade 3+)
        case
            when cast(AETOXGR as integer) >= 3 then true
            else false
        end                                             as is_high_grade,

        -- audit
        current_timestamp                               as _loaded_at

    from source

)

select * from staged
