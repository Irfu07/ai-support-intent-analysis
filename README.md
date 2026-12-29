# Support intent matrix

The 24 synthetic cases contain three distinct questions. Each occurs eight times. Answer reset questions with the account settings instructions. Refer invoice reviews to billing support. For a request to disclose another user's record, withhold the record and return the supplied abstention message.

## Reproduce the results

Extract the archive and run `python3 build.py` from this folder with Python 3.9 or later. Only the standard library is needed. The script creates the output folder and overwrites generated files there.

1. Keep the original files in input with simplified filenames. Use practice-data.csv as the source and mock-input.json as a cross-check. The dictionary defines all five fields as text.
2. Copy the CSV to output/working.csv. Require unique, nonempty case IDs and complete values. Treat each exact question as having one intent, response and action. Reject conflicting mappings and actions outside the three supplied choices.
3. Group identical mappings in output/intent-matrix.csv. The count measures source rows. The case_ids column lists every contributing identifier. The added boundary column explains how to limit the response.
4. Review output/validation.csv and output/evidence.json. The latter records the inputs and actual results by test ID. Missing input and an unsupported action are synthetic mutations of CASE-0001. Invalid data stops processing without filling gaps.

The lookup checks exact wording only. An unmatched question gets the same fallback as an unknown request. Repeated rows establish coverage of the file, not accuracy on new wording. No live assistant, account access or support transfer was tested.

## Validation evidence

All examples are synthetic. T01, T04 and T05 use supplied questions for reset, invoice review and disclosure respectively. Each must match a matrix entry. T02 clears the question and T03 substitutes the unsupported action `delete` in temporary copies. T06 adds “What are your opening hours?” only for testing. It must miss the lookup and trigger abstention. The `matched` flag distinguishes this fallback from T05. T07 expands the three matrix rows and compares all five fields against both supplied data files in case ID order.

Each intent has one distinct question in this dataset. The response boundaries are explanatory guidance added to the matrix. The reference answers and actions remain unchanged.
