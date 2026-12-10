# #############################################################################
# Configuration of QOF disease registers in OpenSAFELY-TPP
# - Author: Yamina Boukari
# - Bennett Institute for Applied Data Science, University of Oxford, 2026
# #############################################################################

# This script defines a dictionary containing the disease-specific
# configuration required to construct the Quality and Outcomes Framework
# (QOF) disease registers.

# Specifically, the dictionary specifies, where applicable:
#   1) diagnosis, resolution and exclusion codelists
#   2) minimum and maximum age eligibility criteria
#   3) diagnosis start dates and temporal restrictions
#   4) treatment codelists and required treatment lookback periods
#   5) additional clinical codelists required for disease-specific criteria
#   6) the numerator function required for each disease register
#   7) standardised disease names for analytical outputs

# The dictionary is used in def_disease_numerators.py and measures.py
# to construct disease-specific numerators and apply age restrictions
# to the common study population.

DISEASES = {
    "chd": {
        "codelist": "chd_codelist",
        "resolved_codelist": None,
        "min_age": None,
        "output_name": "coronary_heart_disease",
    },
    "diabetes": {
        "codelist": "diabetes_codelist",
        "resolved_codelist": "diabetes_resolved_codelist",
        "min_age": 17,
        "output_name": "diabetes",
    },
    "af": {
        "codelist": "af_codelist",
        "resolved_codelist": "af_resolved_codelist",
        "min_age": None,
        "output_name": "atrial_fibrillation",
    },
    "hf": {
        "codelist": "hf_codelist",
        "resolved_codelist": "hf_resolved_codelist",
        "min_age": None,
        "output_name": "heart_failure",
    },
    "hyp": {
        "codelist": "hyp_codelist",
        "resolved_codelist": "hyp_resolved_codelist",
        "min_age": None,
        "output_name": "hypertension",
    },
    "stroke": {
        "codelist": "stroke_tia_codelist",
        "resolved_codelist": None,
        "min_age": None,
        "output_name": "stroke",
    },
    "ndh": {
        "numerator_type": "custom_ndh",
        "codelist": "ndh_combined_codelist",
        "gdm_codelist": "gestational_diabetes_codelist",
        "diabetes_codelist": "diabetes_codelist",
        "resolved_codelist": "diabetes_resolved_codelist",
        "min_age": None,
        "output_name": "non_diabetic_hyperglycaemia",
    },
    "dementia": {
        "codelist": "dementia_codelist",
        "resolved_codelist": None,
        "min_age": None,
        "output_name": "dementia",
    },
    "cancer": {
        "codelist": "cancer_codelist",
        "resolved_codelist": None,
        "diagnosis_start_date": "2003-04-01",
        "min_age": None,
        "output_name": "cancer",
    },
    "ckd": {
        "numerator_type": "custom_ckd",
        "codelist": "ckd_stage_3_to_5_codelist",
        "ckd_1_2_codelist": "ckd_stage_1_to_2_codelist",
        "resolved_codelist": "ckd_resolved_codelist",
        "min_age": 18,
        "output_name": "chronic_kidney_disease",
    },
    "depression": {
        "codelist": "depression_codelist",
        "resolved_codelist": "depression_resolved_codelist",
        "diagnosis_start_date": "2006-04-01",
        "min_age": 18,
        "output_name": "depression",
    },
    "ld": {
        "codelist": "learning_disability_codelist",
        "resolved_codelist": "learning_disability_exclusion_codelist",
        "exclusion_includes_same_day": True,
        "min_age": None,
        "output_name": "learning_disability",
    },
    "ra": {
        "codelist": "rheumatoid_arthritis_codelist",
        "resolved_codelist": None,
        "min_age": 16,
        "output_name": "rheumatoid_arthritis",
    },
    "op_reg1": {
        "numerator_type": "custom_osteoporosis_reg1",
        "codelist": "osteoporosis_codelist",
        "dxa_codelist": "dxa_scan_codelist",
        "dxa2_codelist": "dxa2_scan_codelist",
        "fragility_fracture_codelist": "fragility_fracture_codelist",
        "resolved_codelist": None,
        "min_age": 50,
        "max_age": 74,
        "output_name": "osteoporosis_register1",
    },
    "op_reg2": {
        "numerator_type": "custom_osteoporosis_reg2",
        "codelist": "osteoporosis_codelist",
        "fragility_fracture_codelist": "fragility_fracture_codelist",
        "resolved_codelist": None,
        "min_age": 75,
        "output_name": "osteoporosis_register2",
    },
    "mental_health_reg1": {
            "codelist": "mental_health_codelist",
            "resolved_codelist": None,
            "min_age": None,
            "output_name": "pyschosis_schizophrenia_bipolar_affective_disorder",
        },
    "copd": {
        "numerator_type": "custom_copd",
        "codelist": "copd_diagnosis_codelist",
        "resolved_codelist": "copd_resolved_codelist",
        "administrative_codelist": "copd_administrative_codelist",
        "fev1fvc_codelist": "fev1fvc_codelist",
        "fev1fvc_below_70_codelist": "fev1fvc_below_70_codelist",
        "min_age": None,
        "output_name": "chronic_obstructive_pulmonary_disease",
    },
    "asthma": {
        "numerator_type": "custom_diagnosis_treatment",
        "codelist": "asthma_codelist",
        "resolved_codelist": "asthma_resolved_codelist",
        "treatment_codelist": "asthma_treatment_codelist",
        "treatment_months": 12,
        "min_age": 5,
        "output_name": "asthma",
    },
    "epilepsy": {
            "numerator_type": "custom_diagnosis_treatment",
            "codelist": "epilepsy_codelist",
            "resolved_codelist": "epilepsy_resolved_codelist",
            "treatment_codelist": "epilepsy_treatment_codelist",
            "treatment_months": 6,
            "min_age": 18,
            "output_name": "epilepsy",
        },
    "pad": {
            "codelist": "pad_codelist",
            "resolved_codelist": None,
            "min_age": None,
            "output_name": "peripheral_arterial_disease",
        },
    "obesity_reg1": {
            "numerator_type": "custom_obesity_reg1",
            "codelist": "bmi30_codelist",
            "bmi_values_codelist": "bmi_values_codelist",
            "min_age": 18,
            "output_name": "obesity_register1",
        },
}