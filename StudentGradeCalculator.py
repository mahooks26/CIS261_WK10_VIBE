"""Student Grade Calculator

This program manages student records by collecting student names, student IDs,
three test scores, calculating averages and letter grades, and saving the data
so it can be loaded the next time the program runs.
"""

from __future__ import annotations
import csv
import os
import sys
from dataclasses import dataclass
from typing import Iterable

DATA_FILE = "student_grades.txt"
GRADE_SCALE = [
    (90, "A"),
    (80, "B"),
    (70, "C"),
    (60, "D"),
    (0, "F"),
]


@dataclass
class StudentRecord:
    name: str
    student_id: str
    test_scores: list[float]

    @property
    def average(self) -> float:
        return sum(self.test_scores) / len(self.test_scores)

    @property
    def letter_grade(self) -> str:
        for minimum, letter in GRADE_SCALE:
            if self.average >= minimum:
                return letter
        return "F"


def read_single_key() -> str:
    if os.name == "nt":
        import msvcrt
        return msvcrt.getch().decode(errors="ignore")

    import tty
    import termios

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return key


def get_non_empty_string(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a non-empty value.")


def get_test_score(prompt: str) -> float:
    while True:
        value = input(prompt).strip()
        try:
            score = float(value)
        except ValueError:
            print("Please enter a valid number for the test score.")
            continue
        if score < 0 or score > 100:
            print("Test scores must be between 0 and 100.")
            continue
        return score


def load_student_records() -> list[StudentRecord]:
    records: list[StudentRecord] = []
    if not os.path.exists(DATA_FILE):
        return records

    try:
        with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter="|")
            for row in reader:
                try:
                    scores = [
                        float(row["test1"]),
                        float(row["test2"]),
                        float(row["test3"]),
                    ]
                except (KeyError, ValueError, TypeError):
                    continue

                records.append(
                    StudentRecord(
                        name=row.get("name", "").strip(),
                        student_id=row.get("student_id", "").strip(),
                        test_scores=scores,
                    )
                )
    except (IOError, OSError) as error:
        print(f"Warning: could not read {DATA_FILE}: {error}. Starting with an empty record list.")
    return records


def save_student_records(records: Iterable[StudentRecord]) -> None:
    try:
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="|")
            writer.writerow(["name", "student_id", "test1", "test2", "test3", "average", "grade"])
            for record in records:
                writer.writerow([
                    record.name,
                    record.student_id,
                    f"{record.test_scores[0]:.2f}",
                    f"{record.test_scores[1]:.2f}",
                    f"{record.test_scores[2]:.2f}",
                    f"{record.average:.2f}",
                    record.letter_grade,
                ])
    except (IOError, OSError) as error:
        print(f"Error: could not save records to {DATA_FILE}: {error}.")


def print_table_header() -> None:
    print(
        f"{'Name':<25} {'Student ID':<12} {'Test 1':>8} {'Test 2':>8} {'Test 3':>8} {'Average':>9} {'Grade':>7}"
    )
    print("-" * 82)


def display_all_students(records: list[StudentRecord]) -> None:
    if not records:
        print("No student records available.")
        return

    print_table_header()
    for record in records:
        print(
            f"{record.name:<25} {record.student_id:<12} "
            f"{record.test_scores[0]:>8.2f} {record.test_scores[1]:>8.2f} {record.test_scores[2]:>8.2f} "
            f"{record.average:>9.2f} {record.letter_grade:>7}"
        )


def search_students(records: list[StudentRecord]) -> None:
    if not records:
        print("No student records available to search.")
        return

    query = get_non_empty_string("Enter a student name to search: ").lower()
    matches = [record for record in records if query in record.name.lower()]
    if not matches:
        print(f"No records found for '{query}'.")
        return

    print(f"Found {len(matches)} record(s):")
    print_table_header()
    for record in matches:
        print(
            f"{record.name:<25} {record.student_id:<12} "
            f"{record.test_scores[0]:>8.2f} {record.test_scores[1]:>8.2f} {record.test_scores[2]:>8.2f} "
            f"{record.average:>9.2f} {record.letter_grade:>7}"
        )


def display_statistics(records: list[StudentRecord]) -> None:
    if not records:
        print("No student records available for statistics.")
        return

    averages = [record.average for record in records]
    highest = max(averages)
    lowest = min(averages)
    class_avg = sum(averages) / len(averages)

    print("\nClass Statistics")
    print("----------------")
    print(f"Highest average: {highest:.2f}")
    print(f"Lowest average:  {lowest:.2f}")
    print(f"Class average:   {class_avg:.2f}")


def add_student_record(records: list[StudentRecord]) -> None:
    name = get_non_empty_string("Enter student name: ")
    student_id = get_non_empty_string("Enter student ID: ")
    scores = [
        get_test_score("Enter Test 1 score: "),
        get_test_score("Enter Test 2 score: "),
        get_test_score("Enter Test 3 score: "),
    ]
    record = StudentRecord(name=name, student_id=student_id, test_scores=scores)
    records.append(record)
    save_student_records(records)
    print("Student record added and saved.")


def print_menu() -> None:
    print("\n=== Student Grade Calculator Menu ===")
    print("1. Add new student record")
    print("2. Display all student records")
    print("3. Search for a student by name")
    print("4. Display class statistics")
    print("5. Save records now")
    print("Press ESC to exit.")


def get_menu_choice() -> str:
    print("Choose a menu option by pressing 1-5, or press ESC to exit.")
    while True:
        choice = read_single_key()
        if choice == "\x1b":
            return "ESC"
        if choice in {"1", "2", "3", "4", "5"}:
            print(choice)
            return choice
        if choice in {"\r", "\n"}:
            continue
        print("Invalid choice. Please press 1-5 or ESC.")


def main() -> None:
    print("=== Student Grade Calculator ===")
    records = load_student_records()
    if records:
        print(f"Loaded {len(records)} record(s) from {DATA_FILE}.")

    while True:
        print_menu()
        option = get_menu_choice()
        if option == "ESC":
            save_student_records(records)
            print("Goodbye!")
            break
        if option == "1":
            add_student_record(records)
        elif option == "2":
            display_all_students(records)
        elif option == "3":
            search_students(records)
        elif option == "4":
            display_statistics(records)
        elif option == "5":
            save_student_records(records)
            print(f"Records saved to {DATA_FILE}.")


if __name__ == "__main__":
    main()
