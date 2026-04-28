-- mart_ae_safety_signals.sql
-- Identifies safety signals: AE clusters, serious events,
-- dose-response patterns. Used by the observability agent
-- and safety monitoring board (SMB) reports.

with ae_with_exposure as (

    select
        ae.subject_id,
        ae.ae_decoded_term,
        ae.ae_toxicity_grade,
        ae.ae_severity,
        ae.is_serious,
        ae.is_high_grade,
        ae.ae_start_date,
        ae.ae_end_date,
        ae.epoch,
        ex.dose_amount,
        ex.is_dose_reduced

    from {{ ref('stg_ae') }} ae
    left join {{ ref('stg_ex') }} ex
        on ae.subject_id = ex.subject_id
        and ae.epoch = ex.epoch

),

signal_summary as (

    select
        ae_decoded_term                                 as ae_term,
        count(distinct subject_id)                      as affected_subjects,
        count(*)                                        as total_occurrences,
        max(ae_toxicity_grade)                          as max_grade,
        sum(case when is_serious then 1 else 0 end)     as serious_count,
        sum(case when is_high_grade then 1 else 0 end)  as high_grade_count,
        sum(case when is_dose_reduced then 1 else 0 end) as associated_dose_reductions,

        -- signal flag: seen in 2+ subjects at Grade 3+
        case
            when count(distinct subject_id) >= 2
             and max(ae_toxicity_grade) >= 3
            then true else false
        end                                             as is_safety_signal

    from ae_with_exposure
    group by ae_decoded_term

)

select
    *,
    round(serious_count * 100.0 / total_occurrences, 1) as serious_rate_pct,
    current_timestamp                                   as _loaded_at

from signal_summary
order by is_safety_signal desc, max_grade desc, affected_subjects desc
