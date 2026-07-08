# Find Empty Values in File

Interactive Python script to identify rows with empty or null values in specified fields.

## Usage

Run the script with a file path:
```bash
python find_empty_values.py yourfile.csv
```

Or without arguments (will prompt for file path):
```bash
python find_empty_values.py
```

Make it executable:
```bash
chmod +x find_empty_values.py
./find_empty_values.py yourfile.csv
```

## Interactive Prompts

1. **File path**: Enter the path to your CSV/TSV file (or provide as command-line argument)
2. **Customer/Site name**: Used for naming the output file
3. **Fields to check**: Enter one or more field names (comma-separated) to check for empty values
4. **Identification fields**: Enter field names (comma-separated) to show first in output for easy identification (e.g., ID, Path, Name)
5. **Output preference**: Choose summary only or summary + file

## Example Session

```
python find_empty_values.py sample_data.csv

Available fields:
  1. Name
  2. Email
  3. Phone
  4. Company
  5. Status

Enter customer/site name: AcmeCorp
Enter field(s) to check for empty values: Email,Phone,Status

Which field(s) should be included first in the output for identification?
(e.g., ID, Path, Name - helps identify which records have empty values)
Enter field(s) (comma-separated) or press Enter to include all: Name,Company

Searching for rows with empty values...

SUMMARY
Total rows checked: 7
Fields checked: Email, Phone, Status
Rows with empty values: 4
Percentage: 57.14%

Breakdown by field:
  - Email: 2 empty values
  - Phone: 2 empty values
  - Status: 1 empty values

Generate output file? (y/n): y
```

## Output File

Generated file includes:
- Row number from original file
- Which fields are empty
- Identification fields (shown first for easy scanning)
- All remaining data columns

Column order: Row_Number | Empty_Fields | [ID fields] | [Other fields]

Filename format: `{customer}_empty_{fields}_{timestamp}.csv`

## Test File

A sample test file (`sample_data.csv`) is included with various empty values for testing.
