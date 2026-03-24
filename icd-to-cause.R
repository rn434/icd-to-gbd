# icd-to-cause.R
# --------------
# Translates ICD codes for causes of death to their corresponding GBD Cause.
#
# Input:
#   1. MDR Data. Structured by providing a patient ID, demographic information,
#      and an underlying cause of death for each patient.
#   2. ICD Code to Cause Mapping. Created by cause-mapping.py.
#
# Output:
#   Translated MDR Data.
#   Columns include:
#     scr_ssn
#     dob
#     dod
#     sex
#     cause_icd
#     cause1
#     cause2
#     cause3
#     cause4
#
#   Each of the "cause1" through "cause4" correspond to the translation of the
#   ICD code to a GBD Cause at the specified GBD Level.


# Change below to suit individual file structure.
# -----------------------------------------------


mdr_data.path <- "../data/mdr-data.csv"
icd_to_cause.path <- "../data/icd-cause-level-map.csv"
translated_mdr_data.path <- "../data/mdr-data-transformed.csv"


# Script begins.
# --------------


# install.packages(c("dplyr, "readr"))

`%>%` <- magrittr::`%>%`

if (interactive()) {
  setwd(dirname(rstudioapi::getActiveDocumentContext()$path))
}

determine_icd_version <- function(icd_code) {
  dplyr::if_else(grepl("^[0-9]", icd_code), 9L, 10L)
}

clean_icd_code <- function(icd_code, icd_version) {
  code_length <- nchar(icd_code)
  dplyr::if_else(
    icd_version == 10L & code_length >= 4L,
    paste0(substr(icd_code, 1, 3), ".", substr(icd_code, 4, code_length)),
    icd_code
  )
}

map_code_to_causes <- function(cause_icd_version, cause_icd, icd_to_cause) {
  causes <- rep("", 4)
  if (is.na(cause_icd) || cause_icd == "") {
    return(list(causes))
  }

  for (cause_level in (1:4)) {
    match <- icd_to_cause %>%
      dplyr::filter(
        icd_version == cause_icd_version,
        level == cause_level,
        icd_start <= cause_icd,
        cause_icd <= icd_end
      )

    if (nrow(match) == 1) {
      causes[cause_level] <- match$cause
    } else if (nrow(match) >= 1) {
      message(paste0("Multiple matches for ICD Code ", cause_icd, "at Level ", cause_level, "."))
    }
  }
  list(causes)
}

mdr_data <- readr::read_csv(mdr_data.path)
icd_to_cause <- readr::read_csv(
  icd_to_cause.path,
  col_types = list(
    icd_version = readr::col_integer(),
    level = readr::col_integer()
  )
)

translated_mdr_data <- mdr_data %>%
  dplyr::mutate(
    cause_icd_version = determine_icd_version(cause_icd),
    cause_icd = clean_icd_code(cause_icd, cause_icd_version)
  ) %>%
  dplyr::rowwise() %>%
  dplyr::mutate(
    causes = map_code_to_causes(
      cause_icd_version,
      cause_icd,
      icd_to_cause
    )
  ) %>%
  dplyr::ungroup() %>%
  dplyr::mutate(
    cause1 = purrr::map_chr(causes, 1),
    cause2 = purrr::map_chr(causes, 2),
    cause3 = purrr::map_chr(causes, 3),
    cause4 = purrr::map_chr(causes, 4)
  ) %>%
  dplyr::select(
    scr_ssn,
    dob,
    dod,
    sex,
    cause_icd,
    cause1,
    cause2,
    cause3,
    cause4
  )

readr::write_csv(translated_mdr_data, translated_mdr_data.path)
