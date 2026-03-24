# ICD Code to GBD Cause of Death Translation

## Description

The Global Burden of Disease (GBD) studies define a hierarchical classification of causes of death from Level 1 through Level 4, with each GBD Level defining a cause of death more specifically.

The Department of Defense / Veterans Affairs Mortality Data Repository (DoD/VA MDR) contains data for Veterans' cause of death, collected from the National Death Index. This data is available to researchers in the form of ICD codes defining the cause of death for each Veteran.

To enable a comparison of causes of death between two groups, it is helpful to translate these ICD codes to text using the classifications outlined by the GBD studies. These scripts bring together sources of GBD data and enable translation of ICD codes into their corresponding GBD Causes.

## Getting Started

### Dependencies

- Python
- R
  - Packages: dplyr, readr
- Data
  - Table S2 of "Global burden of 369 diseases and injuries in 204 countries and territories, 1990-2019: a systematic analysis for the Global Burden of Disease Study 2019", published in Lancet, 2020.
  - Mapping of GBD 2019 Cause List to ICD Codes, available at https://ghdx.healthdata.org/record/ihme-data/gbd-2019-cause-icd-code-mappings.

The data dependencies are not included in this repository due to copyright concerns.

### Execution

- The source code of these scripts contains relative file paths. These were placed at the top of files for convenience and will need to be edited to specifiy file locations on the user's machine.
- The Python file, cause-mapping.py, is to be run first to generate a table that enables translation from ICD code to a GBD Cause.
- Then the R file, icd-to-cause.R, is to be run to translate each ICD code to its corresponding GBD Causes from Levels 1 through 4. Since the translation loop is not yet vectorized, this file can be slow to run (~8s per 1000 rows).

## Publication

These scripts were used to process data for the following publications:
