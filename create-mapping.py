"""
create-mapping.py

Facilitates easy mapping from ICD code to GBD causes.

Data Sources:

    1.  Table S2 of "Global burden of 369 diseases and injuries in 204 countries and
        territories, 1990-2019: a systematic analysis for the Global Burden of Disease
        Study 2019", published in Lancet, 2020.

        Contains the columns:
            Cause - GBD Cause of Death
            Level - GBD Level


    2.  Mapping of GBD 2019 Cause List to ICD Codes, available at
        https://ghdx.healthdata.org/record/ihme-data/gbd-2019-cause-icd-code-mappings.

        Contains the columns:
            Cause - GBD Cause of Death
            ICD10 - List of ICD-10 ranges
            ICD9 - List of ICD-9 ranges

Output:

    A single CSV file  with atomized ICD code ranges to facilitate translation of
    ICD codes to a GBD Cause of Death.

    Contains the columns:
        icd_version - Either 9 or 10
        icd_start - Start code of a single ICD range
        icd_end - End code of a single ICD range
        cause - GBD Cause of Death
        level - GBD Level

Note: There are differences in the causes of death listed in the two data
      sources. Some of these differences are due to regional variation in spelling
      convention, in which case the data were manually edited. However, in other
      cases, causes of death were missing from one source while being present in the
      other. These were not included for consistency. These causes corresponded to
      rare causes, and their exclusion was unlikely to have significantly influenced
      results. These differences can be identified using the compare_causes()
      function.
"""

# Change below to suit individual file structure.
# -----------------------------------------------


cause_to_level_map_path = "../data/cause-level-map.csv"  # data source 1
cause_to_icd_map_path = "../data/cause-icd-map.csv"  # data source 2
output_path = "../data/icd-cause-level-map.csv"


# Script begins.
# --------------


import csv

ICD_VERSION = "icd_version"
ICD_START = "icd_start"
ICD_END = "icd_end"
CAUSE = "cause"
LEVEL = "level"


def load_data(filepath: str) -> list[dict]:
    with open(filepath, encoding="utf-8-sig") as csvfile:
        return list(csv.DictReader(csvfile))


def merge_data_sources(
    source1: list[dict], source2: list[dict], join_key="Cause"
) -> list[dict]:
    cause_index = {row[join_key]: row for row in source1}
    merged_table = []
    for row in source2:
        if match := cause_index.get(row[join_key]):
            merged_table.append({**row, **match})
    return merged_table


def compare_causes(source1: list[dict], source2: list[dict], join_key="Cause") -> None:
    source1_values = {row[join_key] for row in source1}
    source2_values = {row[join_key] for row in source2}

    print(f"\nValues in source1 not found in source2.\n")
    for value in sorted(list(source1_values - source2_values)):
        print(f"\t{value}")
    print(f"\nValues in source2 not found in source1.\n")
    for value in sorted(list(source2_values - source1_values)):
        print(f"\t{value}")


def make_icd_ranges(icd_codes: str) -> list[tuple[str, str]]:
    icd_codes_list = icd_codes.split(", ")
    icd_ranges = []
    for icd_codes in icd_codes_list:
        if "-" in icd_codes:
            start, end = icd_codes.split("-")
        else:
            start = end = icd_codes
        icd_ranges.append((start, end))
    return icd_ranges


def atomize_merged_data_row(row: dict) -> list[dict]:
    cause = row["Cause"]
    icd9_codes = row["ICD9"]
    icd10_codes = row["ICD10"]
    level = row["Level"]

    icd9_ranges = make_icd_ranges(icd9_codes)
    icd10_ranges = make_icd_ranges(icd10_codes)
    output = []

    for icd_start, icd_end in icd9_ranges:
        output.append(
            {
                ICD_VERSION: 9,
                ICD_START: icd_start,
                ICD_END: icd_end,
                CAUSE: cause,
                LEVEL: level,
            }
        )

    for icd_start, icd_end in icd10_ranges:
        output.append(
            {
                ICD_VERSION: 10,
                ICD_START: icd_start,
                ICD_END: icd_end,
                CAUSE: cause,
                LEVEL: level,
            }
        )

    return output


def main():
    cause_to_level_map = load_data(cause_to_level_map_path)
    cause_to_icd_map = load_data(cause_to_icd_map_path)

    cause_to_level_to_icd_map = merge_data_sources(cause_to_level_map, cause_to_icd_map)

    with open(output_path, "w", encoding="utf-8-sig") as output_file:
        fieldnames = [ICD_VERSION, ICD_START, ICD_END, CAUSE, LEVEL]
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()

        for row in cause_to_level_to_icd_map:
            writer.writerows(atomize_merged_data_row(row))


if __name__ == "__main__":
    main()


# End of script.
# --------------
