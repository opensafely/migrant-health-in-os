# #############################################################################
# Shared utility functions for analyses in OpenSAFELY-TPP
# - Author: Yamina Boukari
# - Bennett Institute for Applied Data Science, University of Oxford, 2026
# #############################################################################

from ehrql import when, case
from ehrql.tables.tpp import patients, ons_deaths


def build_date_of_death():
    """
    Return the earliest available date of death from primary
    care and ONS death records.

    If only one source contains a date of death, use that date.
    If neither source contains a date of death, return null.
    """

    return case(
        when(
            patients.date_of_death.is_not_null()
            & ons_deaths.date.is_not_null()
            & (patients.date_of_death <= ons_deaths.date)
        ).then(patients.date_of_death),

        when(
            patients.date_of_death.is_not_null()
            & ons_deaths.date.is_not_null()
            & (ons_deaths.date < patients.date_of_death)
        ).then(ons_deaths.date),

        when(patients.date_of_death.is_not_null()).then(
            patients.date_of_death
        ),

        when(ons_deaths.date.is_not_null()).then(
            ons_deaths.date
        ),
    )