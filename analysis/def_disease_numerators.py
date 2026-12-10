
# #############################################################################
# Definition of QOF disease register numerators in OpenSAFELY-TPP
# - Author: Yamina Boukari
# - Bennett Institute for Applied Data Science, University of Oxford, 2026
# #############################################################################

# This script defines reusable functions for identifying individuals who
# meet the criteria for inclusion in the Quality and Outcomes Framework
# (QOF) disease registers (v51) accessed December 2026: https://digital.nhs.uk/data-and-information/data-collections-and-data-sets/data-collections/primary-care-business-rules/business-rules/quality-and-outcomes-framework-qof-business-rules-v51-2026/

# Specifically, this script:
#   1) retrieves disease-specific codelists
#   2) defines a generic disease register numerator based on diagnosis
#      codes, resolution codes, diagnosis dates and age restrictions
#   3) defines disease-specific numerators for registers requiring more
#      complex eligibility criteria, including:
#         - Non-diabetic hyperglycaemia (NDH)
#         - Chronic kidney disease (CKD)
#         - Osteoporosis
#         - Chronic obstructive pulmonary disease (COPD)
#         - Obesity
#         - Conditions requiring evidence of both diagnosis and treatment
#   4) selects the appropriate numerator function based on the
#      disease-specific configuration

# Disease register membership is evaluated separately for each annual
# interval using clinical events and medication records dated on or
# before the interval end date, with additional disease-specific
# temporal restrictions applied where required.

# The functions are called within measures.py to generate annual
# disease estimates overall and by migration status and other subgroups.

from ehrql import INTERVAL, case, when, minimum_of, days, months, years
from ehrql.tables.tpp import clinical_events, patients, medications
from ehrql.tables.core import practice_registrations

from analysis import codelists

def resolve_codelists(name):
    if name is None:
        return None

    return getattr(codelists, name)

def build_disease_numerator(
    codelist,
    resolved_codelist=None,
    diagnosis_start_date=None,
    exclusion_includes_same_day=False,
    min_age=None, # note: I have included min_age here (even though it is also in the measures.py denominator) to allow for this function to be re-usable for QOF calculations in projects that are not using the measures framework.
):

    codelist = resolve_codelists(codelist)
    resolved_codelist = resolve_codelists(resolved_codelist)

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    diagnosis = events.where(
        events.snomedct_code.is_in(codelist)
    )

    if diagnosis_start_date is not None:
        diagnosis = diagnosis.where(
            diagnosis.date >= diagnosis_start_date
        )

    if resolved_codelist is None:
        numerator = diagnosis.exists_for_patient()

    else:
        resolved = events.where(
            events.snomedct_code.is_in(resolved_codelist)
        )

        latest_diagnosis = diagnosis.date.maximum_for_patient()

        if exclusion_includes_same_day:
            exclusion_after_diagnosis = resolved.where(
                resolved.date >= latest_diagnosis
            )
        else:
            exclusion_after_diagnosis = resolved.where(
                resolved.date > latest_diagnosis
            )

        numerator = (
            latest_diagnosis.is_not_null()
            & ~exclusion_after_diagnosis.exists_for_patient()
        )

    if min_age is not None:
        numerator = (
            numerator
            & (patients.age_on(INTERVAL.end_date) >= min_age)
        )

    return numerator


def build_ndh_numerator(config):

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    ndh_codes = resolve_codelists(config["codelist"])
    gdm_codes = resolve_codelists(config["gdm_codelist"])
    diabetes_codes = resolve_codelists(config["diabetes_codelist"])
    resolved_codes = resolve_codelists(config["resolved_codelist"])

    qualifying_codes = ndh_codes + gdm_codes

    ndh = events.where(
        events.snomedct_code.is_in(ndh_codes)
    )

    gdm = events.where(
        events.snomedct_code.is_in(gdm_codes)
    )

    qualifying = events.where(
        events.snomedct_code.is_in(qualifying_codes)
    )

    diabetes = events.where(
        events.snomedct_code.is_in(diabetes_codes)
    )

    resolved = events.where(
        events.snomedct_code.is_in(resolved_codes)
    )

    latest_diabetes = diabetes.date.maximum_for_patient()

    latest_resolution = (
        resolved
        .where(resolved.date > latest_diabetes) # use of > aligns with the QOF definition of resolved diabetes ("the date of the latest diabetes resolved code recorded after each associated previous diabetes diagnosis")
        .date.maximum_for_patient()
    )

    no_diabetes = latest_diabetes.is_null()
    diabetes_resolved = latest_resolution.is_not_null()

    qualifying_during_interval = qualifying.where(
        qualifying.date >= INTERVAL.start_date
    )

    first_diabetes = diabetes.date.minimum_for_patient()

    qualifying_before_diabetes = (
        qualifying_during_interval
        .where(
            first_diabetes.is_null()
            | (qualifying_during_interval.date < first_diabetes)
        )
        .exists_for_patient()
    )

    latest_resolution_any = resolved.date.maximum_for_patient()

    diabetes_before_resolution = (
        diabetes
        .where(diabetes.date < latest_resolution_any)
        .date.maximum_for_patient()
    )

    qualifying_after_diabetes = (
        qualifying_during_interval
        .where(
            qualifying_during_interval.date >= diabetes_before_resolution
        )
        .exists_for_patient()
    )

    qualifying_before_start = qualifying.where(
        qualifying.date < INTERVAL.start_date
    )

    latest_diabetes_at_start = (
        diabetes
        .where(diabetes.date <= INTERVAL.start_date)
        .date.maximum_for_patient()
    )

    diabetes_at_start_resolved = (
        resolved
        .where(resolved.date > latest_diabetes_at_start)
        .exists_for_patient()
    )

    rule_1 = (
        gdm.exists_for_patient()
        |
        (
            (patients.age_on(INTERVAL.end_date) >= 18)
            & ndh.exists_for_patient()
        )
    )

    rule_2 = no_diabetes

    rule_3 = diabetes_resolved

    rule_4 = (
        qualifying_during_interval.exists_for_patient()
        &
        (
            qualifying_before_diabetes
            |
            (
                latest_resolution_any.is_not_null()
                & diabetes_before_resolution.is_not_null()
                & qualifying_after_diabetes
            )
        )
    )

    rule_5 = (
        qualifying_before_start.exists_for_patient()
        &
        (
            latest_diabetes_at_start.is_null()
            | diabetes_at_start_resolved
        )
    )

    return (
        rule_1
        &
        (
            rule_2
            | rule_3
            | rule_4
            | rule_5
        )
    )



def build_ckd_numerator(config):

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    ckd_stage_3_to_5_codes = resolve_codelists(config["codelist"])
    ckd_stage_1_to_2_codes = resolve_codelists(config["ckd_1_2_codelist"])
    ckd_resolved_codes = resolve_codelists(config["resolved_codelist"])

    ckd_3_5 = events.where(
        events.snomedct_code.is_in(ckd_stage_3_to_5_codes)
    )

    ckd_1_2 = events.where(
        events.snomedct_code.is_in(ckd_stage_1_to_2_codes)
    )

    ckd_resolved = events.where(
        events.snomedct_code.is_in(ckd_resolved_codes)
    )

    latest_ckd_3_5 = (
        ckd_3_5.date.maximum_for_patient()
    )

    ckd_1_2_after_ckd_3_5 = ckd_1_2.where(
        ckd_1_2.date > latest_ckd_3_5
    )

    latest_ckd_1_2_after_ckd_3_5 = (
        ckd_1_2_after_ckd_3_5.date.maximum_for_patient()
    )

    ckd_resolved_after_ckd_3_5 = ckd_resolved.where(
        ckd_resolved.date > latest_ckd_3_5
    )

    latest_ckd_resolved_after_ckd_3_5 = (
        ckd_resolved_after_ckd_3_5.date.maximum_for_patient()
    )

    rule_1 = (
        patients.age_on(INTERVAL.end_date) >= 18
    )

    rule_2 = (
        latest_ckd_3_5.is_not_null()
        & latest_ckd_1_2_after_ckd_3_5.is_null()
        & latest_ckd_resolved_after_ckd_3_5.is_null()
    )

    return rule_1 & rule_2


def build_osteoporosis_reg1_numerator(config):

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    osteoporosis_codes = resolve_codelists(config["codelist"])
    dxa_scan_codes = resolve_codelists(config["dxa_codelist"])
    dxa2_scan_codes = resolve_codelists(config["dxa2_codelist"])
    fragility_fracture_codes = resolve_codelists(
        config["fragility_fracture_codelist"]
    )

    osteoporosis = events.where(
        events.snomedct_code.is_in(osteoporosis_codes)
    )

    dxa_scan = events.where(
        events.snomedct_code.is_in(dxa_scan_codes)
    )

    dxa2_scan = events.where(
        events.snomedct_code.is_in(dxa2_scan_codes)
    )

    fragility_fracture = events.where(
        events.snomedct_code.is_in(fragility_fracture_codes)
    )

    fragility_fracture_since_2012 = fragility_fracture.where(
        fragility_fracture.date >= "2012-04-01"
    )

    dxa2_osteoporotic = dxa2_scan.where(
        dxa2_scan.numeric_value <= -2.5
    )

    rule_1 = (
        (patients.age_on(INTERVAL.end_date) >= config["min_age"])
        & (patients.age_on(INTERVAL.end_date) <= config["max_age"])
    )

    rule_2 = (
        fragility_fracture_since_2012.exists_for_patient()
        & osteoporosis.exists_for_patient()
        & (
            dxa_scan.exists_for_patient()
            | dxa2_osteoporotic.exists_for_patient()
        )
    )

    return rule_1 & rule_2

def build_osteoporosis_reg2_numerator(config):

    osteoporosis = build_disease_numerator(
        codelist=config["codelist"],
        min_age=config["min_age"],
    )

    fragility_fracture_codes = resolve_codelists(
        config["fragility_fracture_codelist"]
    )

    fragility_fracture = clinical_events.where(
        clinical_events.snomedct_code.is_in(
            fragility_fracture_codes
        )
        & (clinical_events.date >= "2014-04-01")
        & (clinical_events.date <= INTERVAL.end_date)
    )

    return (
        osteoporosis
        & fragility_fracture.exists_for_patient()
    )


def build_copd_numerator(config):

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    copd_diagnosis_codes = resolve_codelists(
        config["codelist"]
    )

    copd_administrative_codes = resolve_codelists(
        config["administrative_codelist"]
    )

    copd_resolved_codes = resolve_codelists(
        config["resolved_codelist"]
    )

    fev1fvc_codes = resolve_codelists(
        config["fev1fvc_codelist"]
    )

    fev1fvc_below_70_codes = resolve_codelists(
        config["fev1fvc_below_70_codelist"]
    )

    # Clinical events

    # COPDDIAG_DAT: all COPD diagnosis codes
    COPDDIAG_DAT_copd_diagnosis = events.where(
        events.snomedct_code.is_in(copd_diagnosis_codes)
    )

    copd_administrative = events.where(
        events.snomedct_code.is_in(copd_administrative_codes)
    )

    copd_resolved = events.where(
        events.snomedct_code.is_in(copd_resolved_codes)
    )

    fev1fvc = events.where(
        events.snomedct_code.is_in(fev1fvc_codes)
    )

    fev1fvc_below_70 = events.where(
        events.snomedct_code.is_in(fev1fvc_below_70_codes)
    )

    # COPDPROC_DAT: administrative codes in preceding 2 years
    COPDPROC_DAT_copd_administrative_recent = copd_administrative.where(
        copd_administrative.date > INTERVAL.end_date - years(2)
    )

    # COPDRES_DAT: latest COPD resolved code
    COPDRES_DAT_latest_copd_resolved = (
        copd_resolved.date.maximum_for_patient()
    )

    COPDDIAG_DAT_earliest_copd_diagnosis = (
        COPDDIAG_DAT_copd_diagnosis.date.minimum_for_patient()
    )

    COPDPROC_DAT_earliest_copd_administrative = (
        COPDPROC_DAT_copd_administrative_recent.date.minimum_for_patient()
    )

    # COPDEAR_DAT: earliest qualifying COPD event
    COPDEAR_DAT_copd_earliest = minimum_of(
        COPDDIAG_DAT_earliest_copd_diagnosis,
        COPDPROC_DAT_earliest_copd_administrative,
    )

    # COPDLAT_DAT: earliest qualifying COPD event
    # strictly after the latest resolution

    earliest_diagnosis_after_resolution = (
        COPDDIAG_DAT_copd_diagnosis
        .where(COPDDIAG_DAT_copd_diagnosis.date > COPDRES_DAT_latest_copd_resolved)
        .date.minimum_for_patient()
    )

    earliest_administrative_after_resolution = (
        COPDPROC_DAT_copd_administrative_recent
        .where(COPDPROC_DAT_copd_administrative_recent.date > COPDRES_DAT_latest_copd_resolved)
        .date.minimum_for_patient()
    )

    COPDLAT_DAT_copd_earliest = minimum_of(
            earliest_diagnosis_after_resolution,
            earliest_administrative_after_resolution
        )

    # EUNRESCOPD_DAT: earliest unresolved COPD diagnosis

    EUNRESCOPD_DAT_earliest_unresolved_copd = case(
        when(COPDRES_DAT_latest_copd_resolved.is_null() 
             & 
             COPDEAR_DAT_copd_earliest.is_not_null()).then(
                 COPDEAR_DAT_copd_earliest
        ),
        otherwise=COPDLAT_DAT_copd_earliest,
    )

    # Qualifying spirometry

    fev1fvc_low = fev1fvc.where(
        fev1fvc.numeric_value < 0.7
    )

    # FEV1FVCDIAG_DAT / FEV1FVCL70DIAG_DAT

    FEV1FVCDIAG_DAT_spirometry_around_diagnosis = fev1fvc_low.where(
        (fev1fvc_low.date >= EUNRESCOPD_DAT_earliest_unresolved_copd - days(93))
        & (fev1fvc_low.date <= EUNRESCOPD_DAT_earliest_unresolved_copd + days(186))
    )

    FEV1FVCL70DIAG_DAT_coded_spirometry_around_diagnosis = fev1fvc_below_70.where(
        (fev1fvc_below_70.date >= EUNRESCOPD_DAT_earliest_unresolved_copd - days(93))
        & (fev1fvc_below_70.date <= EUNRESCOPD_DAT_earliest_unresolved_copd + days(186))
    )

    # REG_DAT: registration at achievement date

    registration = practice_registrations.for_patient_on(
        INTERVAL.end_date
    )

    registration_date = registration.start_date

    # FEV1FVCREG_DAT / FEV1FVCL70REG_DAT

    FEV1FVCREG_DAT_spirometry_around_registration = fev1fvc_low.where(
        (fev1fvc_low.date >= registration_date - days(93))
        & (fev1fvc_low.date <= registration_date + days(186))
    )

    FEV1FVCL70REG_DAT_coded_spirometry_around_registration = fev1fvc_below_70.where(
        (fev1fvc_below_70.date >= registration_date - days(93))
        & (fev1fvc_below_70.date <= registration_date + days(186))
    )

    # Rule 1: earliest unresolved COPD before 1 April 2023

    rule_1 = (
        EUNRESCOPD_DAT_earliest_unresolved_copd < "2023-04-01"
    )

    # Rule 2: COPD from 1 April 2023 with qualifying
    # spirometry around diagnosis

    rule_2 = (
        (EUNRESCOPD_DAT_earliest_unresolved_copd >= "2023-04-01")
        & (
            FEV1FVCDIAG_DAT_spirometry_around_diagnosis.exists_for_patient()
            | FEV1FVCL70DIAG_DAT_coded_spirometry_around_diagnosis.exists_for_patient()
        )
    )

    # Rule 3: remaining patients with COPD from 1 April
    # 2023, recent registration and qualifying spirometry

    rule_3 = (
        ~rule_1
        & ~rule_2
        & (EUNRESCOPD_DAT_earliest_unresolved_copd >= "2023-04-01")
        & (registration_date > INTERVAL.end_date - months(12))
        & (
            FEV1FVCREG_DAT_spirometry_around_registration.exists_for_patient()
            | FEV1FVCL70REG_DAT_coded_spirometry_around_registration.exists_for_patient()
        )
    )

    # Rule 4: remaining patients with unresolved COPD
    # diagnosed on or after 1 April 2023

    rule_4 = (
        ~rule_1
        & ~rule_2
        & ~rule_3
        & (EUNRESCOPD_DAT_earliest_unresolved_copd >= "2023-04-01")
        )
    
    return rule_1 | rule_2 | rule_3 | rule_4



from ehrql import maximum_of, months


def build_obesity_ethnicity_variables():

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    ethnicity_codelists = {
        "ETHALLAB_DAT": "ethallab_codelist",
        "ETHALLAC_DAT": "ethallac_codelist",
        "ETHALLAI_DAT": "ethallai_codelist",
        "ETHALLAP_DAT": "ethallap_codelist",
        "ETHALLBC_DAT": "ethallbc_codelist",
        "ETHALLMWA_DAT": "ethallmwa_codelist",
        "ETHALLMWBA_DAT": "ethallmwba_codelist",
        "ETHALLMWBC_DAT": "ethallmwbc_codelist",
        "ETHALLOA_DAT": "ethalloa_codelist",
        "ETHALLAO_DAT": "ethallao_codelist",
        "ETHALLBA_DAT": "ethallba_codelist",
        "ETHALLBO_DAT": "ethallbo_codelist",
        "ETHALLMO_DAT": "ethallmo_codelist",
        "ETHALLOO_DAT": "ethalloo_codelist",
        "ETHALLWB_DAT": "ethallwb_codelist",
        "ETHALLWGT_DAT": "ethallwgt_codelist",
        "ETHALLWI_DAT": "ethallwi_codelist",
        "ETHALLWO_DAT": "ethallwo_codelist",
        "ETHNICITYND_DAT": "ethnicitynd_codelist",
    }

    ethnicity_dates = {}

    # Fields 1-19
    for field, codelist_name in ethnicity_codelists.items():

        codes = resolve_codelists(codelist_name)

        ethnicity_dates[field] = (
            events.where(
                events.snomedct_code.is_in(codes)
            )
            .date.maximum_for_patient()
        )

    # Field 20: ETHJOURLAT_DAT
    ETHJOURLAT_DAT = maximum_of(
        *ethnicity_dates.values()
    )

    # Field 21: ETHJOURBAMELAT_DAT
    qualifying_fields = [
        "ETHALLMWBC_DAT",
        "ETHALLMWBA_DAT",
        "ETHALLMWA_DAT",
        "ETHALLAI_DAT",
        "ETHALLAP_DAT",
        "ETHALLAB_DAT",
        "ETHALLAC_DAT",
        "ETHALLAO_DAT",
        "ETHALLBA_DAT",
        "ETHALLBC_DAT",
        "ETHALLBO_DAT",
        "ETHALLOA_DAT",
    ]

    ETHJOURBAMELAT_DAT = maximum_of(
        *[
            ethnicity_dates[field]
            for field in qualifying_fields
        ]
    )

    # Field 22: ETHJOURBAME_DAT
    # A qualifying ethnicity must be the most recent
    ETHJOURBAME_DAT = (
        ETHJOURLAT_DAT.is_not_null()
        & (
            ETHJOURLAT_DAT
            == ETHJOURBAMELAT_DAT
        )
    )

    return {
        **ethnicity_dates,
        "ETHJOURLAT_DAT": ETHJOURLAT_DAT,
        "ETHJOURBAMELAT_DAT": ETHJOURBAMELAT_DAT,
        "ETHJOURBAME_DAT": ETHJOURBAME_DAT,
    }


def build_obesity_reg1_numerator(config):

    events = clinical_events.where(
        (clinical_events.date > INTERVAL.end_date - months(12))
        & (clinical_events.date <= INTERVAL.end_date)
    )

    bmi30_codes = resolve_codelists(config["codelist"])
    bmi_value_codes = resolve_codelists(
        config["bmi_values_codelist"]
    )

    # BMI30_DAT
    bmi30 = events.where(
        events.snomedct_code.is_in(bmi30_codes)
    )

    # BMI30VAL_DAT
    bmi30_values = events.where(
        events.snomedct_code.is_in(bmi_value_codes)
        & (events.numeric_value >= 30)
    )

    # BMI27VAL_DAT
    bmi27_values = events.where(
        events.snomedct_code.is_in(bmi_value_codes)
        & (events.numeric_value >= 27.5)
    )

    # Derive ethnicity
    ethnicity = build_obesity_ethnicity_variables()

    # Rule 1: aged 18 or over
    rule_1 = (
        patients.age_on(INTERVAL.end_date) >= config["min_age"]
    )

    # Rule 2: BMI >= 30
    rule_2 = (
        bmi30.exists_for_patient()
        | bmi30_values.exists_for_patient()
    )

    # Rule 3: qualifying ethnicity and BMI >= 27.5
    rule_3 = (
        ethnicity["ETHJOURBAME_DAT"]
        & bmi27_values.exists_for_patient()
    )

    return rule_1 & (rule_2 | rule_3)


def build_diagnosis_treatment_numerator(config):

    events = clinical_events.where(
        clinical_events.date <= INTERVAL.end_date
    )

    medications_in_interval = medications.where(
        (
            medications.date >
            INTERVAL.end_date - months(config["treatment_months"])
        )
        &
        (medications.date <= INTERVAL.end_date)
    )

    diagnosis_codes = resolve_codelists(config["codelist"])
    resolved_codes = resolve_codelists(config["resolved_codelist"])
    treatment_codes = resolve_codelists(config["treatment_codelist"])

    diagnosis = events.where(
        events.snomedct_code.is_in(diagnosis_codes)
    )

    resolved = events.where(
        events.snomedct_code.is_in(resolved_codes)
    )

    treatment = medications_in_interval.where(
        medications_in_interval.dmd_code.is_in(treatment_codes)
    )

    # Rule 1 - diagnosis and treatment within the specified window

    have_diagnosis = diagnosis.exists_for_patient()
    have_treatment = treatment.exists_for_patient()

    rule_1 = (
        have_diagnosis
        &
        have_treatment
    )

    # Rule 2 - no resolution after the latest diagnosis

    latest_diagnosis = diagnosis.date.maximum_for_patient()

    if config.get("exclusion_includes_same_day", False):
        resolved_after_diagnosis = resolved.where(
            resolved.date >= latest_diagnosis
        )
    else:
        resolved_after_diagnosis = resolved.where(
            resolved.date > latest_diagnosis
        )

    rule_2 = (
        latest_diagnosis.is_not_null()
        &
        ~resolved_after_diagnosis.exists_for_patient()
    )

    # Rule 3 - meets the minimum age requirement

    rule_3 = (
        patients.age_on(INTERVAL.end_date) >= config["min_age"]
    )

    return rule_1 & rule_2 & rule_3



def build_numerator(config):

    if config.get("numerator_type") == "custom_ndh":
        return build_ndh_numerator(config)

    if config.get("numerator_type") == "custom_ckd":
        return build_ckd_numerator(config)

    if config.get("numerator_type") == "custom_osteoporosis_reg1":
        return build_osteoporosis_reg1_numerator(config)

    if config.get("numerator_type") == "custom_osteoporosis_reg2":
        return build_osteoporosis_reg2_numerator(config)

    if config.get("numerator_type") == "custom_copd":
        return build_copd_numerator(config)

    if config.get("numerator_type") == "custom_diagnosis_treatment":
        return build_diagnosis_treatment_numerator(config)

    if config.get("numerator_type") == "custom_obesity_reg1":
        return build_obesity_reg1_numerator(config)

    return build_disease_numerator(
        codelist=config["codelist"],
        resolved_codelist=config["resolved_codelist"],
        diagnosis_start_date=config.get("diagnosis_start_date"),
        exclusion_includes_same_day=config.get(
            "exclusion_includes_same_day", False
        ),
        min_age=config.get("min_age"),
    )
