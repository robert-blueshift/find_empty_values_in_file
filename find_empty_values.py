#!/usr/bin/env python3
"""
Interactive script to find rows with empty/null values in specified fields.
"""

import csv
import sys
from pathlib import Path
from datetime import datetime


def read_file(file_path):
    """Read CSV/TSV file and return headers and rows."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Try to detect delimiter
            sample = f.read(1024)
            f.seek(0)

            sniffer = csv.Sniffer()
            try:
                delimiter = sniffer.sniff(sample).delimiter
            except csv.Error:
                # Default to comma
                delimiter = ','

            reader = csv.DictReader(f, delimiter=delimiter)
            headers = reader.fieldnames
            rows = list(reader)

            return headers, rows, delimiter
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)


def is_empty(value):
    """Check if a value is empty or null."""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == '' or value.strip().lower() in ('null', 'none', 'n/a', 'na')
    return False


def find_empty_rows(rows, fields_to_check):
    """Find rows where any of the specified fields are empty."""
    empty_rows = []

    for row_num, row in enumerate(rows, start=2):  # Start at 2 (1 is header)
        has_empty = False
        empty_fields = []

        for field in fields_to_check:
            if field in row and is_empty(row[field]):
                has_empty = True
                empty_fields.append(field)

        if has_empty:
            empty_rows.append({
                'row_number': row_num,
                'empty_fields': empty_fields,
                'row_data': row
            })

    return empty_rows


def print_summary(empty_rows, fields_to_check, total_rows):
    """Print summary of findings."""
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Total rows checked: {total_rows}")
    print(f"Fields checked: {', '.join(fields_to_check)}")
    print(f"Rows with empty values: {len(empty_rows)}")
    print(f"Percentage: {len(empty_rows) / total_rows * 100:.2f}%" if total_rows > 0 else "0%")

    if empty_rows:
        print("\nBreakdown by field:")
        field_counts = {}
        for row_info in empty_rows:
            for field in row_info['empty_fields']:
                field_counts[field] = field_counts.get(field, 0) + 1

        for field, count in field_counts.items():
            print(f"  - {field}: {count} empty values")

    print("=" * 70 + "\n")


def write_output_file(empty_rows, headers, delimiter, customer_name, fields_checked, id_fields=None, include_only_id_fields=False):
    """Write rows with empty values to a new file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fields_str = "_".join(fields_checked).replace(" ", "_")[:50]
    output_filename = f"{customer_name}_empty_{fields_str}_{timestamp}.csv"

    try:
        # Determine which columns to include
        if include_only_id_fields and id_fields:
            # Only include specified ID fields
            output_headers = ['Row_Number', 'Empty_Fields'] + id_fields
        elif id_fields:
            # Include all fields but put ID fields first
            remaining_fields = [f for f in headers if f not in id_fields]
            output_headers = ['Row_Number', 'Empty_Fields'] + id_fields + remaining_fields
        else:
            # Include all fields in original order
            output_headers = ['Row_Number', 'Empty_Fields'] + headers

        with open(output_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=output_headers, delimiter=delimiter, extrasaction='ignore')
            writer.writeheader()

            for row_info in empty_rows:
                output_row = {
                    'Row_Number': row_info['row_number'],
                    'Empty_Fields': ', '.join(row_info['empty_fields']),
                    **row_info['row_data']
                }
                writer.writerow(output_row)

        print(f"✓ Output file created: {output_filename}")
        print(f"  Columns: {', '.join(output_headers)}")
        return output_filename
    except Exception as e:
        print(f"Error writing output file: {e}")
        return None


def main():
    print("\n" + "=" * 70)
    print("FIND EMPTY VALUES IN FILE")
    print("=" * 70 + "\n")

    # Get input file from command line argument or prompt
    if len(sys.argv) > 1:
        file_path = sys.argv[1].strip().strip('"').strip("'")
    else:
        file_path = input("Enter the path to the file: ").strip().strip('"').strip("'")

    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    print(f"\nReading file: {file_path}")
    headers, rows, delimiter = read_file(file_path)

    print(f"✓ File loaded successfully")
    print(f"  Total rows: {len(rows)}")
    print(f"  Delimiter detected: '{delimiter}'")

    # Show available fields
    print("\nAvailable fields:")
    for i, header in enumerate(headers, 1):
        print(f"  {i}. {header}")

    # Get customer/site name
    print()
    customer_name = input("Enter customer/site name (for output filename): ").strip()
    if not customer_name:
        customer_name = "output"
    # Clean filename
    customer_name = "".join(c for c in customer_name if c.isalnum() or c in (' ', '_', '-')).strip()
    customer_name = customer_name.replace(" ", "_")

    # Get fields to check
    print()
    fields_input = input("Enter field(s) to check for empty values (comma-separated): ").strip()
    fields_to_check = [f.strip() for f in fields_input.split(',')]

    # Validate fields
    invalid_fields = [f for f in fields_to_check if f not in headers]
    if invalid_fields:
        print(f"\nError: Invalid field(s): {', '.join(invalid_fields)}")
        print("Please use exact field names from the list above.")
        sys.exit(1)

    # Get identification fields for output
    print()
    print("Which field(s) should be included in the output for identification?")
    print("(e.g., ID, Path, Name - helps identify which records have empty values)")
    print("Leave blank to include ALL fields")
    id_fields_input = input("Enter field(s) (comma-separated): ").strip()

    id_fields = None
    include_only_id_fields = False
    if id_fields_input:
        id_fields = [f.strip() for f in id_fields_input.split(',')]
        # Validate identification fields
        invalid_id_fields = [f for f in id_fields if f not in headers]
        if invalid_id_fields:
            print(f"\nWarning: Invalid field(s) ignored: {', '.join(invalid_id_fields)}")
            id_fields = [f for f in id_fields if f in headers]

        if id_fields:
            include_only_id_fields = True

    # Find empty rows
    print(f"\nSearching for rows with empty values in: {', '.join(fields_to_check)}...")
    empty_rows = find_empty_rows(rows, fields_to_check)

    # Print summary
    print_summary(empty_rows, fields_to_check, len(rows))

    if not empty_rows:
        print("No rows found with empty values in the specified fields.")
        return

    # Ask for output preference
    output_choice = input("Generate output file? (y/n): ").strip().lower()

    if output_choice in ('y', 'yes'):
        write_output_file(empty_rows, headers, delimiter, customer_name, fields_to_check, id_fields, include_only_id_fields)
    else:
        print("Summary only - no file generated.")

    print("\nDone!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
