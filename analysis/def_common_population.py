# #############################################################################
# Definition of the common study population for annual estimates in OpenSAFELY-TPP
# - Author: Yamina Boukari
# - Bennett Institute for Applied Data Science, University of Oxford, 2026
# #############################################################################

# This script defines reusable functions for constructing the denominators
# used in the annual disease estimates.

# Specifically, this script:
#   1) identifies individuals who are alive and registered with a GP
#      practice at the end of each annual interval
#   2) identifies practice registrations that overlap each annual interval
#   3) calculates registration duration in days within each annual interval
#   4) applies disease-specific minimum and/or maximum age restrictions
#      to both the eligible population and registration duration

# Age eligibility is assessed at the end of each annual interval.

# The functions are called within measures.py to generate annual disease
# estimates using either the eligible population at the end of each
# interval or registration duration as the denominator.

from ehrql import INTERVAL, maximum_of, minimum_of, case, when
from ehrql.tables.tpp import patients, practice_registrations
from analysis.def_utilities import build_date_of_death

def build_common_population():

    date_of_death = build_date_of_death()

    is_alive = (
        date_of_death.is_null()
        | (date_of_death > INTERVAL.end_date)
    )

    was_registered_at_year_end = (
        practice_registrations
        .where(
            practice_registrations.start_date
            <= INTERVAL.end_date
        )
        .except_where(
            practice_registrations.end_date
            < INTERVAL.end_date
        )
        .exists_for_patient()
    )

    eligible_group = (
        is_alive & was_registered_at_year_end
    )

    registrations_in_interval = (
        practice_registrations
        .where(
            (
                practice_registrations.start_date
                .is_on_or_before(INTERVAL.end_date)
            )
            &
            (
                practice_registrations.end_date
                .is_on_or_after(INTERVAL.start_date)
                |
                practice_registrations.end_date.is_null()
            )
        )
    )

    registration_start = maximum_of(
        registrations_in_interval
        .start_date.minimum_for_patient(),
        INTERVAL.start_date
    )

    registration_end = case(
        when(
            registrations_in_interval
            .where(
                registrations_in_interval.end_date.is_null()
            )
            .exists_for_patient()
        ).then(INTERVAL.end_date),
        otherwise=minimum_of(
            registrations_in_interval
            .end_date.maximum_for_patient(),
            INTERVAL.end_date
        )
    )

    registration_duration = (
        registration_end - registration_start
    ).days + 1

    return eligible_group, registration_duration


def apply_age_restriction(
    eligible_group,
    registration_duration,
    min_age=None,
    max_age=None,
):

    if min_age is None and max_age is None:
        return eligible_group, registration_duration

    age = patients.age_on(INTERVAL.end_date)

    if min_age is not None:
        age_eligible = age >= min_age
    else:
        age_eligible = age <= max_age

    if max_age is not None:
        age_eligible = age_eligible & (age <= max_age)

    eligible_group = eligible_group & age_eligible

    registration_duration = case(
        when(age_eligible).then(registration_duration),
        otherwise=0
    )

    return eligible_group, registration_duration