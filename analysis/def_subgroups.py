# #############################################################################
# Definition of subgroups for annual estimates in OpenSAFELY-TPP
# - Author: Yamina Boukari
# - Bennett Institute for Applied Data Science, University of Oxford, 2026
# #############################################################################

# This script defines reusable subgroup variables for the annual estimates:
#   1) defining the age reference date as the end of each annual interval,
#      or the date of death if death occurred on or before the interval end
#   2) calculating age at the reference date
#   3) categorising individuals into predefined age bands

from ehrql import INTERVAL, case, when
from ehrql.tables.tpp import patients
from analysis.def_utilities import build_date_of_death

# age

date_of_death = build_date_of_death()

age_reference_date = case(when(date_of_death.is_on_or_before(INTERVAL.end_date)
    ).then(date_of_death),
    otherwise=INTERVAL.end_date)

age = patients.age_on(age_reference_date)

age_band = case(
        when(age < 16).then("0-15"),
        when((age >= 16) & (age < 25)).then("16-24"),
        when((age >= 25) & (age < 35)).then("25-34"),
        when((age >= 35) & (age < 50)).then("35-49"),
        when((age >= 50) & (age < 65)).then("50-64"),
        when((age >= 65) & (age < 75)).then("65-74"),
        when((age >= 75) & (age < 85)).then("75-84"),
        when(age >= 85).then("85 plus"),
        otherwise="missing",
    )


