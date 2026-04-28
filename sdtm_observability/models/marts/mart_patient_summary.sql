-- mart_patient_summary.sql
-- One row per subject. Joins all 4 SDTM staging models into a
-- patient-level summary table used by the observability agent
-- and the clinical dashboard.

with ae_summary as (

    select
        subject_id,
        count(*)                                        as total_aes,
        max(ae_toxicity_grade)                          as max_ae_grade,
        sum(case when is_serious then 1 else 0 end)     as serious_ae_count,
        sum(case when is_high_grade then 1 else 0 end)  as high_grade_ae_count,
        min(ae_start_date)                              as first_ae_date

    from {{ ref('stg_ae') }}
    group by subject_id

),

lb_summary as (

    select
        subject_id,
        count(*)                                        as total_lab_results,
        sum(case when is_abnormal then 1 else 0 end)    as abnormal_lab_count,
        max(case when lab_test_code = 'ALT'
            then result_numeric end)                    as peak_alt,
        min(case when lab_test_code = 'WBC'
            then result_numeric end)                    as nadir_wbc

    from {{ ref('stg_lb') }}
    group by subject_id

),

best_response as (

    select
        subject_id,
        response_result                                 as best_response,
        response_date                                   as best_response_date

    from {{ ref('stg_rs') }}
    qualify row_number() over (
        partition by subject_id
        order by response_rank asc
    ) = 1

),

ex_summary as (

    select
        subject_id,
        max(cycle_seq)                                  as total_cycles,
        sum(case when is_dose_reduced then 1 else 0 end) as dose_reduction_count,
        min(dose_intensity_pct)                         as min_dose_intensity_pct,
        min(dose_start_date)                            as treatment_start_date

    from {{ ref('stg_ex') }}
    group by subject_id

)

select
    ae.subject_id,

    -- AE profile
    ae.total_aes,
    ae.max_ae_grade,
    ae.serious_ae_count,
    ae.high_grade_ae_count,

    -- Lab profile
    lb.total_lab_results,
    lb.abnormal_lab_count,
    lb.peak_alt,
    lb.nadir_wbc,
    case when lb.abnormal_lab_count > 0 then true else false end   as has_lab_abnormality,

    -- Response
    br.best_response,
    br.best_response_date,
    case when br.best_response in ('CR', 'PR') then true
         else false end                                            as is_responder,

    -- Treatment exposure
    ex.total_cycles,
    ex.dose_reduction_count,
    ex.min_dose_intensity_pct,
    ex.treatment_start_date,

    -- Audit
    current_timestamp                                              as _loaded_at

from ae_summary ae
left join lb_summary lb    on ae.subject_id = lb.subject_id
left join best_response br on ae.subject_id = br.subject_id
left join ex_summary ex    on ae.subject_id = ex.subject_id

order by ae.subject_id
