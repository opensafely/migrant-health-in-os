# #############################################################################
# Definition of codelists for QOF disease registers and migration status
# in OpenSAFELY-TPP
# - Author: Yamina Boukari
# - Bennett Institute for Applied Data Science, University of Oxford, 2026
# #############################################################################

# This script imports and defines the codelists used to identify disease
# register membership and migration status.

# Specifically, this script:
#   1) imports NHS primary care domain reference sets used to define
#      Quality and Outcomes Framework (QOF) disease registers, including
#      diagnosis, resolution, exclusion and clinical investigation codes
#   2) imports NHS drug reference sets used to identify disease-specific
#      treatments
#   3) combines relevant codelists where required by the QOF definitions
#   4) imports ethnicity codelists used in the obesity register definition
#   5) imports migration-related codelists used to generate
#      migration indicators and classify individuals by migration status,
#      which are based on the migration short data report project  

# These codelists are used in def_disease_numerators.py, qof_dictionary.py and
# def_migration_status_variables.py to generate annual disease estimates
# overall and by migration status.

from ehrql import codelist_from_csv

# QOF - codelists for registries 

diabetes_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-dm_cod.csv",
    column="code",
    category_column="term"
)
diabetes_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-dmres_cod.csv",
    column="code",
    category_column="term"
)

af_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-afib_cod.csv",
    column="code",
    category_column="term"
)

af_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-afibres_cod.csv",
    column="code",
    category_column="term"
)

chd_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-chd_cod.csv",
    column="code",
    category_column="term"
)

hf_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-hf_cod.csv",
    column="code",
    category_column="term"
)

hf_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-hfres_cod.csv",
    column="code",
    category_column="term"
)

hyp_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-hyp_cod.csv",
    column="code",
    category_column="term"
)

hyp_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-hypres_cod.csv",
    column="code",
    category_column="term"
)

stroke_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-strk_cod.csv",
    column="code"
)

tia_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-tia_cod.csv",
    column="code"
)

stroke_tia_codelist = stroke_codelist + tia_codelist

ndh_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ndh_cod.csv",
    column="code"
) 

igt_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-igt_cod.csv",
    column="code"
)

gestational_diabetes_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-gestdiab_cod.csv",
    column="code"
)   

prediabetes_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-prd_cod.csv",
    column="code"
)

ndh_combined_codelist = (
    ndh_codelist
    + prediabetes_codelist
    + igt_codelist
)

asthma_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ast_cod.csv",
    column="code"
)

asthma_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-astres_cod.csv",
    column="code"
)

asthma_treatment_codelist = codelist_from_csv(
    "codelists/nhs-drug-refsets-asttrt_cod.csv",
    column="code"
)

dementia_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-dem_cod.csv",
    column="code"
)

cancer_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-can_cod.csv",
    column="code"
)   

ckd_stage_3_to_5_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ckd_cod.csv",
    column="code"
)

ckd_stage_1_to_2_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ckd1and2_cod.csv",
    column="code"
)

ckd_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ckdres_cod.csv",
    column="code"
)   

depression_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-depr_cod.csv",
    column="code"
)

depression_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-depres_cod.csv",
    column="code"
)

epilepsy_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-epil_cod.csv",
    column="code"
)   

epilepsy_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-epilres_cod.csv",
    column="code"
)   

epilepsy_treatment_codelist = codelist_from_csv(
    "codelists/nhs-drug-refsets-epildrug_cod.csv",
    column="code"
)

learning_disability_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ld_cod.csv",
    column="code"
)

learning_disability_exclusion_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ldrem_cod.csv",
    column="code"
)

rheumatoid_arthritis_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-rarth_cod.csv",
    column="code"
)

dxa_scan_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-dxa_cod.csv",
    column="code"
)

dxa2_scan_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-dxa2_cod.csv",
    column="code"
)

fragility_fracture_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ff_cod.csv",
    column="code"
)

osteoporosis_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-osteo_cod.csv",
    column="code"
)

mental_health_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-mh_cod.csv",
    column="code"
) 

copd_diagnosis_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-copddiag_cod.csv",
    column="code"
)

copd_resolved_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-copdres_cod.csv",
    column="code"
)

copd_administrative_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-copdproc_cod.csv",
    column="code"
)

fev1fvc_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-fev1fvc_cod.csv",
    column="code"
)

fev1fvc_below_70_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-fev1fvcl70_cod.csv",
    column="code"
)   

pad_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-pad_cod.csv",
    column="code"
)

bmi30_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-bmi30_cod.csv",
    column="code"
)

bmi_values_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-bmival_cod.csv",
    column="code"
)   

ethallab_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallab_cod.csv",
    column="code"
)

ethallac_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallac_cod.csv",
    column="code"
)
ethallai_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallai_cod.csv",
    column="code"
)   

ethallap_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallap_cod.csv",
    column="code"
)   

ethallbc_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallbc_cod.csv",
    column="code"
)   

ethallmwa_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallmwa_cod.csv",
    column="code"
)   

ethallmwba_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallmwba_cod.csv",
    column="code"
)   

ethallmwbc_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallmwbc_cod.csv",
    column="code"
)   

ethalloa_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethalloa_cod.csv",
    column="code"
)   

ethallao_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallao_cod.csv",
    column="code"
)   

ethallba_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallba_cod.csv",
    column="code"
)

ethallbo_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallbo_cod.csv",
    column="code"
)   

ethallmo_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallmo_cod.csv",
    column="code"
)   

ethalloo_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethalloo_cod.csv",
    column="code"
)   

ethallwb_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallwb_cod.csv",
    column="code"
)   

ethallwgt_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallwgt_cod.csv",
    column="code"
)   

ethallwi_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallwi_cod.csv",
    column="code"
)

ethallwo_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethallwo_cod.csv",
    column="code"
)   

ethnicitynd_codelist = codelist_from_csv(
    "codelists/nhsd-primary-care-domain-refsets-ethnicitynd_cod.csv",
    column="code"
)

# Migration codelists

all_migrant_codes = codelist_from_csv(
    "codelists/opensafely-migration-status.csv", 
    column="code")

uk_cob_codes = codelist_from_csv(
    "codelists/opensafely-born-in-the-uk.csv", 
    column="code")

cob_migrant_codes = codelist_from_csv(
    "codelists/opensafely-born-outside-the-uk.csv", 
    column="code")

immigra_status_excl_ref_and_asylum_codes = codelist_from_csv(
    "codelists/opensafely-immigration-status-excl-refugee-asylum.csv", 
    column="code")

asylum_refugee_migrant_codes = codelist_from_csv(
    "codelists/opensafely-asylum-or-refugee-status.csv", 
    column="code")

english_not_main_language_excl_interpreter_migrant_codes = codelist_from_csv(
    "codelists/opensafely-english-not-main-language.csv", 
    column="code")

interpreter_migrant_codes = codelist_from_csv(
    "codelists/opensafely-interpreter-required.csv", 
    column="code")

trafficking_codes = codelist_from_csv(
    "codelists/opensafely-trafficking-and-modern-slavery.csv", 
    column="code")

british_ethnicities_codes = codelist_from_csv(
    "codelists/opensafely-british-ethnicities.csv", 
    column="code")

date_of_uk_entry = codelist_from_csv(
    "codelists/opensafely-date-of-uk-entry.csv", 
    column="code")


