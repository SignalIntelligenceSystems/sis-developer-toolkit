"""Fixed, bounded test entry point for the synthetic workflow only."""
from app import total

def test_positive():
    assert total(2, 3) == 5

def test_negative():
    assert total(-2, 2) == 0

def main():
    failed = []
    for check in (test_positive, test_negative):
        try:
            check()
        except AssertionError:
            failed.append(check.__name__)
    if failed:
        print("SIS FIXTURE RESULT: FAIL")
        return 1
    print("SIS FIXTURE RESULT: PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
