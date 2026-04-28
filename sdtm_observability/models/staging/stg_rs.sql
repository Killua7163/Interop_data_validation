-- stg_rs.sql
-- Staging layer for the RS (Disease Response) SDTM domain.
-- Adds RECIST response ranking for best-response calculations.

with source as (

    select * from {{ source('sdtm_raw', 'rs') }}

),

staged as (

    select
        -- identifiers
        USUBJID                                         as subject_id,
        DOMAIN                                          as domain,
        VISIT                                           as visit,

        -- response test
        RSTESTCD                                        as response_test_code,
        RSSTRESC                                        as response_result,
        RSDECOD                                         as response_decoded,
        RSEVAL                                          as evaluator,

        -- date
        cast(RSDTC as date)                             as response_date,

        -- derived: numeric rank for best-response logic (lower = better)
        case RSSTRESC
            when 'CR' then 1
            when 'PR' then 2
            when 'SD' then 3
            when 'PD' then 4
            else 5
        end                                             as response_rank,

        -- derived: is favourable response
        case
            when RSSTRESC in ('CR', 'PR') then true
            else false
        end                                             as is_response,

        -- derived: assessment sequence per subject
        row_number() over (
            partition by USUBJID
            order by cast(RSDTC as date)
        )                                               as assessment_num,

        -- audit
        current_timestamp                               as _loaded_at

    from source

)

select * from staged
